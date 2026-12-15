"""Publish real held-out RGB photos via ROS and score returned mask messages.
No simulated sensor measurements, no Nav2 or actuator commands."""
import argparse,json,time,math
from pathlib import Path
import numpy as np
from PIL import Image
from training.labels import CLASSES
from training.provenance import split_identity
from evaluation.replay_metrics import accumulate,summarize

def main():
    import rclpy
    from rclpy.node import Node
    from rclpy.qos import qos_profile_sensor_data
    from sensor_msgs.msg import Image as Msg
    from cv_bridge import CvBridge
    p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--out',required=True);p.add_argument('--timeout',type=float,default=30);a=p.parse_args()
    if not math.isfinite(a.timeout) or a.timeout<=0:raise ValueError('Invalid timeout')
    root=Path(a.data)/'test'
    files=sorted(x for x in (root/'images').iterdir() if x.suffix.lower() in ('.png','.jpg','.jpeg'))
    if not files:raise ValueError('No real test images')
    identity=split_identity(a.data,'test')
    rclpy.init();n=Node('real_image_replay_evaluation');bridge=CvBridge()
    pub=n.create_publisher(Msg,'/camera/image',qos_profile_sensor_data)
    pending={'stamp':None,'mask':None}
    def cb(msg):
        stamp=msg.header.stamp.sec*10**9+msg.header.stamp.nanosec
        if stamp==pending['stamp'] and msg.header.frame_id=='dataset_rgb_replay':
            pending['mask']=bridge.imgmsg_to_cv2(msg,desired_encoding='mono8').copy()
    sub=n.create_subscription(Msg,'/perception/mask',cb,qos_profile_sensor_data)
    cm=np.zeros((len(CLASSES),len(CLASSES)+1),np.int64);times=[]
    try:
        until=time.monotonic()+a.timeout
        while rclpy.ok() and time.monotonic()<until:
            if pub.get_subscription_count()>0 and sub.get_publisher_count()>0:break
            rclpy.spin_once(n,timeout_sec=.1)
        if pub.get_subscription_count()==0 or sub.get_publisher_count()==0:raise RuntimeError('Model ROS topics not discovered')
        if n.count_publishers('/camera/image')!=1 or sub.get_publisher_count()!=1:raise RuntimeError('Conflicting RGB or mask publishers; use isolated ROS domain')
        for path in files:
            rgb=np.asarray(Image.open(path).convert('RGB'));target=np.asarray(Image.open(root/'masks'/f'{path.stem}.png'))
            if target.shape!=rgb.shape[:2]:raise ValueError(f'Unaligned ground truth: {path.name}')
            msg=bridge.cv2_to_imgmsg(rgb,encoding='rgb8');stamp=n.get_clock().now();msg.header.stamp=stamp.to_msg();msg.header.frame_id='dataset_rgb_replay'
            pending.update(stamp=stamp.nanoseconds,mask=None)
            start=time.monotonic();pub.publish(msg)
            while pending['mask'] is None and rclpy.ok() and time.monotonic()-start<a.timeout:rclpy.spin_once(n,timeout_sec=.05)
            if pending['mask'] is None:raise RuntimeError(f'No matching ROS mask for {path.name}')
            pred=pending['mask']
            if pred.shape!=target.shape:raise ValueError('Mask dimensions differ')
            times.append(1000*(time.monotonic()-start));cm+=accumulate(target,pred,len(CLASSES))
        report={'images':len(files),'test_content_sha256':identity['sha256'],'source':'real RGB photos + human ground-truth masks, ROS 2 replay, no depth/odometry',
            'roundtrip_p50_ms':float(np.percentile(times,50)),'roundtrip_p95_ms':float(np.percentile(times,95)),**summarize(cm,CLASSES)}
        out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2,allow_nan=False))
    finally:n.destroy_node();rclpy.shutdown()
if __name__=='__main__':main()
