"""Acceptance checks on observed simulator bag, not synthetic test fixtures."""
import argparse,hashlib,json
from pathlib import Path
from training.provenance import sha256_file

EXPECTED={'/camera/image':'sensor_msgs/msg/Image','/camera/depth_image':'sensor_msgs/msg/Image','/camera/camera_info':'sensor_msgs/msg/CameraInfo','/scan':'sensor_msgs/msg/LaserScan','/odom':'nav_msgs/msg/Odometry','/imu/data':'sensor_msgs/msg/Imu','/gps/fix':'sensor_msgs/msg/NavSatFix'}

def validate(audit,motion):
    sensors=audit['sensors']
    for name,typ in EXPECTED.items():
        row=sensors.get(name,{})
        if row.get('type')!=typ or row.get('messages',0)<2 or row.get('duration_s',0)<=0 or row.get('timestamp_regressions')!=0:raise ValueError(f'Incomplete sensor recording: {name}')
    if motion.get('motion_distance_m',0)<.08 or not all(motion.get(k) is True for k in ('motion_forwarded','watchdog_zero','estop_zero','estop_latched','reset_zero','reset_accepts_new_command','stationary_after_stop')):raise ValueError('Motion checks not passed')
    if any(t not in {*EXPECTED,'/tf','/tf_static'} for t in audit['all_topics']):raise ValueError('Unexpected recorded topic')

def main():
    p=argparse.ArgumentParser();p.add_argument('--root',required=True);a=p.parse_args()
    root=Path(a.root);audit=json.loads((root/'sensor_audit.json').read_text());motion=json.loads((root/'motion.json').read_text())
    validate(audit,motion)
    files=sorted(p for p in (root/'bag').rglob('*') if p.is_file())
    if not files:raise ValueError('Bag files missing')
    report={'source':'Gazebo simulation, not physical robot data','sensor_topics':len(EXPECTED),'motion_distance_m':motion['motion_distance_m'],'bag_files':[{ 'path':str(x.relative_to(root)), 'bytes':x.stat().st_size,'sha256':sha256_file(x)} for x in files],'note':'No semantic ground-truth labels; this is a multimodal sensor recording, not an annotated segmentation training dataset.'}
    (root/'dataset_manifest.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
