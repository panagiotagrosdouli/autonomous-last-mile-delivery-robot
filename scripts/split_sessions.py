"""Split complete route/session groups from a CSV: image,mask,session."""
import argparse,csv,random,shutil
from pathlib import Path
from collections import defaultdict

def split(rows,seed):
    groups=defaultdict(list)
    for row in rows:
        if not row['session']: raise ValueError('Empty session')
        groups[row['session']].append(row)
    keys=sorted(groups); random.Random(seed).shuffle(keys)
    if len(keys)<3: raise ValueError('Need at least three independent sessions')
    n=len(keys); nv=max(1,round(n*.15)); nt=max(1,round(n*.15))
    return {s:[row for k in subset for row in groups[k]] for s,subset in
        [('train',keys[:n-nv-nt]),('val',keys[n-nv-nt:n-nt]),('test',keys[n-nt:])]}

def main():
    p=argparse.ArgumentParser(); p.add_argument('--manifest',required=True); p.add_argument('--out',required=True); p.add_argument('--seed',type=int,default=42); a=p.parse_args()
    with open(a.manifest,newline='') as fp: rows=list(csv.DictReader(fp))
    if len({str(Path(r['image']).resolve()) for r in rows})!=len(rows): raise ValueError('Duplicate images')
    out=Path(a.out)
    if out.exists() and any(out.iterdir()): raise ValueError('Use an empty output directory')
    for name,items in split(rows,a.seed).items():
        for sub in ('images','masks'): (out/name/sub).mkdir(parents=True,exist_ok=True)
        for i,row in enumerate(items):
            image=Path(row['image']); mask=Path(row['mask']); key=f'{i:06d}'
            if mask.suffix.lower()!='.png': raise ValueError('Masks must be PNG')
            shutil.copyfile(image,out/name/'images'/(key+image.suffix.lower()))
            shutil.copyfile(mask,out/name/'masks'/(key+'.png'))
        with (out/name/'manifest.csv').open('w',newline='') as fp:
            writer=csv.DictWriter(fp,fieldnames=['image','mask','session']); writer.writeheader(); writer.writerows(items)
if __name__=='__main__': main()
