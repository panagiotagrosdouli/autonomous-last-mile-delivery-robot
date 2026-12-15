"""Conservative simulation velocity gate. Not a certified safety controller."""
import math
import time
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan
from std_msgs.msg import Bool

def gate(command, distance, fresh, stopped, max_speed=0.25, clearance=0.65):
    v, w = command
    if stopped or not fresh or not math.isfinite(distance) or distance < clearance:
        return 0., 0.
    if not math.isfinite(v) or not math.isfinite(w):
        return 0., 0.
    return max(0., min(max_speed, v)), max(-0.5, min(0.5, w))

class Safety(Node):
    def __init__(self):
        super().__init__('safety')
        self.command=(0.,0.); self.cmd_time=-math.inf; self.scan_time=-math.inf
        self.distance=float('nan'); self.stopped=False
        self.pub=self.create_publisher(Twist,'/cmd_vel',10)
        self.create_subscription(Twist,'/cmd_vel_requested',self.cmd,10)
        self.create_subscription(LaserScan,'/scan',self.scan,qos_profile_sensor_data)
        self.create_subscription(Bool,'/estop',self.stop,10)
        self.create_timer(.05,self.tick)
    def cmd(self,msg):
        self.command=(msg.linear.x,msg.angular.z); self.cmd_time=time.monotonic()
    def scan(self,msg):
        # Entire ring monitored, conservative for turning. Inf means no return within range.
        valid=[x if math.isfinite(x) else msg.range_max for x in msg.ranges
               if (math.isfinite(x) and msg.range_min <= x <= msg.range_max) or x==math.inf]
        self.distance=min(valid) if valid and len(valid)>=0.9*len(msg.ranges) else float('nan')
        self.scan_time=time.monotonic()
    def stop(self,msg):
        self.stopped=msg.data
        self.cmd_time=-math.inf
    def tick(self):
        now=time.monotonic()
        v,w=gate(self.command,self.distance,now-self.cmd_time<.4 and now-self.scan_time<.4,self.stopped)
        msg=Twist(); msg.linear.x=v; msg.angular.z=w; self.pub.publish(msg)
def main():
    rclpy.init(); node=Safety()
    try: rclpy.spin(node)
    finally:
        node.pub.publish(Twist()); node.destroy_node(); rclpy.shutdown()
