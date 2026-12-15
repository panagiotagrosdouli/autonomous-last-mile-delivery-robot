"""Read real ROS 2 bag metadata and sensor timing without publishing anything."""
import argparse,json,math
from pathlib import Path
from collections import defaultdict

SENSOR_TYPES={'sensor_msgs/msg/Image','sensor_msgs/msg/CompressedImage','sensor_msgs/msg/CameraInfo','sensor_msgs/msg/LaserScan','sensor_msgs/msg/PointCloud2','sensor_msgs/msg/Imu','sensor_msgs/msg/NavSatFix','nav_msgs/msg/Odometry'}
def timing(count,first,last,regressions):
    if count<=0 or last<first:raise ValueError('Invalid time span')
    span=(last-first)/1e9
    return {'messages':count,'duration_s':span,'mean_recorded_hz':(count-1)/span if span>0 else None,'timestamp_regressions':regressions}

def main():
    import rosbag2_py
    p=argparse.ArgumentParser();p.add_argument('--bag',required=True);p.add_argument('--storage',choices=['sqlite3','mcap'],default='sqlite3');p.add_argument('--out',required=True)
    a=p.parse_args()
    reader=rosbag2_py.SequentialReader()
    reader.open(rosbag2_py.StorageOptions(uri=a.bag,storage_id=a.storage),rosbag2_py.ConverterOptions('cdr','cdr'))
    types={x.name:x.type for x in reader.get_all_topics_and_types()}
    selected={k:v for k,v in types.items() if v in SENSOR_TYPES}
    if not selected:raise ValueError('No supported sensor topics')
    reader.set_filter(rosbag2_py.StorageFilter(topics=list(selected)))
    stats={}
    while reader.has_next():
        topic,_,stamp=reader.read_next()
        if topic not in selected:continue
        row=stats.setdefault(topic,{'count':0,'first':stamp,'last':stamp,'prev':stamp,'regressions':0})
        if stamp<row['prev']:row['regressions']+=1
        row['count']+=1;row['first']=min(row['first'],stamp);row['last']=max(row['last'],stamp);row['prev']=stamp
    if not stats:raise ValueError('No sensor messages read')
    report={'source':'recorded bag; provenance must be verified by operator','storage':a.storage,'all_topics':types,'sensors':{k:{'type':selected[k],**timing(v['count'],v['first'],v['last'],v['regressions'])} for k,v in stats.items()},'note':'Record timestamps and average rates only; not clock synchronization accuracy, sensor calibration or localization accuracy.'}
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2,allow_nan=False))
if __name__=='__main__':main()
