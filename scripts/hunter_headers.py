"""Offline header and payload audit for the checksum-pinned Málaga sequence."""
import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
import numpy as np
from training.provenance import sha256_file

SHA = '5bc05ce9bbc940d20be974962372dde272c988fd3b54b734aac186abc2c78de2'


def timing(stamps, reference):
    t = np.asarray(stamps, dtype=np.int64)
    ref = np.sort(np.asarray(reference, dtype=np.int64))
    if not len(t) or not len(ref):
        raise ValueError('Empty timestamp series')
    dt = np.diff(t)
    positive = dt[dt>0]
    idx = np.searchsorted(ref,t)
    gaps = np.minimum(abs(t-ref[np.maximum(idx-1,0)]), abs(t-ref[np.minimum(idx,len(ref)-1)]))
    return dict(count=len(t), regressions=int((dt<0).sum()), duplicates=int((dt==0).sum()),
                nonpositive=int((t<=0).sum()), span_s=float(t.max()-t.min())/1e9,
                median_hz=1e9/float(np.median(positive)) if len(positive) else None,
                gaps_over_2x_median=int((dt>2*np.median(positive)).sum()) if len(positive) else None,
                nearest_mti_p95_ms=float(np.percentile(gaps,95))/1e6)


def audit(archive):
    import sqlite3
    from contextlib import closing
    from rosbags.typesys import Stores, get_typestore
    from scripts.download_malaga_bag import extract_checked
    from tempfile import TemporaryDirectory
    if sha256_file(archive) != SHA:
        raise ValueError('Archive SHA-256 mismatch')
    times = defaultdict(list)
    flags = defaultdict(Counter)
    with TemporaryDirectory() as tmp:
        bag = extract_checked(archive,tmp)
        store = get_typestore(Stores.ROS2_JAZZY)
        db, = bag.glob('*.db3')
        with closing(sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)) as reader:
            reader.execute('PRAGMA trusted_schema = OFF')
            rows = reader.execute("""
                SELECT t.name, t.type, m.data FROM messages AS m
                JOIN topics AS t ON t.id=m.topic_id
                WHERE t.type IN ('sensor_msgs/msg/Image','sensor_msgs/msg/Imu','sensor_msgs/msg/NavSatFix')
                AND t.serialization_format='cdr' ORDER BY m.id""")
            for topic, typ, raw in rows:
                m = store.deserialize_cdr(raw,typ)
                t = m.header.stamp
                times[topic].append(t.sec*10**9+t.nanosec)
                counts = flags[topic]
                if typ.endswith('/Image'):
                    counts[m.encoding] += 1
                    counts['length_mismatch'] += int(len(m.data)!=m.height*m.step)
                elif typ.endswith('/Imu'):
                    v,a = m.angular_velocity,m.linear_acceleration
                    counts['invalid_vectors'] += int(not np.isfinite([v.x,v.y,v.z,a.x,a.y,a.z]).all())
                else:
                    counts['invalid_fixes'] += int(m.status.status<0 or not
                        (-90<=m.latitude<=90 and -180<=m.longitude<=180))
    if sum(map(len,times.values())) != 207345 or '/mti/imu' not in times:
        raise ValueError(f'Sensor count differs: {[(k,len(v)) for k,v in times.items()]}')
    return {'sha256':SHA,'source':'https://doi.org/10.5281/zenodo.15301791',
            'note':'Nearest header differences allow reuse. No physical clock calibration or position accuracy inferred.',
            'topics':{k:{**timing(v,times['/mti/imu']),**flags[k]} for k,v in times.items()}}


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('archive',type=Path)
    print(json.dumps(audit(parser.parse_args().archive),indent=2,allow_nan=False))
