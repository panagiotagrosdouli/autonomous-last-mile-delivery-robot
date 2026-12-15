"""Tiny artificial RGB/mask pairs for pipeline smoke tests only, not research evidence."""
import argparse
from pathlib import Path
import numpy as np
from PIL import Image
def main():
    p=argparse.ArgumentParser(); p.add_argument('--out',required=True); a=p.parse_args()
    root=Path(a.out); rng=np.random.default_rng(42)
    for split,n in [('train',4),('val',2),('test',2)]:
        for sub in ('images','masks'): (root/split/sub).mkdir(parents=True,exist_ok=True)
        for i in range(n):
            mask=np.zeros((64,128),np.uint8); mask[:,32:]=1; mask[24:42,50+i:60+i]=2
            mask[45:50,70:90]=5; mask[:8,:]=255
            colors=np.array([[100,100,100],[180,160,130],[200,0,0],[0,0,0],[0,0,0],[255,255,255]],np.uint8)
            rgb=colors[np.where(mask==255,0,mask)].astype(int)
            rgb=np.clip(rgb+rng.integers(-10,11,rgb.shape),0,255).astype(np.uint8)
            Image.fromarray(rgb).save(root/split/'images'/f'{i}.png')
            Image.fromarray(mask).save(root/split/'masks'/f'{i}.png')
if __name__=='__main__':main()
