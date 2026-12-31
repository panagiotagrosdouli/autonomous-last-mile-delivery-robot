"""Latched keepout grid for the simulated sidewalk edge (simulation only).

LiDAR and the occupancy map cannot show a 0.12 m drop, so Nav2 may plan over the curb.
This grid comes from the known world file, separate from the AMCL map, which must only
hold what the LiDAR sees. OFFSET moves the lethal line outside the edge because the
costmaps inflate by the gate radius (0.68 m) while a curb only needs the wheelbase inside:
0.68 - 0.30 = 0.38 m between the robot centre and the edge."""
import argparse
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
OFFSET=.30
WORLD=Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot/worlds/urban.sdf'

def keepout(res=.05,origin=(-15.,-10.),size=(30.,20.),offset=OFFSET):
    m=next(x for x in ET.parse(WORLD).findall('.//world/model') if x.get('name')=='sidewalk')
    px,py=map(float,m.findtext('pose').split()[:2]);sx,sy=map(float,m.findtext('link/collision/geometry/box/size').split()[:2])
    w,h=(int(round(v/res)) for v in size)
    x,y=np.meshgrid(origin[0]+(np.arange(w)+.5)*res,origin[1]+(np.arange(h)+.5)*res)
    inside=(abs(x-px)<sx/2+offset)&(abs(y-py)<sy/2+offset)
    grid=np.where(inside,0,100).astype(np.int8)
    # This layer replaces the static layer's cells, so it carries the same known obstacles.
    for o in ET.parse(WORLD).findall('.//world/model'):
        box=o.findtext('link/collision/geometry/box/size')
        if o.get('name') in ('ground','sidewalk') or box is None:continue
        ox,oy=map(float,o.findtext('pose').split()[:2]);bx,by=map(float,box.split()[:2])
        grid[(abs(x-ox)<=bx/2)&(abs(y-oy)<=by/2)]=100
    return grid

def main():
    p=argparse.ArgumentParser();p.add_argument('--simulation-only',action='store_true',required=True);p.parse_args()
    from array import array
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import QoSProfile,DurabilityPolicy
    from nav_msgs.msg import OccupancyGrid
    grid=keepout();rclpy.init();n=Node('sidewalk_keepout')
    pub=n.create_publisher(OccupancyGrid,'/sidewalk_keepout',QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL))
    m=OccupancyGrid();m.header.frame_id='map';m.info.resolution=.05;m.info.height,m.info.width=grid.shape
    m.info.origin.position.x=-15.;m.info.origin.position.y=-10.;m.info.origin.orientation.w=1.;m.data=array('b',grid.tobytes());pub.publish(m)
    try:rclpy.spin(n)
    except Exception:pass
if __name__=='__main__':main()
