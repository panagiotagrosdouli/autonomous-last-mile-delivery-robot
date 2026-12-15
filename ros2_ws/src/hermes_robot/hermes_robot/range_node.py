"""Join detector tracks to depth by original RGB time, never by arrival time."""
import json
from collections import OrderedDict
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CameraInfo, Image
from std_msgs.msg import String
from cv_bridge import CvBridge
from .ranging import RangeHistory


def stamp(msg):
    return msg.header.stamp.sec*10**9 + msg.header.stamp.nanosec


class TrackRange(Node):
    def __init__(self):
        super().__init__('track_range')
        self.frames = OrderedDict()
        self.bridge = CvBridge()
        self.history = RangeHistory()
        self.info = None
        self.pub = self.create_publisher(String, '/perception/track_ranges', 10)
        self.create_subscription(CameraInfo, '/camera/camera_info', self.calibration, qos_profile_sensor_data)
        self.create_subscription(Image, '/camera/depth_image', self.depth, qos_profile_sensor_data)
        self.create_subscription(String, '/perception/tracks', self.tracks, 10)

    def calibration(self, msg):
        self.info = msg

    def depth(self, msg):
        self.frames[stamp(msg)] = msg
        while len(self.frames) > 24:
            self.frames.popitem(last=False)

    def tracks(self, msg):
        try:
            data = json.loads(msg.data)
            t = data['stamp_ns']
            d = self.frames.get(t)
            c = self.info
            if (not d or not c or data['frame_id'] != 'camera_optical_frame'
                    or d.header.frame_id != data['frame_id'] or c.header.frame_id != data['frame_id']
                    or [d.width,d.height] != data['size'] or [c.width,c.height] != data['size']
                    or not np.isfinite(c.k).all() or min(c.k[0],c.k[4]) <= 0
                    or d.encoding not in ('16UC1','32FC1') or t <= 0
                    or not 0 <= self.get_clock().now().nanoseconds-t <= 500000000):
                return
            z = self.bridge.imgmsg_to_cv2(d, desired_encoding='passthrough').astype(np.float32)
            if d.encoding == '16UC1':
                z *= .001
            data['tracks'] = self.history.update(data['tracks'], t, z)
            self.pub.publish(String(data=json.dumps(data, allow_nan=False)))
        except (KeyError, TypeError, ValueError, OverflowError) as error:
            self.get_logger().warning(str(error), throttle_duration_sec=5.)


def main():
    rclpy.init()
    node = TrackRange()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()
