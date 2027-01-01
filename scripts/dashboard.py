"""Local read-only browser monitor for an isolated HERMES simulation."""
import argparse
import json
import math
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading

from scripts.dashboard_state import Telemetry


def serve(cache, port, page):
    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):
            if self.headers.get('Host') not in (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'):
                self.send_error(403)
                return
            path = self.path.split('?', 1)[0]
            if path == '/':
                body, kind = page, 'text/html; charset=utf-8'
            elif path == '/api/telemetry':
                body = json.dumps(cache.snapshot(), allow_nan=False).encode()
                kind = 'application/json'
            elif path in ('/frame/rgb', '/frame/overlay', '/frame/map'):
                body = cache.frame(path.rsplit('/', 1)[-1])
                if body is None:
                    self.send_error(404, 'No fresh frame')
                    return
                kind = 'image/jpeg'
            else:
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', kind)
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('Content-Length', str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def log_message(self, *_):
            pass

    return ThreadingHTTPServer(('127.0.0.1', port), Handler)


def main():
    import cv2
    import numpy as np
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from cv_bridge import CvBridge
    from nav_msgs.msg import Odometry, OccupancyGrid
    from sensor_msgs.msg import Image, BatteryState, LaserScan
    from std_msgs.msg import String

    p = argparse.ArgumentParser()
    p.add_argument('--simulation-only', action='store_true', required=True)
    p.add_argument('--port', type=int, default=8765)
    a = p.parse_args()
    cache = Telemetry()
    bridge = CvBridge()
    page = (Path(__file__).resolve().parents[1] / 'dashboard' / 'index.html').read_bytes()
    server = serve(cache, a.port, page)
    rclpy.init()
    node = Node('hermes_read_only_dashboard')

    def jpeg(array):
        ok, data = cv2.imencode('.jpg', array, [cv2.IMWRITE_JPEG_QUALITY, 75])
        if not ok:
            raise ValueError('JPEG encoding failed')
        return data.tobytes()

    def image(name, msg):
        array = bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        h, w = array.shape[:2]
        if max(h, w) > 640:
            scale = 640 / max(h, w)
            array = cv2.resize(array, (max(1, int(w*scale)), max(1, int(h*scale))))
        cache.update(name, {'width': w, 'height': h}, jpeg(array))

    def odom(msg):
        p = msg.pose.pose.position
        t = msg.twist.twist
        vals = [p.x, p.y, t.linear.x, t.angular.z]
        if all(map(math.isfinite, vals)):
            cache.update('odom', dict(zip(('x_m', 'y_m', 'linear_m_s', 'angular_rad_s'), vals)))

    def battery(msg):
        if math.isfinite(msg.percentage) and 0 <= msg.percentage <= 1:
            cache.update('battery', {'percentage': 100*msg.percentage, 'source': 'simulation signal'})

    def scan(msg):
        valid = [v for v in msg.ranges if math.isfinite(v) and msg.range_min <= v <= msg.range_max]
        cache.update('scan', {'minimum_valid_range_m': min(valid) if valid else None, 'valid_returns': len(valid)})

    def latency(msg):
        d = json.loads(msg.data)
        v = float(d['processing_ms'])
        u = float(d['unknown_fraction'])
        if math.isfinite(v) and v >= 0 and math.isfinite(u) and 0 <= u <= 1:
            cache.update('latency', {'processing_ms': v, 'unknown_fraction': u})

    def grid(msg):
        w, h = msg.info.width, msg.info.height
        if not w or not h or w*h > 4_000_000 or len(msg.data) != w*h:
            return
        arr = np.asarray(msg.data, dtype=np.int16).reshape(h, w)
        if ((arr < -1) | (arr > 100)).any():
            return
        pixels = np.where(arr < 0, 128, 255 - arr*255//100).astype(np.uint8)
        pixels = np.flipud(pixels).copy()
        if max(h, w) > 640:
            scale = 640 / max(h, w)
            pixels = cv2.resize(pixels, (max(1, int(w*scale)), max(1, int(h*scale))), interpolation=cv2.INTER_NEAREST)
        cache.update('map', {'frame': msg.header.frame_id, 'width': w, 'height': h}, jpeg(pixels))

    def guarded(cb):
        def handle(msg):
            try:
                cb(msg)
            except Exception as exc:
                node.get_logger().warn(f'Rejected telemetry: {type(exc).__name__}', throttle_duration_sec=5.0)
        return handle

    for typ, topic, cb, qos in [
        (Image, '/camera/image', lambda m: image('rgb', m), qos_profile_sensor_data),
        (Image, '/perception/overlay', lambda m: image('overlay', m), qos_profile_sensor_data),
        (Odometry, '/odom', odom, qos_profile_sensor_data),
        (BatteryState, '/battery_state', battery, qos_profile_sensor_data),
        (String, '/delivery/state', lambda m: cache.update('mission', {'state': m.data[:80]}), 10),
        (LaserScan, '/scan', scan, qos_profile_sensor_data),
        (String, '/perception/latency', latency, 10),
        (OccupancyGrid, '/perception/semantic_grid', grid, qos_profile_sensor_data),
    ]:
        node.create_subscription(typ, topic, guarded(cb), qos)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    print(f'HERMES read-only dashboard: http://127.0.0.1:{server.server_port}', flush=True)
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == '__main__':
    main()
