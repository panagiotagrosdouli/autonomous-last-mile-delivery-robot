"""Monitor observed ROS image/mask rates and processing latency. No control publishers."""
import argparse,json,math,time
from pathlib import Path
import numpy as np

def summary(values):
    if not values:return {'samples':0,'p50_ms':None,'p95_ms':None}
    a=np.asarray(values,dtype=float)
    if not np.isfinite(a).all() or (a<0).any():raise ValueError('Invalid latency')
    return {'samples':len(a),'p50_ms':float(np.percentile(a,50)),'p95_ms':float(np.percentile(a,95))}

def main():
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Image
    from std_msgs.msg import String
    p=argparse.ArgumentParser();p.add_argument('--seconds',type=float,default=60);p.add_argument('--window',type=float,default=5);p.add_argument('--out',required=True);a=p.parse_args()
    if not math.isfinite(a.seconds) or not math.isfinite(a.window) or min(a.seconds,a.window)<=0:raise ValueError('Invalid duration')
    rclpy.init();n=Node('hermes_performance_monitor');counts={'rgb':0,'mask':0};processing=[];age=[];unknown=[];invalid=0
    def rgb(_):counts['rgb']+=1
    def mask(_):counts['mask']+=1
    def stats(msg):
        nonlocal invalid
        try:
            d=json.loads(msg.data);p_ms=float(d['processing_ms']);a_ms=float(d['image_age_sim_or_ros_ms']);u=float(d['unknown_fraction'])
            if not all(map(math.isfinite,(p_ms,a_ms,u))) or p_ms<0 or a_ms<0 or not 0<=u<=1:raise ValueError()
        except (ValueError,TypeError,KeyError):invalid+=1;return
        processing.append(p_ms);age.append(a_ms);unknown.append(u)
    subs=[n.create_subscription(Image,'/camera/image',rgb,qos_profile_sensor_data),n.create_subscription(Image,'/perception/mask',mask,qos_profile_sensor_data),n.create_subscription(String,'/perception/latency',stats,10)]
    start=last=time.monotonic();previous=counts.copy();windows=[]
    try:
        while rclpy.ok() and time.monotonic()-start<a.seconds:
            rclpy.spin_once(n,timeout_sec=.1);now=time.monotonic()
            if now-last>=a.window:
                win={'elapsed_wall_s':now-start,'rgb_hz':(counts['rgb']-previous['rgb'])/(now-last),'mask_hz':(counts['mask']-previous['mask'])/(now-last)}
                windows.append(win);print(json.dumps(win),flush=True);last=now;previous=counts.copy()
    except KeyboardInterrupt:pass
    finally:
        elapsed=max(time.monotonic()-start,1e-6)
        report={'elapsed_wall_s':elapsed,'received_rgb_messages':counts['rgb'],'received_mask_messages':counts['mask'],'rgb_wall_hz':counts['rgb']/elapsed,'mask_wall_hz':counts['mask']/elapsed,'processing':summary(processing),'image_age_sim_or_ros':summary(age),'mean_unknown_fraction':float(np.mean(unknown)) if unknown else None,'invalid_stats':invalid,'windows':windows,'note':'Subscriber-observed wall rates are not matched-frame drop counts. Image age uses the model node ROS clock; simulated time differs from wall latency. No physical performance claim.'}
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2,allow_nan=False))
        n.destroy_node();rclpy.shutdown()
    if not counts['rgb'] or not counts['mask'] or not processing:raise SystemExit('No complete observed data')
if __name__=='__main__':main()
