"""Measure freshness of actual grid messages against the same ROS simulation clock as Nav2."""
import argparse,json,math,time
from pathlib import Path
import numpy as np

def statistics(ages,gaps,limit=.5):
    if not ages:return {'samples':0,'age_p95_s':None,'fresh_fraction':0.,'max_receive_gap_wall_s':None}
    a=np.asarray(ages,dtype=float)
    return {'samples':len(a),'age_p95_s':float(np.percentile(a,95)),'fresh_fraction':float(np.mean((a>=0)&(a<=limit))),'max_receive_gap_wall_s':max(gaps) if gaps else None}

def stream_health(receive_times, source_stamps, sim_times, start, end, max_gap=2.0):
    """Account for silence at both observation boundaries and frozen ROS time."""
    if not math.isfinite(max_gap) or max_gap<=0:
        raise ValueError('Invalid wall gap threshold')
    gaps=[b-a for a,b in zip([start]+list(receive_times),list(receive_times)+[end])]
    source_progress=bool(len(source_stamps)>=2 and all(b>a for a,b in zip(source_stamps,source_stamps[1:])))
    sim_progress=bool(len(sim_times)>=2 and sim_times[-1]>sim_times[0] and all(b>=a for a,b in zip(sim_times,sim_times[1:])))
    maximum=max(gaps)
    return {'max_observation_gap_wall_s':maximum,'wall_gap_limit_s':max_gap,
            'source_timestamps_increasing':source_progress,'simulation_clock_progress':sim_progress,
            'continuous_stream':bool(receive_times and maximum<=max_gap and source_progress and sim_progress)}

def main():
    import rclpy
    from rclpy.node import Node
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data
    from nav_msgs.msg import OccupancyGrid
    p=argparse.ArgumentParser();p.add_argument('--seconds',type=float,default=12);p.add_argument('--out',required=True);p.add_argument('--max-wall-gap',type=float,default=2.0);a=p.parse_args()
    if not math.isfinite(a.seconds) or a.seconds<=0:raise ValueError('Invalid duration')
    if not math.isfinite(a.max_wall_gap) or a.max_wall_gap<=0:raise ValueError('Invalid wall gap')
    rclpy.init();n=Node('semantic_grid_preflight',parameter_overrides=[Parameter('use_sim_time',value=True)])
    ages=[];gaps=[];last=None;frames={};cells=[];receive_times=[];source_stamps=[];sim_times=[]
    def cb(msg):
        nonlocal last
        now=time.monotonic()
        if last is not None:gaps.append(now-last)
        last=now
        source=msg.header.stamp.sec*10**9+msg.header.stamp.nanosec
        sim=n.get_clock().now().nanoseconds
        receive_times.append(now);source_stamps.append(source);sim_times.append(sim)
        age=(sim-source)/1e9
        ages.append(age);frames[msg.header.frame_id]=frames.get(msg.header.frame_id,0)+1
        cells.append(sum(v==100 for v in msg.data))
    sub=n.create_subscription(OccupancyGrid,'/perception/semantic_grid',cb,qos_profile_sensor_data)
    start=time.monotonic()
    try:
        while rclpy.ok() and time.monotonic()-start<a.seconds:rclpy.spin_once(n,timeout_sec=.1)
        report={**statistics(ages,gaps),**stream_health(receive_times,source_stamps,sim_times,start,time.monotonic(),a.max_wall_gap),'frames':frames,'mean_marked_cells':float(np.mean(cells)) if cells else None,'freshness_limit_sim_s':.5,'note':'Subscriber-observed ages and wall intervals, not a proof of continuous costmap freshness.'}
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2,allow_nan=False))
    finally:n.destroy_node();rclpy.shutdown()
    # Do not attempt motion unless the stream is actually delivering mostly fresh odom grids.
    if len(ages)<5 or frames.keys()!={'odom'} or report['fresh_fraction']<.9 or not report['continuous_stream']:raise SystemExit('Semantic grid freshness preflight failed')
if __name__=='__main__':main()
