"""Measure freshness of actual grid messages against the same ROS simulation clock as Nav2."""
import argparse,json,math,time
from pathlib import Path
import numpy as np

def statistics(ages,gaps,limit=.5):
    if not ages:return {'samples':0,'age_p95_s':None,'fresh_fraction':0.,'max_receive_gap_wall_s':None}
    a=np.asarray(ages,dtype=float)
    return {'samples':len(a),'age_p95_s':float(np.percentile(a,95)),'fresh_fraction':float(np.mean((a>=0)&(a<=limit))),'max_receive_gap_wall_s':max(gaps) if gaps else None}

def advancing(stamps):
    return bool(stamps) and stamps[0]>0 and all(b>a for a,b in zip(stamps,stamps[1:]))


def main():
    import rclpy
    from rclpy.node import Node
    from rclpy.parameter import Parameter
    from rclpy.qos import qos_profile_sensor_data
    from nav_msgs.msg import OccupancyGrid
    p=argparse.ArgumentParser();p.add_argument('--seconds',type=float,default=12);p.add_argument('--out',required=True);a=p.parse_args()
    if not math.isfinite(a.seconds) or a.seconds<=0:raise ValueError('Invalid duration')
    rclpy.init();n=Node('semantic_grid_preflight',parameter_overrides=[Parameter('use_sim_time',value=True)])
    sampled=[]; latencies=[]; next_sample=0
    from std_msgs.msg import String
    def latency(msg):
        try:
            v=json.loads(msg.data)
            pair=[float(v['processing_ms']),float(v['image_age_sim_or_ros_ms'])]
            if all(math.isfinite(x) for x in pair):latencies.append(pair)
        except (KeyError,ValueError,TypeError):
            return
    n.create_subscription(String,'/perception/latency',latency,10)
    stamps=[];ages=[];gaps=[];last=None;frames={};cells=[]
    def cb(msg):
        nonlocal last
        now=time.monotonic()
        if last is not None:gaps.append(now-last)
        last=now
        age=(n.get_clock().now().nanoseconds-msg.header.stamp.sec*10**9-msg.header.stamp.nanosec)/1e9
        stamps.append(msg.header.stamp.sec*10**9+msg.header.stamp.nanosec)
        ages.append(age);frames[msg.header.frame_id]=frames.get(msg.header.frame_id,0)+1
        cells.append(sum(v==100 for v in msg.data))
    sub=n.create_subscription(OccupancyGrid,'/perception/semantic_grid',cb,qos_profile_sensor_data)
    start=time.monotonic()
    try:
        while rclpy.ok() and time.monotonic()-start<a.seconds:
            rclpy.spin_once(n,timeout_sec=.04)
            if stamps and time.monotonic()>=next_sample:
                sampled.append((n.get_clock().now().nanoseconds-stamps[-1])/1e9)
                next_sample=time.monotonic()+.05
        report={'advancing':advancing(stamps),**statistics(ages,gaps),'frames':frames,'mean_marked_cells':float(np.mean(cells)) if cells else None,'freshness_limit_sim_s':.5,'note':'Subscriber-observed ages and wall intervals, not a proof of continuous costmap freshness.'}
        report['latest_grid_polled_wall_time']=statistics(sampled,[])
        report['inference_samples']=len(latencies)
        if latencies:
            report['processing_p95_wall_ms'],report['mask_age_p95_sim_ms']=np.percentile(latencies,95,axis=0).tolist()
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2,allow_nan=False))
    finally:n.destroy_node();rclpy.shutdown()
    # Do not attempt motion unless the stream is actually delivering mostly fresh odom grids.
    if not advancing(stamps) or len(ages)<5 or frames.keys()!={'odom'} or report['fresh_fraction']<.9 or report['latest_grid_polled_wall_time']['fresh_fraction']<.9:raise SystemExit('Semantic grid freshness preflight failed')
if __name__=='__main__':main()
