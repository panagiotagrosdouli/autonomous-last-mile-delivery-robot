"""Pixel-level traversability, not a proof of geometric clearance."""
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from cv_bridge import CvBridge
from sensor_msgs.msg import Image

def costs(labels):
    out=np.full(labels.shape,255,np.uint8)
    out[labels==1]=0
    out[np.isin(labels,[0,2,3,4,5,6,7,8,9,10])]=254
    return out

class Traversability(Node):
    def __init__(self):
        super().__init__('traversability')
        self.bridge=CvBridge(); self.pub=self.create_publisher(Image,'/perception/traversability',qos_profile_sensor_data)
        self.create_subscription(Image,'/perception/mask',self.mask,qos_profile_sensor_data)
    def mask(self,msg):
        data=costs(self.bridge.imgmsg_to_cv2(msg,desired_encoding='mono8'))
        out=self.bridge.cv2_to_imgmsg(data,encoding='mono8'); out.header=msg.header; self.pub.publish(out)
def main():
    rclpy.init(); node=Traversability()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
