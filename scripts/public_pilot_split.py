"""Tiny public 10-image sample: 6 train, 2 validation, 2 evaluation, no route metadata."""
import argparse,random,shutil,hashlib
from pathlib import Path
from PIL import Image
def main():
    p=argparse.ArgumentParser();p.add_argument('--source',required=True);p.add_argument('--out',required=True);a=p.parse_args()
    src=Path(a.source);out=Path(a.out); files=sorted((src/'images').glob('*.png'))
    if len(files)!=10:raise ValueError('Expected exactly ten images')
    if len({hashlib.sha256(Image.open(x).convert('RGB').tobytes()).hexdigest() for x in files})!=10:raise ValueError('Duplicate images')
    random.Random(42).shuffle(files)
    for split,paths in [('train',files[:6]),('val',files[6:8]),('test',files[8:])]:
        for d in ('images','masks'):(out/split/d).mkdir(parents=True,exist_ok=True)
        for x in paths:
            shutil.copyfile(x,out/split/'images'/x.name);shutil.copyfile(src/'masks'/x.name,out/split/'masks'/x.name)
if __name__=='__main__':main()
