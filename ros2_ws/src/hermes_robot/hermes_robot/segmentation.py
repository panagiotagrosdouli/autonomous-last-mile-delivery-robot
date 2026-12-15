"""Pretrained Cityscapes baseline; custom checkpoint uses project taxonomy."""
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import torch
from torch.nn import functional as F

class Segmentation(Node):
    def __init__(self):
        super().__init__('segmentation')
        self.declare_parameter('checkpoint','')
        ck=self.get_parameter('checkpoint').value
        self.dev='cuda' if torch.cuda.is_available() else 'cpu'
        if ck:
            from training.model import build
            from training.labels import CLASSES
            state=torch.load(ck,map_location='cpu',weights_only=True)
            if tuple(state['classes'])!=CLASSES: raise ValueError('Taxonomy mismatch')
            self.net=build(state['model']); self.net.load_state_dict(state['state_dict']); self.baseline=False; self.size=tuple(state.get('input_size',[512,1024]))
        else:
            from transformers import SegformerForSemanticSegmentation
            self.net=SegformerForSemanticSegmentation.from_pretrained('nvidia/segformer-b0-finetuned-cityscapes-512-1024')
            self.baseline=True; self.size=(512,1024)
        self.net.to(self.dev).eval()
        self.bridge=CvBridge(); self.pub=self.create_publisher(Image,'/perception/mask',qos_profile_sensor_data)
        self.sub=self.create_subscription(Image,'/camera/image',self.image,qos_profile_sensor_data)
    @torch.inference_mode()
    def image(self,msg):
        import cv2
        im=self.bridge.imgmsg_to_cv2(msg,desired_encoding='rgb8'); h,w=im.shape[:2]
        x=cv2.resize(im,tuple(reversed(self.size))).astype(np.float32)/255.
        x=(x-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
        x=torch.from_numpy(x.transpose(2,0,1)).unsqueeze(0).to(self.dev)
        logits=self.net(pixel_values=x).logits if self.baseline else self.net(x)
        pred=F.interpolate(logits,(h,w),mode='bilinear',align_corners=False).argmax(1)[0].cpu().numpy()
        if self.baseline:
            lut=np.array([0,1,10,8,8,8,4,8,9,9,11,2,2,3,3,3,3,7,7],np.uint8)
            pred=lut[pred]
        out=self.bridge.cv2_to_imgmsg(pred.astype(np.uint8),encoding='mono8'); out.header=msg.header; self.pub.publish(out)
def main():
    rclpy.init(); node=Segmentation()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
