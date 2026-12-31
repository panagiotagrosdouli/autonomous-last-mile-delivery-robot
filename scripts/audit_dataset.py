import argparse,json,hashlib
from pathlib import Path
from collections import defaultdict
import numpy as np
from training.labels import CLASSES,IGNORE
from training.pair_validation import image_mask_pairs,read_aligned_pair

def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); a=p.parse_args()
    hashes=defaultdict(set); report={}
    for split in ('train','val','test'):
        root=Path(a.data)/split; counts=np.zeros(len(CLASSES),np.int64); ignored=0
        pairs=image_mask_pairs(root)
        for image,mask in pairs:
            rgb,indexed=read_aligned_pair(image,mask); m=np.asarray(indexed)
            hashes[hashlib.sha256(rgb.tobytes()).hexdigest()].add(split)
            ignored+=int((m==IGNORE).sum()); counts+=np.bincount(m[m!=IGNORE],minlength=len(CLASSES))
        report[split]={'images':len(pairs),'ignored_pixels':ignored,'class_pixels':dict(zip(CLASSES,counts.tolist()))}
    if any(len(s)>1 for s in hashes.values()): raise ValueError('Identical image found across splits')
    print(json.dumps(report,indent=2))
if __name__=='__main__': main()
