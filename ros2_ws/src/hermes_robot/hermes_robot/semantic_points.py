"""Project classified obstacles using aligned depth; exact geometry and TF must be validated."""
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import Image,CameraInfo,PointCloud2,PointField
from cv_bridge import CvBridge
from message_filters import Subscriber,ApproximateTimeSynchronizer

class SemanticPoints(Node):
    def __init__(self):
        super().__init__('semantic_points'); self.bridge=CvBridge(); self.info=None; self.rejected={}
        self.create_subscription(CameraInfo,'/camera/camera_info',self.calib,qos_profile_sensor_data)
        self.mask=Subscriber(self,Image,'/perception/mask',qos_profile=qos_profile_sensor_data)
        self.depth=Subscriber(self,Image,'/camera/depth_image',qos_profile=qos_profile_sensor_data)
        self.sync=ApproximateTimeSynchronizer([self.mask,self.depth],60,.035); self.sync.registerCallback(self.project)
        self.pub=self.create_publisher(PointCloud2,'/perception/obstacles',qos_profile_sensor_data)
        self.static_pub=self.create_publisher(PointCloud2,'/perception/static_points',qos_profile_sensor_data)
    def reject(self,reason):
        self.rejected[reason]=self.rejected.get(reason,0)+1
        if self.rejected[reason] in (1,10,100): self.get_logger().warn(reason)
    def calib(self,msg): self.info=msg
    def project(self,mask,depth):
        info=self.info
        if info is None: self.reject('No camera calibration'); return
        if mask.header.frame_id!=depth.header.frame_id or info.header.frame_id!=depth.header.frame_id:
            self.reject(f'Unaligned frames: {mask.header.frame_id!r}, {depth.header.frame_id!r}, {info.header.frame_id!r}'); return
        times=[m.header.stamp.sec*10**9+m.header.stamp.nanosec for m in (mask,depth)]
        if (min(times)<=0 or abs(times[0]-times[1])>35000000 or
                depth.header.frame_id!='camera_optical_frame'):
            self.reject('Invalid optical frame or acquisition time'); return
        labels=self.bridge.imgmsg_to_cv2(mask,desired_encoding='mono8')
        z=self.bridge.imgmsg_to_cv2(depth,desired_encoding='passthrough').astype(np.float32)
        if depth.encoding=='16UC1': z*=.001
        elif depth.encoding!='32FC1': self.reject(f'Unsupported depth encoding: {depth.encoding}'); return
        if z.shape!=labels.shape or z.shape!=(info.height,info.width): self.reject('RGB-D or calibration dimensions differ'); return
        fx,fy,cx,cy=info.k[0],info.k[4],info.k[2],info.k[5]
        if not np.isfinite([fx,fy,cx,cy]).all() or fx<=0 or fy<=0: self.reject('Invalid camera intrinsics'); return
        valid=np.isin(labels,[0,2,3,4,5,6,7,8,9,10,255]) & np.isfinite(z) & (z>.15) & (z<8)
        self.emit(valid,z,fx,fy,cx,cy,depth,self.pub)
        static=np.isin(labels,[0,5,6,9,10]) & np.isfinite(z) & (z>.15) & (z<8)
        self.emit(static,z,fx,fy,cx,cy,depth,self.static_pub)
    def emit(self,valid,z,fx,fy,cx,cy,depth,pub):
        v,u=np.nonzero(valid); v,u=v[::4],u[::4]; zz=z[v,u]
        xyz=np.column_stack(((u-cx)*zz/fx,(v-cy)*zz/fy,zz)).astype('<f4')
        out=PointCloud2(); out.header=depth.header; out.height=1; out.width=len(xyz)
        out.fields=[PointField(name=n,offset=i*4,datatype=PointField.FLOAT32,count=1) for i,n in enumerate('xyz')]
        out.point_step=12; out.row_step=12*len(xyz); out.is_dense=True; out.data=xyz.tobytes(); pub.publish(out)
def main():
    rclpy.init(); node=SemanticPoints()
    try: rclpy.spin(node)
    finally: node.destroy_node(); rclpy.shutdown()
