"""Audit preregistered paired navigation trials; missing reports count as failures.
Only a pilot of static routes in one world. No collision count inferred from LiDAR."""
import argparse,json,math
from pathlib import Path

def summarize(plan, reports):
    expected={(x['case'],mode) for x in plan for mode in ('geometry','semantic')}
    by={}
    for r in reports:
        k=(r['case'],r['mode'])
        if k not in expected or k in by: raise ValueError('Unexpected/duplicate trial')
        by[k]=r
    out={}
    for mode in ('geometry','semantic'):
        rows=[]
        for x in plan:
            r=by.get((x['case'],mode))
            valid=bool(r and r.get('goal_xy')==x['goal_xy'] and r.get('initial_xy')==[0.,2.] and r.get('success') is True and r.get('action_status')=='4' and isinstance(r.get('distance_m'),(int,float)) and math.isfinite(r['distance_m']) and r['distance_m']>.2)
            rows.append({'case':x['case'],'success':valid,'missing':r is None,'collision_count':r.get('collision_count') if r else None})
        n=len(rows); k=sum(x['success'] for x in rows)
        observed=all(type(x['collision_count']) is int and x['collision_count']>=0 for x in rows)
        out[mode]={'trials':n,'successes':k,'success_rate':k/n,'missing':sum(x['missing'] for x in rows),'collision_count':sum(x['collision_count'] for x in rows) if observed else None,'rows':rows,
            'rate_target_pass':n>=100 and k/n>.95,'collision_target_pass':observed and sum(x['collision_count'] for x in rows)==0}
    return {'modes':out,'scope':'Static single-world paired route pilot; not independent multi-world safety evidence. No physical deployment.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--plan',required=True);p.add_argument('--reports',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    plan=json.loads(Path(a.plan).read_text()); reports=[]
    for f in Path(a.reports).rglob('navigation_trial.json'):
        r=json.loads(f.read_text())
        r['case']=f.parent.name.rsplit('-',1)[0]
        reports.append(r)
    result=summarize(plan,reports)
    Path(a.out).write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps(result,indent=2,allow_nan=False))
if __name__=='__main__':main()
