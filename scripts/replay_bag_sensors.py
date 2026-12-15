"""Isolated replay of explicitly selected sensor message types, never actuator topics.
Must run in a dedicated local-only ROS domain with no hardware drivers."""
import argparse,os,subprocess
from pathlib import Path
from scripts.audit_rosbag import SENSOR_TYPES

def select_topics(types,topics):
    if not topics or len(set(topics))!=len(topics):raise ValueError('Specify unique sensor topics explicitly')
    for t in topics:
        if not t.startswith('/') or types.get(t) not in SENSOR_TYPES:raise ValueError(f'Unsupported sensor topic: {t}')
        if any(s in t.lower() for s in ('cmd_vel','command','control','actuator','estop','motor')):raise ValueError(f'Actuator/control topic prohibited: {t}')
    return topics

def main():
    import rosbag2_py
    p=argparse.ArgumentParser();p.add_argument('--bag',required=True);p.add_argument('--storage',choices=['sqlite3','mcap'],default='sqlite3')
    p.add_argument('--topic',action='append',required=True);p.add_argument('--isolated-research-only',action='store_true',required=True);a=p.parse_args()
    if os.environ.get('ROS_DOMAIN_ID')!='76' or os.environ.get('ROS_LOCALHOST_ONLY')!='1':raise RuntimeError('Require isolated ROS_DOMAIN_ID=76 and ROS_LOCALHOST_ONLY=1')
    reader=rosbag2_py.SequentialReader();reader.open(rosbag2_py.StorageOptions(uri=a.bag,storage_id=a.storage),rosbag2_py.ConverterOptions('cdr','cdr'))
    types={x.name:x.type for x in reader.get_all_topics_and_types()};topics=select_topics(types,a.topic);del reader
    subprocess.run(['ros2','bag','play',a.bag,'--storage',a.storage,'--topics',*topics,'--clock'],check=True)
if __name__=='__main__':main()
