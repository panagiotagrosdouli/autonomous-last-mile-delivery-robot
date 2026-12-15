"""Paired image-level comparison; input reports must have identical ordered images."""
import argparse,json
from pathlib import Path
from evaluation.scene_statistics import bootstrap

def main():
    p=argparse.ArgumentParser();p.add_argument('first');p.add_argument('second');p.add_argument('--out',required=True);p.add_argument('--repetitions',type=int,default=2000);a=p.parse_args()
    x,y=[json.loads(Path(v).read_text()) for v in (a.first,a.second)]
    for key in ('classes','split','split_identity','input_size','image_order'):
        if x[key]!=y[key]:raise ValueError('Incompatible paired reports: '+key)
    if len(x['image_order'])!=len(x['matrices']) or len(y['image_order'])!=len(y['matrices']):raise ValueError('Image/matrix count mismatch')
    report={'first':x['model'],'second':y['model'],'split':x['split'],'split_identity':x['split_identity'],'first_checkpoint_sha256':x['checkpoint_sha256'],'second_checkpoint_sha256':y['checkpoint_sha256'],**bootstrap(x['matrices'],y['matrices'],repetitions=a.repetitions)}
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2,allow_nan=False))
if __name__=='__main__':main()
