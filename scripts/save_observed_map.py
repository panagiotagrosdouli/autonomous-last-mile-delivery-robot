"""Export an actually received SLAM OccupancyGrid; never generate a reference map."""
import argparse,json,math,time
from pathlib import Path
import numpy as np
from PIL import Image

def occupancy_to_pgm(data,width,height):
    if width<=0 or height<=0 or len(data)!=width*height:raise ValueError('Invalid map dimensions')
    grid=np.asarray(data).reshape(height,width)
    if np.any((grid<-1)|(grid>100)):raise ValueError('Invalid occupancy values')
    pgm=np.full(grid.shape,128,np.uint8)  # occupancy ~0.498, strictly between free and occupied thresholds
    pgm[(grid>=0)&(grid<=25)]=254
    pgm[grid>=65]=0
    return pgm[::-1],{'free_cells':int((pgm==254).sum()),'occupied_cells':int((pgm==0).sum()),'unknown_cells':int((pgm==128).sum())}

def main():
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import QoSProfile,DurabilityPolicy,ReliabilityPolicy
    from nav_msgs.msg import OccupancyGrid
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--timeout',type=float,default=30);a=p.parse_args()
    rclpy.init();node=Node('observed_map_export');received=[]
    qos=QoSProfile(depth=1,durability=DurabilityPolicy.TRANSIENT_LOCAL,reliability=ReliabilityPolicy.RELIABLE)
    sub=node.create_subscription(OccupancyGrid,'/map',received.append,qos)
    try:
        until=time.monotonic()+a.timeout
        while not received and rclpy.ok() and time.monotonic()<until:rclpy.spin_once(node,timeout_sec=.2)
        if not received:raise RuntimeError('No SLAM map received')
        m=received[-1];i=m.info
        if m.header.frame_id!='map' or not math.isfinite(i.resolution) or i.resolution<=0:raise ValueError('Invalid map frame or resolution')
        q=i.origin.orientation
        yaw=math.atan2(2*(q.w*q.z+q.x*q.y),1-2*(q.y*q.y+q.z*q.z))
        img,stats=occupancy_to_pgm(m.data,i.width,i.height)
        if not stats['free_cells'] or not stats['occupied_cells']:raise ValueError('Map has no observed free/occupied structure')
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True)
        Image.fromarray(img).save(out.with_suffix('.pgm'))
        origin=[i.origin.position.x,i.origin.position.y,yaw]
        out.with_suffix('.yaml').write_text(f'image: {out.name}.pgm\nmode: trinary\nresolution: {i.resolution}\norigin: {origin}\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.25\n')
        report={'frame':m.header.frame_id,'stamp_ns':m.header.stamp.sec*10**9+m.header.stamp.nanosec,'width':i.width,'height':i.height,'resolution_m':i.resolution,'origin':origin,**stats}
        out.with_suffix('.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
    finally:node.destroy_node();rclpy.shutdown()
if __name__=='__main__':main()
