"""Convert arbitrary indexed dataset masks using an explicit reviewed JSON mapping."""
import argparse,json,shutil
from pathlib import Path
import numpy as np
from PIL import Image
from training.labels import CLASSES,IGNORE

def convert(mask,mapping):
    if mask.ndim!=2: raise ValueError('Expected indexed mask, not RGB')
    out=np.full(mask.shape,IGNORE,np.uint8)
    for src,dst in mapping.items(): out[mask==int(src)]=CLASSES.index(dst) if dst!='ignore' else IGNORE
    return out

def main():
    p=argparse.ArgumentParser()
    for name in ('images','masks','mapping','out','split'): p.add_argument('--'+name,required=True)
    a=p.parse_args()
    if a.split not in ('train','val','test'): raise ValueError('Invalid split')
    mapping=json.loads(Path(a.mapping).read_text()); out=Path(a.out)/a.split
    for sub in ('images','masks'): (out/sub).mkdir(parents=True,exist_ok=True)
    files=[p for p in Path(a.images).iterdir() if p.suffix.lower() in ('.jpg','.jpeg','.png')]
    if not files: raise ValueError('No images')
    for image in sorted(files):
        target=out/'masks'/f'{image.stem}.png'
        if target.exists(): raise FileExistsError(target)
        mask=Image.open(Path(a.masks)/f'{image.stem}.png')
        if mask.size!=Image.open(image).size: raise ValueError(f'Image/mask size mismatch: {image}')
        Image.fromarray(convert(np.asarray(mask),mapping)).save(target)
        shutil.copyfile(image,out/'images'/image.name)
if __name__=='__main__': main()
