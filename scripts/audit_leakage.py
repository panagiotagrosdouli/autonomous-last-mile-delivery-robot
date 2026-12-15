"""Exact cross-split image leakage and candidate near duplicates (64-bit dHash)."""
import argparse,hashlib,json
from pathlib import Path
from itertools import combinations
import numpy as np
from PIL import Image

def fingerprints(path):
    with Image.open(path) as raw:
        im=raw.convert('RGB')
        exact=hashlib.sha256(f'{im.width}x{im.height}:'.encode()+im.tobytes()).hexdigest()
        small=np.asarray(im.convert('L').resize((9,8),Image.Resampling.LANCZOS))
    bits=(small[:,1:]>small[:,:-1]).ravel()
    dhash=int.from_bytes(np.packbits(bits).tobytes(),'big')
    return exact,dhash

def audit(root,splits=('train','val','test'),distance=4,example_limit=30):
    if not 0<=distance<=64 or example_limit<0:raise ValueError('Invalid audit options')
    records={}
    for split in splits:
        paths=sorted(p for p in (Path(root)/split/'images').iterdir() if p.suffix.lower() in ('.png','.jpg','.jpeg'))
        if not paths:raise ValueError(f'Empty {split}')
        records[split]=[(p.name,*fingerprints(p)) for p in paths]
    exact=near=0;examples=[]
    for a,b in combinations(splits,2):
        for na,ha,da in records[a]:
            for nb,hb,db in records[b]:
                d=(da^db).bit_count()
                if ha==hb:kind='exact';exact+=1
                elif d<=distance:kind='near_candidate';near+=1
                else:continue
                if len(examples)<example_limit:examples.append({'split_a':a,'image_a':na,'split_b':b,'image_b':nb,'kind':kind,'hamming_distance':d})
    return {'split_sizes':{k:len(v) for k,v in records.items()},'exact_pairs':exact,'near_candidate_pairs':near,'examples':examples,'distance':distance,
        'note':'Near duplicates require human review; dHash can give false positives/negatives. Exact pixel duplicates across splits are forbidden.'}

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--training-only',action='store_true');p.add_argument('--out',required=True);a=p.parse_args()
    res=audit(a.data,('train','val') if a.training_only else ('train','val','test'))
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(res,indent=2));print(json.dumps(res,indent=2))
    if res['exact_pairs']:raise SystemExit(1)
if __name__=='__main__':main()
