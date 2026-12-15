"""Strict research target check, recomputing metrics from observed confusion matrices."""
import argparse,json,math
from pathlib import Path
import numpy as np
from training.labels import CLASSES
from evaluation.metrics import scores
from evaluation.aggregate_seeds import aggregate

def check(reports):
    if len(reports)!=3 or {r.get('seed') for r in reports}!={42,43,44}:
        raise ValueError('Require exactly seeds 42, 43, 44')
    if len({r.get('model') for r in reports})!=1: raise ValueError('One locked model')
    aggregate(reports)  # checks matched test, training splits and hyperparameters
    outcomes=[]
    for r in reports:
        if r.get('evaluation_split')!='test' or r.get('images')!=222:
            raise ValueError('Full 222-image WalkScapes test split required')
        if not r.get('checkpoint_sha256'): raise ValueError('Missing checkpoint identity')
        cm=np.asarray(r['confusion'])
        if cm.shape!=(len(CLASSES),len(CLASSES)) or not np.isfinite(cm).all() or (cm<0).any() or not np.equal(cm,np.floor(cm)).all():
            raise ValueError('Invalid confusion matrix')
        support=cm.sum(1)
        if dict(zip(CLASSES,support.tolist()))!=r['gt_support_pixels']:
            raise ValueError('Ground truth support mismatch')
        s=scores(cm)
        idx={c:CLASSES.index(c) for c in ('sidewalk','person','crosswalk')}
        metrics={'supported_miou':float(np.mean(s['iou'][support>0])),
                 **{c+'_iou':float(s['iou'][i]) if support[i]>0 else None for c,i in idx.items()},
                 'person_recall':float(s['recall'][idx['person']]) if support[idx['person']]>0 else None,
                 'person_precision':float(s['precision'][idx['person']]) if support[idx['person']]>0 and math.isfinite(s['precision'][idx['person']]) else None}
        passed={k:v is not None and math.isfinite(v) and v>.95 for k,v in metrics.items()}
        outcomes.append({'seed':r['seed'],'metrics':{k:v if v is not None and math.isfinite(v) else None for k,v in metrics.items()},'passed':passed})
    return {'accuracy_target_strictly_greater_than':.95,'all_seeds_pass':all(all(r['passed'].values()) for r in outcomes),
            'outcomes':outcomes,'scope':'Offline supported classes only; not robot-domain accuracy, navigation or safety. FPS requires separate target-device measurement.'}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('reports',nargs=3);p.add_argument('--out',required=True)
    a=p.parse_args()
    result=check([json.loads(Path(x).read_text()) for x in a.reports])
    dest=Path(a.out);dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(result,indent=2,allow_nan=False))
    print(json.dumps(result,indent=2,allow_nan=False))
    if not result['all_seeds_pass']: raise SystemExit(1)
if __name__=='__main__':main()
