"""COCO pretrained SSD detector; tracks persons, vehicles and traffic lights."""
import json
import numpy as np
import torch
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
from torchvision.models.detection import ssdlite320_mobilenet_v3_large, SSDLite320_MobileNet_V3_Large_Weights
from .tracking_core import Tracker

class Detection(Node):
    def __init__(self):
        super().__init__('object_detection')
        self.declare_parameter('threshold',.55)
        self.dev='cuda' if torch.cuda.is_available() else 'cpu'
        weights=SSDLite320_MobileNet_V3_Large_Weights.DEFAULT
        self.model=ssdlite320_mobilenet_v3_large(weights=weights).to(self.dev).eval()
        self.labels=weights.meta['categories']; self.tracker=Tracker(); self.bridge=CvBridge()
        self.pub=self.create_publisher(String,'/perception/tracks',10)
        self.create_subscription(Image,'/camera/image',self.image,qos_profile_sensor_data)
    @torch.inference_mode()
    def image(self,msg):
        rgb=self.bridge.imgmsg_to_cv2(msg,desired_encoding='rgb8')
        x=torch.from_numpy(np.ascontiguousarray(rgb.transpose(2,0,1))).float().to(self.dev)/255
        pred=self.model([x])[0]; detections=[]
        for box,label,score in zip(pred['boxes'].cpu().tolist(),pred['labels'].cpu().tolist(),pred['scores'].cpu().tolist()):
            name=self.labels[label]
            if score>=self.get_parameter('threshold').value and name in ('person','car','truck','bus','bicycle','motorcycle','traffic light'):
                detections.append({'box':box,'label':name,'score':score})
        stamp=msg.header.stamp
        self.pub.publish(String(data=json.dumps({'stamp_ns':stamp.sec*10**9+stamp.nanosec,'frame_id':msg.header.frame_id,'size':[msg.width,msg.height],'tracks':self.tracker.update(detections)},allow_nan=False)))
def main():
    rclpy.init(); node=Detection()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
