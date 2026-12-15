"""Accumulate static semantic obstacle evidence only; never used as safety clearance."""
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile,DurabilityPolicy
from nav_msgs.msg import OccupancyGrid
from std_srvs.srv import Trigger

class PersistentMap(Node):
    def __init__(self):
        super().__init__('persistent_semantic_map')
        self.declare_parameter('resolution',.1); self.declare_parameter('width',400)
        self.res=self.get_parameter('resolution').value;self.n=self.get_parameter('width').value
        if self.res<=0 or not 1<=self.n<=2000:raise ValueError('Invalid grid')
        self.origin=-self.n*self.res/2
        self.hits=np.zeros((self.n,self.n),np.uint16)
        qos=QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL)
        self.pub=self.create_publisher(OccupancyGrid,'/perception/persistent_map',qos)
        self.create_subscription(OccupancyGrid,'/perception/static_grid',self.grid,10)
        self.create_service(Trigger,'/perception/reset_persistent_map',self.reset)
    def reset(self,req,res):
        self.hits.fill(0); self.publish();res.success=True;return res
    def grid(self,msg):
        i=msg.info
        if msg.header.frame_id!='map' or abs(i.resolution-self.res)>1e-5 or len(msg.data)!=i.width*i.height:return
        q=i.origin.orientation
        if abs(q.x)+abs(q.y)+abs(q.z)+abs(q.w-1)>1e-5:return
        y,x=np.nonzero(np.asarray(msg.data).reshape(i.height,i.width)==100)
        gx=np.floor((i.origin.position.x+(x+.5)*i.resolution-self.origin)/self.res).astype(int)
        gy=np.floor((i.origin.position.y+(y+.5)*i.resolution-self.origin)/self.res).astype(int)
        good=(gx>=0)&(gy>=0)&(gx<self.n)&(gy<self.n)
        idx=(gy[good],gx[good]); self.hits[idx]=np.minimum(self.hits[idx].astype(np.uint32)+1,65535)
        self.publish()
    def publish(self):
        msg=OccupancyGrid();msg.header.frame_id='map';msg.header.stamp=self.get_clock().now().to_msg()
        msg.info.resolution=self.res;msg.info.width=self.n;msg.info.height=self.n;msg.info.origin.position.x=self.origin;msg.info.origin.position.y=self.origin;msg.info.origin.orientation.w=1.
        msg.data=np.where(self.hits>=3,100,-1).astype(np.int8).ravel().tolist();self.pub.publish(msg)
def main():
    rclpy.init();node=PersistentMap()
    try:rclpy.spin(node)
    finally:node.destroy_node();rclpy.shutdown()
