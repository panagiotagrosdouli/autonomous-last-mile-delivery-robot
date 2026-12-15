import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from message_filters import Subscriber,TimeSynchronizer
from cv_bridge import CvBridge
from sensor_msgs.msg import Image

class Overlay(Node):
    def __init__(self):
        super().__init__('semantic_overlay'); self.bridge=CvBridge()
        self.pub=self.create_publisher(Image,'/perception/overlay',qos_profile_sensor_data)
        self.image=Subscriber(self,Image,'/camera/image',qos_profile=qos_profile_sensor_data)
        self.mask=Subscriber(self,Image,'/perception/mask',qos_profile=qos_profile_sensor_data)
        self.sync=TimeSynchronizer([self.image,self.mask],60); self.sync.registerCallback(self.render)
        self.palette=np.zeros((256,3),np.uint8)
        self.palette[:13]=[[128,64,128],[244,35,232],[220,20,60],[0,0,142],[250,170,30],[255,255,255],[161,98,7],[70,130,180],[100,100,100],[107,142,35],[70,70,70],[80,170,230],[22,22,22]]
    def render(self,image,mask):
        rgb=self.bridge.imgmsg_to_cv2(image,desired_encoding='rgb8'); ids=self.bridge.imgmsg_to_cv2(mask,desired_encoding='mono8')
        if rgb.shape[:2]!=ids.shape: return
        out=self.bridge.cv2_to_imgmsg((.55*rgb+.45*self.palette[ids]).astype(np.uint8),encoding='rgb8')
        out.header=image.header; self.pub.publish(out)
def main():
    rclpy.init(); node=Overlay()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
