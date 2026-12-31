"""Aggregate one frozen Gazebo campaign. Every planned trial is counted, failures included."""
import argparse,csv,json,math,statistics
from collections import defaultdict
from pathlib import Path
from scripts.ground_truth_trial import analyse
ROOT=Path(__file__).resolve().parents[1]
WORLD=ROOT/'ros2_ws/src/hermes_robot/worlds/urban.sdf'

def wilson(k,n,z=1.959964):
    p=k/n;d=1+z*z/n;c=(p+z*z/(2*n))/d;h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/d
    return [max(0.,c-h),min(1.,c+h)]

def read(folder):
    kind,cell,rep=folder.name.split('-',1)[0],folder.name.rsplit('-',1)[0].split('-',1)[1],folder.name.rsplit('-r',1)[1]
    row={'mode':kind,'cell':cell,'replicate':int(rep),'success':False,'outcome':'no report'}
    f=folder/('delivery_mission.json' if kind=='mission' else 'navigation_trial.json')
    if f.is_file():
        d=json.loads(f.read_text());row['success']=bool(d['success'])
        row['outcome']='ok' if row['success'] else str(d.get('error',d.get('action_status')))
        for k in('distance_m','duration_wall_s','min_lidar_range_m','outbound_distance_m','return_distance_m','return_error_from_start_m','reaction_wall_s','stopping_distance_m','drift_after_stop_m','start_attempts'):
            if k in d:row[k]=d[k]
    if (folder/'ground_truth.json').is_file():row.update(analyse(folder/'ground_truth.json',WORLD))
    if (folder/'grid_preflight.json').is_file():
        d=json.loads((folder/'grid_preflight.json').read_text());row['grid_age_p95_s']=d['age_p95_s'];row['grid_fresh_fraction']=d['fresh_fraction'];row['grid_rate_hz']=d['samples']/12
    # A fall or contact overrides the planner's own verdict.
    if row['success'] and (row.get('footprint_contact') or row.get('left_sidewalk')):row.update(success=False,outcome='unsafe: contact or fall')
    return row

def main():
    p=argparse.ArgumentParser();p.add_argument('--campaign',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    rows=[read(f) for f in sorted(Path(a.campaign).iterdir()) if (f/'exit.txt').is_file()]
    groups=defaultdict(list)
    for r in rows:groups[r['mode'],r['cell']].append(r)
    out=[]
    for (m,c),rs in sorted(groups.items()):
        k=sum(r['success'] for r in rs);g={'mode':m,'cell':c,'trials':len(rs),'successes':k,'success_wilson95':wilson(k,len(rs)),'contacts':sum(bool(r.get('footprint_contact')) for r in rs),'falls':sum(bool(r.get('left_sidewalk')) for r in rs)}
        for key in('duration_wall_s','path_length_m','min_footprint_clearance_m','est_ate_rmse_m','est_ate_max_m','est_yaw_rmse_deg','odom_ate_rmse_m','return_error_from_start_m','reaction_wall_s','stopping_distance_m','grid_age_p95_s','grid_rate_hz'):
            v=[r[key] for r in rs if r.get(key) is not None]
            if v:g[key]={'mean':statistics.mean(v),'sd':statistics.stdev(v) if len(v)>1 else None,'min':min(v),'max':max(v),'n':len(v)}
        out.append(g)
    dest=Path(a.out);dest.mkdir(parents=True,exist_ok=True)
    (dest/'campaign_summary.json').write_text(json.dumps({'trials':len(rows),'groups':out,'note':'One fixed simulated world without moving pedestrians; replicates repeat identical scenarios on one machine. Not evidence of physical safety.'},indent=2))
    keys=sorted({k for r in rows for k in r},key=lambda k:(k not in('mode','cell','replicate','success','outcome'),k))
    with (dest/'campaign_trials.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,keys);w.writeheader();w.writerows(rows)
    for g in out:print(g['mode'],g['cell'],f"{g['successes']}/{g['trials']}",'contacts',g['contacts'],'falls',g['falls'],{k:round(v['mean'],3) for k,v in g.items() if isinstance(v,dict)})
if __name__=='__main__':main()
