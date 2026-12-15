"""Rank preregistered recipes by worst critical validation metric; never use test results."""
import argparse,json,math
from pathlib import Path
from training.labels import CLASSES
from evaluation.metrics import scores
import numpy as np

def measure(r):
    if r.get('evaluation_split')!='val':raise ValueError('Validation only')
    if not r.get('evaluation_content_sha256') or not r.get('checkpoint_sha256'):raise ValueError('Missing provenance')
    cm=np.asarray(r['confusion'])
    if cm.shape!=(len(CLASSES),len(CLASSES)) or not np.isfinite(cm).all() or (cm<0).any() or not np.equal(cm,np.floor(cm)).all():raise ValueError('Invalid confusion matrix')
    support=cm.sum(1)
    if dict(zip(CLASSES,support.tolist()))!=r['gt_support_pixels']:raise ValueError('Support mismatch')
    s=scores(cm)
    if any(support[CLASSES.index(c)]<=0 for c in ('person','sidewalk','crosswalk')):raise ValueError('Missing required validation class')
    m={'supported_miou':float(np.mean(s['iou'][support>0]))}
    for c in ('person','sidewalk','crosswalk'):
        m[c+'_iou']=float(s['iou'][CLASSES.index(c)])
    i=CLASSES.index('person')
    m.update(person_precision=float(s['precision'][i]),person_recall=float(s['recall'][i]))
    return {k:v if math.isfinite(v) else 0. for k,v in m.items()}

def select(reports):
    if not reports:raise ValueError('No validation candidates')
    first=reports[0][1]
    result=[]
    for name,r in reports:
        for field in ('evaluation_content_sha256','images','input_size','gt_support_pixels','seed'):
            if first.get(field) is None or r.get(field)!=first[field]:raise ValueError(f'Mismatched {field}')
        for field in ('train','val'):
            if not first.get('training_provenance',{}).get(field) or r.get('training_provenance',{}).get(field)!=first['training_provenance'][field]:raise ValueError('Mismatched dataset identity')
        m=measure(r)
        result.append({'recipe':name,'model':r['model'],'metrics':m,'worst_metric':min(m.values())})
    if len(set(x['recipe'] for x in result))!=len(result):raise ValueError('Duplicate recipe')
    best=max(result,key=lambda x:(x['worst_metric'],x['metrics']['supported_miou']))
    return {'selected':best['recipe'],'all_metrics_above_95':best['worst_metric']>.95,'candidates':result,'selection':'maximum worst critical validation metric; tie break supported mIoU'}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('reports',nargs='+');p.add_argument('--out',required=True)
    a=p.parse_args()
    res=select([(Path(x).stem,json.loads(Path(x).read_text())) for x in a.reports])
    Path(a.out).write_text(json.dumps(res,indent=2,allow_nan=False))
    print(json.dumps(res,indent=2,allow_nan=False))
if __name__=='__main__':main()
