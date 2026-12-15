"""Select a recipe using validation reports only; never read test metrics."""
import argparse,json,math
from pathlib import Path

def select(reports):
    if len(reports)<2: raise ValueError('Need at least two candidates')
    first=reports[0][1]
    fields=('evaluation_content_sha256','input_size','images','gt_support_pixels','model','seed')
    for field in fields:
        if first.get(field) is None or any(r.get(field)!=first[field] for _,r in reports):
            raise ValueError(f'Incompatible {field}')
    results=[]
    for name,r in reports:
        if r.get('evaluation_split')!='val': raise ValueError('Validation only')
        if r.get('gt_support_pixels',{}).get('person',0)<=0: raise ValueError('Missing person support')
        for split in ('train','val'):
            if not first.get('training_provenance',{}).get(split) or r.get('training_provenance',{}).get(split)!=first['training_provenance'][split]:
                raise ValueError(f'Incompatible {split} identity')
        m=r['miou_gt_present']; p=r['per_class']['person']['iou']
        if not all(isinstance(v,(int,float)) and math.isfinite(v) and 0<=v<=1 for v in (m,p)):
            raise ValueError('Invalid validation metrics')
        results.append({'recipe':name,'supported_miou':m,'person_iou':p,'selection_score':.7*m+.3*p})
    if len({r['recipe'] for r in results})!=len(results): raise ValueError('Duplicate recipe')
    # Deterministic tie break favors the control, supplied first.
    winner=max(results,key=lambda r:r['selection_score'])
    return {'selected':winner['recipe'],'criterion':'0.7*validation_supported_mIoU + 0.3*validation_person_IoU','candidates':results,'validation_sha256':first['evaluation_content_sha256']}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--control',required=True);p.add_argument('--balanced',required=True);p.add_argument('--out',required=True)
    a=p.parse_args()
    result=select([(n,json.loads(Path(getattr(a,n)).read_text())) for n in ('control','balanced')])
    Path(a.out).write_text(json.dumps(result,indent=2,allow_nan=False))
    print(result['selected'])
if __name__=='__main__':main()
