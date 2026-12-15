"""Save timestamped RGB frames for manual annotation; explicitly opt into capture."""
from pathlib import Path
import csv,time
import cv2
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
class Capture(Node):
    def __init__(self):
        super().__init__('dataset_capture')
        self.declare_parameter('output',''); self.declare_parameter('session',''); self.declare_parameter('interval_s',1.)
        session=self.get_parameter('session').value; root=self.get_parameter('output').value
        if not session or not root or Path(session).name!=session or session in ('.','..'): raise ValueError('Specify output and safe session identifier')
        self.root=Path(root)/session; self.root.mkdir(parents=True,exist_ok=False)
        self.interval=self.get_parameter('interval_s').value
        if self.interval<=0: raise ValueError('Positive interval required')
        self.last=-float('inf'); self.session=session; self.bridge=CvBridge()
        self.fp=(self.root/'capture.csv').open('w',newline=''); self.writer=csv.writer(self.fp)
        self.writer.writerow(['image','mask','session','stamp_ns','frame_id'])
        self.create_subscription(Image,'/camera/image',self.image,qos_profile_sensor_data)
    def image(self,msg):
        now=time.monotonic()
        if now-self.last<self.interval:return
        stamp=msg.header.stamp.sec*10**9+msg.header.stamp.nanosec
        path=self.root/f'{stamp}.png'
        if path.exists(): return
        if not cv2.imwrite(str(path),self.bridge.imgmsg_to_cv2(msg,desired_encoding='bgr8')): raise IOError(str(path))
        self.writer.writerow([str(path),'',self.session,stamp,msg.header.frame_id]);self.fp.flush();self.last=now
def main():
    rclpy.init();node=Capture()
    try:rclpy.spin(node)
    finally:node.fp.close();node.destroy_node();rclpy.shutdown()
