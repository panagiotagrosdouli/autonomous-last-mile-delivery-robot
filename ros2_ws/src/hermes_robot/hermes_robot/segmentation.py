"""Pretrained Cityscapes baseline; custom checkpoint uses project taxonomy."""
import numpy as np
import time,json
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_msgs.msg import String
from rclpy.qos import QoSProfile, ReliabilityPolicy
from cv_bridge import CvBridge
import torch
from torch.nn import functional as F

def input_for(image,trained):
    """Network size with the trained pixel count and the camera's own aspect ratio, in steps of 32."""
    h,w=image;area=trained[0]*trained[1];nh=(area*h/w)**.5
    return tuple(max(64,int(round(v/32))*32) for v in (nh,nh*w/h))

class Segmentation(Node):
    def __init__(self):
        super().__init__('segmentation')
        self.declare_parameter('checkpoint','')
        self.declare_parameter('confidence_threshold',.5)
        self.declare_parameter('max_image_age_s',2.0)
        self.declare_parameter('baseline_height',512)
        self.declare_parameter('baseline_width',1024)
        ck=self.get_parameter('checkpoint').value; self.keep_aspect=False
        self.dev='cuda' if torch.cuda.is_available() else 'cpu'
        if ck:
            from training.model import build
            from training.labels import CLASSES
            state=torch.load(ck,map_location='cpu',weights_only=True)
            if tuple(state['classes'])!=CLASSES: raise ValueError('Taxonomy mismatch')
            self.net=build(state['model']); self.net.load_state_dict(state['state_dict']); self.baseline=False; self.size=tuple(state.get('input_size',[512,1024])); self.keep_aspect=bool(state.get('keep_aspect',False))
        else:
            from transformers import SegformerForSemanticSegmentation
            self.net=SegformerForSemanticSegmentation.from_pretrained('nvidia/segformer-b0-finetuned-cityscapes-512-1024')
            self.baseline=True; self.size=(int(self.get_parameter('baseline_height').value),int(self.get_parameter('baseline_width').value))
            if min(self.size)<64 or any(v%32 for v in self.size):raise ValueError('Baseline dimensions must be >=64 and multiples of 32')
        self.net.to(self.dev).eval()
        self.get_logger().info(f'Inference ready: {self.dev}, input={self.size}, source={"Cityscapes" if self.baseline else "local checkpoint"}')
        self.rejected=0
        self.bridge=CvBridge(); self.pub=self.create_publisher(Image,'/perception/mask',qos_profile_sensor_data)
        self.conf_pub=self.create_publisher(Image,'/perception/confidence',qos_profile_sensor_data)
        self.stats=self.create_publisher(String,'/perception/latency',10)
        self.sub=self.create_subscription(Image,'/camera/image',self.image,QoSProfile(depth=1,reliability=ReliabilityPolicy.BEST_EFFORT))
    @torch.inference_mode()
    def image(self,msg):
        import cv2
        start=time.perf_counter()
        stamp=msg.header.stamp.sec*10**9+msg.header.stamp.nanosec
        age_s=(self.get_clock().now().nanoseconds-stamp)/1e9
        if age_s<0 or age_s>self.get_parameter('max_image_age_s').value:
            self.rejected+=1
            if self.rejected in (1,10,100):self.get_logger().warn(f'Rejected image age={age_s:.3f}s; check ROS clock and sensor timestamps')
            return
        im=self.bridge.imgmsg_to_cv2(msg,desired_encoding='rgb8'); h,w=im.shape[:2]
        size=input_for((h,w),self.size) if self.keep_aspect else self.size
        x=cv2.resize(im,tuple(reversed(size))).astype(np.float32)/255.
        x=(x-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
        x=torch.from_numpy(x.transpose(2,0,1)).unsqueeze(0).to(self.dev)
        logits=self.net(pixel_values=x).logits if self.baseline else self.net(x)
        # Decide at network resolution, then nearest-upsample labels to the depth image size.
        prob=F.interpolate(logits,size,mode='bilinear',align_corners=False).softmax(1)
        conf,pred=prob.max(1); pred=pred[0].cpu().numpy().astype(np.uint8); conf=conf[0].cpu().numpy()
        if self.baseline:
            lut=np.array([0,1,10,8,8,8,4,8,9,9,11,2,2,3,3,3,3,7,7],np.uint8)
            pred=lut[pred]
        pred=pred.astype(np.uint8)
        pred[conf<self.get_parameter('confidence_threshold').value]=255
        pred=cv2.resize(pred,(w,h),interpolation=cv2.INTER_NEAREST)
        out=self.bridge.cv2_to_imgmsg(pred,encoding='mono8'); out.header=msg.header; self.pub.publish(out)
        if self.conf_pub.get_subscription_count():
            conf=cv2.resize(conf.astype(np.float32),(w,h),interpolation=cv2.INTER_NEAREST)
            c=self.bridge.cv2_to_imgmsg(conf,encoding='32FC1'); c.header=msg.header; self.conf_pub.publish(c)
        age=(self.get_clock().now().nanoseconds-stamp)/1e9
        self.stats.publish(String(data=json.dumps({'stamp_ns':stamp,'processing_ms':1000*(time.perf_counter()-start),'image_age_sim_or_ros_ms':1000*age,'unknown_fraction':float((pred==255).mean())})))
def main():
    rclpy.init(); node=Segmentation()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
