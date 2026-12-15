"""Rolling semantic occupancy grid for research visualization, not a safety map."""
from array import array
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from rclpy.duration import Duration
from sensor_msgs.msg import PointCloud2
from nav_msgs.msg import OccupancyGrid
from tf2_ros import Buffer,TransformListener,TransformException

class SemanticGrid(Node):
    def __init__(self):
        super().__init__('semantic_grid')
        self.declare_parameter('frame','odom'); self.declare_parameter('resolution',.10)
        self.declare_parameter('width',200)
        self.declare_parameter('input_topic','/perception/obstacles');self.declare_parameter('output_topic','/perception/semantic_grid')
        self.frame=self.get_parameter('frame').value; self.res=self.get_parameter('resolution').value; self.width=self.get_parameter('width').value
        if self.res<=0 or self.width<1: raise ValueError('Invalid grid')
        self.tf_errors=0; self.tf=Buffer(); self.listener=TransformListener(self.tf,self)
        self.pub=self.create_publisher(OccupancyGrid,self.get_parameter('output_topic').value,10)
        self.create_subscription(PointCloud2,self.get_parameter('input_topic').value,self.cloud,qos_profile_sensor_data)
    def cloud(self,msg):
        if msg.point_step!=12 or msg.is_bigendian or msg.height!=1: return
        try: trans=self.tf.lookup_transform(self.frame,msg.header.frame_id,Time.from_msg(msg.header.stamp)).transform
        except TransformException as exc:
            self.tf_errors+=1
            if self.tf_errors in (1,10,100):self.get_logger().warn(f'Grid transform unavailable: {exc}')
            return
        q=trans.rotation; v=np.array([q.x,q.y,q.z]); t=np.array([trans.translation.x,trans.translation.y,trans.translation.z])
        xyz=np.frombuffer(bytes(msg.data),dtype='<f4').reshape(-1,3)
        xyz=xyz[np.isfinite(xyz).all(axis=1)]
        uv=np.cross(v,xyz); pts=xyz+2*(q.w*uv+np.cross(v,uv))+t
        # Grid centered on sensor position, observed obstacle cells only, others unknown.
        origin=t[:2]-self.width*self.res/2
        ij=np.floor((pts[:,:2]-origin)/self.res).astype(int)
        good=(ij>=0).all(axis=1)&(ij<self.width).all(axis=1)&(pts[:,2]>-.2)&(pts[:,2]<2)
        ij=ij[good]; grid=np.full((self.width,self.width),-1,np.int8); grid[ij[:,1],ij[:,0]]=100
        out=OccupancyGrid(); out.header=msg.header; out.header.frame_id=self.frame
        out.info.resolution=self.res; out.info.width=self.width; out.info.height=self.width
        out.info.origin.position.x=float(origin[0]); out.info.origin.position.y=float(origin[1]); out.info.origin.orientation.w=1.
        # Signed bytes match nav_msgs/OccupancyGrid; avoid per-cell Python conversion.
        out.data=array('b',grid.tobytes()); self.pub.publish(out)
def main():
    rclpy.init(); node=SemanticGrid()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
