"""Exploratory subset only, not a route-independent thesis split."""
import argparse,hashlib,random,shutil
from pathlib import Path
from PIL import Image
def digest(p):
    return hashlib.sha256(Image.open(p).convert('RGB').tobytes()).hexdigest()
def main():
    p=argparse.ArgumentParser()
    for n in ('source','holdout','out'): p.add_argument('--'+n,required=True)
    a=p.parse_args();src=Path(a.source);test=Path(a.holdout);out=Path(a.out)
    if out.exists() and any(out.iterdir()):raise ValueError('Output exists')
    seen={digest(x) for x in (test/'images').glob('*.png')}
    items=[]
    for x in sorted((src/'images').glob('*.png')):
        h=digest(x)
        if h not in seen: items.append(x);seen.add(h)
    random.Random(42).shuffle(items)
    if len(items)<40:raise ValueError('Insufficient unique images')
    for split,paths,root in [('train',items[:32],src),('val',items[32:40],src),('test',sorted((test/'images').glob('*.png')),test)]:
        for sub in ('images','masks'):(out/split/sub).mkdir(parents=True,exist_ok=True)
        for x in paths:
            shutil.copyfile(x,out/split/'images'/x.name)
            shutil.copyfile(root/'masks'/x.name,out/split/'masks'/x.name)
if __name__=='__main__':main()
