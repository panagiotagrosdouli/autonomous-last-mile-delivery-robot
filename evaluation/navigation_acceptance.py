"""Acceptance criteria for independent, predeclared simulation trials."""
import math

def wilson(successes,total,z=1.959963984540054):
    if type(successes) is not int or type(total) is not int or not 0<=successes<=total or total<1:raise ValueError('Invalid counts')
    p=successes/total;d=1+z*z/total
    c=(p+z*z/(2*total))/d;h=z*math.sqrt(p*(1-p)/total+z*z/(4*total*total))/d
    return max(0.,c-h),min(1.,c+h)

def assess(expected_ids,reports):
    ids=set(expected_ids)
    if not ids or len(ids)!=len(expected_ids):raise ValueError('Unique planned trial IDs required')
    seen={}
    for r in reports:
        i=r['trial_id']
        if i not in ids or i in seen:raise ValueError('Unexpected or duplicate trial')
        seen[i]=r
    n=len(ids);k=sum(r.get('success') is True for r in seen.values())
    observed=len(seen)==n and all(r.get('contact_monitor_complete') is True and type(r.get('collision_count')) is int and r['collision_count']>=0 for r in seen.values())
    collisions=sum(r['collision_count'] for r in seen.values()) if observed else None
    low,high=wilson(k,n)
    return {'planned':n,'observed':len(seen),'missing':n-len(seen),'successes':k,'success_rate':k/n,'wilson_95':[low,high],
        'rate_target_pass':n>=100 and k/n>.95,'confidence_target_pass':n>=100 and low>.95,
        'collisions':collisions,'collision_target_pass':observed and collisions==0,
        'note':'Wilson interval assumes independent trials. Contact monitor completeness must come from actual instrumentation; missing evidence is unknown.'}
