"""Download licensed research data locally, without redistributing images.
The single upstream split must not be presented as an independent route-split test."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image
from scripts.prepare_labels import convert

def main():
    p=argparse.ArgumentParser(); p.add_argument('--out',required=True)
    p.add_argument('--dataset',default='segments/sidewalk-semantic')
    p.add_argument('--revision',default='main'); p.add_argument('--limit',type=int,default=0)
    p.add_argument('--accept-noncommercial-license',action='store_true'); a=p.parse_args()
    if not a.accept_noncommercial_license: raise ValueError('Review CC BY-NC 4.0 dataset license and explicitly accept for research use.')
    from datasets import load_dataset
    mapping=json.loads((Path(__file__).resolve().parents[1]/'datasets/sidewalk_mapping.json').read_text())
    ds=load_dataset(a.dataset,split='train',revision=a.revision,streaming=True)
    root=Path(a.out)
    if root.exists() and any(root.iterdir()): raise ValueError('Use empty output')
    for s in ('images','masks'): (root/s).mkdir(parents=True,exist_ok=True)
    n=0
    for i,example in enumerate(ds):
        if a.limit and i>=a.limit: break
        rgb=example['pixel_values'].convert('RGB'); raw=np.asarray(example['label'])
        if raw.shape!=(rgb.height,rgb.width) or not np.isin(raw,list(map(int,mapping))).all(): raise ValueError('Unexpected label taxonomy')
        rgb.save(root/'images'/f'{i:06d}.png')
        Image.fromarray(convert(raw,mapping)).save(root/'masks'/f'{i:06d}.png'); n+=1
    if not n: raise ValueError('Empty dataset')
    (root/'source.json').write_text(json.dumps({'dataset':a.dataset,'revision':a.revision,'count':n,'license':'CC BY-NC 4.0','note':'single upstream split, no independent route grouping'},indent=2))
if __name__=='__main__':main()
