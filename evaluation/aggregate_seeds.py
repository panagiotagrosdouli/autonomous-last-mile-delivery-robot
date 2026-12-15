"""Summarize repeated runs; SD describes seed variability, not a population confidence interval."""
import argparse,json,math,statistics
from pathlib import Path
from collections import defaultdict

def aggregate(reports):
    if not reports:raise ValueError('No reports')
    first=reports[0]
    for field in ('test_content_sha256','input_size','images','gt_support_pixels'):
        if not first.get(field) or any(r.get(field)!=first[field] for r in reports):raise ValueError(f'Incompatible {field}')
    groups=defaultdict(list)
    for r in reports:
        if not isinstance(r.get('seed'),int):raise ValueError('Missing seed')
        groups[r['model']].append(r)
    result={}
    for model,rs in groups.items():
        seeds=sorted(r['seed'] for r in rs)
        if len(set(seeds))!=len(seeds) or len(seeds)<2:raise ValueError('Need distinct repeated seeds per model')
        def stat(v):
            if any(not isinstance(x,(int,float)) or not math.isfinite(x) for x in v):raise ValueError('Nonfinite metric')
            return {'mean':statistics.mean(v),'sample_sd':statistics.stdev(v),'values':v}
        rs=sorted(rs,key=lambda r:r['seed'])
        config_keys=('train','val')
        for k in config_keys:
            if not rs[0].get('training_provenance',{}).get(k) or any(r.get('training_provenance',{}).get(k)!=rs[0]['training_provenance'][k] for r in rs):raise ValueError(f'Inconsistent {k} split')
        cfg=lambda r:{k:v for k,v in r['training_provenance']['config'].items() if k!='seed'}
        if any(cfg(r)!=cfg(rs[0]) for r in rs):raise ValueError('Different hyperparameters across seeds')
        result[model]={'seeds':seeds,'supported_miou':stat([r['miou_gt_present'] for r in rs]),
            'per_class_iou':{c:stat([r['per_class'][c]['iou'] for r in rs]) for c,n in first['gt_support_pixels'].items() if n>0}}
    return {'test_content_sha256':first['test_content_sha256'],'images':first['images'],'input_size':first['input_size'],'models':result,'note':'Sample standard deviation across seeds, not confidence interval across independent scenes. Runtime metrics omitted because devices may differ.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('reports',nargs='+');p.add_argument('--out',required=True);a=p.parse_args()
    result=aggregate([json.loads(Path(x).read_text()) for x in a.reports])
    dest=Path(a.out);dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps(result,indent=2,allow_nan=False))
if __name__=='__main__':main()
