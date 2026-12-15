"""Aggregate real recorded trial CSVs; no synthetic results presented as measurements."""
import argparse,csv,json,statistics,math
from collections import defaultdict

def summarize(rows):
    groups=defaultdict(list)
    for r in rows: groups[r['mode']].append(r)
    result={}
    for mode,items in groups.items():
        def nums(k):
            values=[float(r[k]) for r in items]
            if any(not math.isfinite(x) or x<0 for x in values): raise ValueError(k)
            return values
        success=nums('success')
        if any(x not in (0,1) for x in success): raise ValueError('success must be binary')
        result[mode]={'trials':len(items),'success_rate':statistics.mean(success),'collisions':sum(nums('collisions')),
            'interventions':sum(nums('interventions')),'mean_distance_m':statistics.mean(nums('distance_m')),
            'mean_duration_s':statistics.mean(nums('duration_s')),'minimum_clearance_m':min(nums('min_clearance_m'))}
    return result

def main():
    p=argparse.ArgumentParser();p.add_argument('csv');a=p.parse_args()
    with open(a.csv,newline='') as fp: rows=list(csv.DictReader(fp))
    if not rows: raise ValueError('No real trials supplied')
    print(json.dumps(summarize(rows),indent=2))
if __name__=='__main__':main()
