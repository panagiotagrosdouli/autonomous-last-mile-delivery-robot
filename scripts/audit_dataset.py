import argparse,json,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
from PIL import Image
from training.labels import CLASSES,IGNORE

def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); a=p.parse_args()
    hashes=defaultdict(set); report={}
    for split in ('train','val','test'):
        root=Path(a.data)/split; counts=np.zeros(len(CLASSES),np.int64); ignored=0
        files=[x for x in (root/'images').iterdir() if x.suffix.lower() in ('.jpg','.jpeg','.png')]
        if not files: raise ValueError(f'Empty {split}')
        if len({x.stem for x in files})!=len(files): raise ValueError('Duplicate image stems')
        for image in files:
            rgb=Image.open(image).convert('RGB'); m=np.asarray(Image.open(root/'masks'/f'{image.stem}.png'))
            if m.shape!=(rgb.height,rgb.width) or not np.isin(m,list(range(len(CLASSES)))+[IGNORE]).all(): raise ValueError(str(image))
            hashes[hashlib.sha256(rgb.tobytes()).hexdigest()].add(split)
            ignored+=int((m==IGNORE).sum()); counts+=np.bincount(m[m!=IGNORE],minlength=len(CLASSES))
        report[split]={'images':len(files),'ignored_pixels':ignored,'class_pixels':dict(zip(CLASSES,counts.tolist()))}
    if any(len(s)>1 for s in hashes.values()): raise ValueError('Identical image found across splits')
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
