"""Rolling semantic occupancy grid for research visualization, not a safety map."""
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.time import Time
from sensor_msgs.msg import PointCloud2
from nav_msgs.msg import OccupancyGrid
from tf2_ros import Buffer,TransformListener,TransformException
from .semantic_cloud import decode_xyz, obstacle_indices

class SemanticGrid(Node):
    def __init__(self):
        super().__init__('semantic_grid')
        self.declare_parameter('frame','odom'); self.declare_parameter('resolution',.10)
        self.declare_parameter('width',200)
        self.declare_parameter('input_topic','/perception/obstacles');self.declare_parameter('output_topic','/perception/semantic_grid')
        self.frame=self.get_parameter('frame').value; self.res=self.get_parameter('resolution').value; self.width=self.get_parameter('width').value
        if not np.isfinite(self.res) or self.res<=0 or self.width<1: raise ValueError('Invalid grid')
        self.tf_errors=0; self.invalid_clouds=0; self.tf=Buffer(); self.listener=TransformListener(self.tf,self)
        self.pub=self.create_publisher(OccupancyGrid,self.get_parameter('output_topic').value,10)
        self.create_subscription(PointCloud2,self.get_parameter('input_topic').value,self.cloud,qos_profile_sensor_data)
    def cloud(self,msg):
        try:
            if not msg.header.frame_id or not (msg.header.stamp.sec or msg.header.stamp.nanosec):
                raise ValueError('Missing source frame or timestamp')
            xyz=decode_xyz(msg)
        except ValueError as exc:
            self.invalid_clouds+=1
            if self.invalid_clouds in (1,10,100):self.get_logger().warn(f'Rejected cloud: {exc}')
            return
        try: trans=self.tf.lookup_transform(self.frame,msg.header.frame_id,Time.from_msg(msg.header.stamp)).transform
        except TransformException as exc:
            self.tf_errors+=1
            if self.tf_errors in (1,10,100):self.get_logger().warn(f'Grid transform unavailable: {exc}')
            return
        q=trans.rotation; t=trans.translation
        try:
            origin,ij=obstacle_indices(xyz,(q.x,q.y,q.z,q.w),(t.x,t.y,t.z),self.res,self.width)
        except ValueError as exc:
            self.invalid_clouds+=1
            if self.invalid_clouds in (1,10,100):self.get_logger().warn(f'Rejected transform: {exc}')
            return
        grid=np.full((self.width,self.width),-1,np.int8); grid[ij[:,1],ij[:,0]]=100
        out=OccupancyGrid(); out.header=msg.header; out.header.frame_id=self.frame
        out.info.resolution=self.res; out.info.width=self.width; out.info.height=self.width
        out.info.origin.position.x=float(origin[0]); out.info.origin.position.y=float(origin[1]); out.info.origin.orientation.w=1.
        out.data=grid.ravel().tolist(); self.pub.publish(out)
def main():
    rclpy.init(); node=SemanticGrid()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
