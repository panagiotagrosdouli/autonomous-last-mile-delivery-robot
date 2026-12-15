import json
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image
from std_msgs.msg import String
from cv_bridge import CvBridge
from collections import OrderedDict
from .traffic_core import classify

class TrafficState(Node):
    def __init__(self):
        super().__init__('traffic_state')
        self.frames=OrderedDict(); self.bridge=CvBridge()
        self.pub=self.create_publisher(String,'/perception/traffic_state',10)
        self.create_subscription(Image,'/camera/image',self.image,qos_profile_sensor_data)
        self.create_subscription(String,'/perception/tracks',self.tracks,10)
    def image(self,msg):
        key=msg.header.stamp.sec*10**9+msg.header.stamp.nanosec
        self.frames[key]=self.bridge.imgmsg_to_cv2(msg,desired_encoding='rgb8')
        while len(self.frames)>15: self.frames.popitem(last=False)
    def tracks(self,msg):
        try: data=json.loads(msg.data); rgb=self.frames.get(data['stamp_ns'])
        except (ValueError,KeyError,TypeError): return
        states=[]
        if rgb is not None:
            h,w=rgb.shape[:2]
            for t in data['tracks']:
                if t['label']!='traffic light': continue
                x1,y1,x2,y2=map(int,t['box'])
                crop=rgb[max(y1,0):min(y2,h),max(x1,0):min(x2,w)]
                states.append({'track_id':t['track_id'],'state':classify(crop)})
        self.pub.publish(String(data=json.dumps({'stamp_ns':data['stamp_ns'],'signals':states,'crossing_authorized':False})))
def main():
    rclpy.init(); node=TrafficState()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
