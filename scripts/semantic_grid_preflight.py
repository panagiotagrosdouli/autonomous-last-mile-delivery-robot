"""Measure freshness of actual grid messages against the same ROS simulation clock as Nav2."""
import argparse,json,math,time
from pathlib import Path
import numpy as np

def statistics(ages,gaps,limit=.5):
    if not ages:return {'samples':0,'age_p95_s':None,'fresh_fraction':0.,'max_receive_gap_wall_s':None}
    a=np.asarray(ages,dtype=float)
    return {'samples':len(a),'age_p95_s':float(np.percentile(a,95)),'fresh_fraction':float(np.mean((a>=0)&(a<=limit))),'max_receive_gap_wall_s':max(gaps) if gaps else None}

def main():
    import rclpy
    from rclpy.node import Node
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data
    from nav_msgs.msg import OccupancyGrid
    p=argparse.ArgumentParser();p.add_argument('--seconds',type=float,default=12);p.add_argument('--out',required=True);a=p.parse_args()
    if not math.isfinite(a.seconds) or a.seconds<=0:raise ValueError('Invalid duration')
    rclpy.init();n=Node('semantic_grid_preflight',parameter_overrides=[Parameter('use_sim_time',value=True)])
    ages=[];gaps=[];last=None;frames={};cells=[];before_clock=0
    def cb(msg):
        nonlocal last,before_clock
        # Until this node discovers /clock its time is zero, so an age would be meaningless.
        if n.get_clock().now().nanoseconds==0:before_clock+=1;return
        now=time.monotonic()
        if last is not None:gaps.append(now-last)
        last=now
        age=(n.get_clock().now().nanoseconds-msg.header.stamp.sec*10**9-msg.header.stamp.nanosec)/1e9
        ages.append(age);frames[msg.header.frame_id]=frames.get(msg.header.frame_id,0)+1
        cells.append(sum(v==100 for v in msg.data))
    sub=n.create_subscription(OccupancyGrid,'/perception/semantic_grid',cb,qos_profile_sensor_data)
    try:
        until=time.monotonic()+30
        while rclpy.ok() and n.get_clock().now().nanoseconds==0 and time.monotonic()<until:rclpy.spin_once(n,timeout_sec=.1)
        start=time.monotonic()
        while rclpy.ok() and time.monotonic()-start<a.seconds:rclpy.spin_once(n,timeout_sec=.1)
        report={**statistics(ages,gaps),'age_min_s':min(ages) if ages else None,'messages_before_clock':before_clock,'frames':frames,'mean_marked_cells':float(np.mean(cells)) if cells else None,'freshness_limit_sim_s':.5,'note':'Subscriber-observed ages and wall intervals, not a proof of continuous costmap freshness.'}
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2,allow_nan=False))
    finally:n.destroy_node();rclpy.shutdown()
    # Do not attempt motion unless the stream is actually delivering mostly fresh odom grids.
    if len(ages)<5 or frames.keys()!={'odom'} or report['fresh_fraction']<.9:raise SystemExit('Semantic grid freshness preflight failed')
if __name__=='__main__':main()
