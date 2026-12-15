"""Convert officially acquired Mapillary Vistas v1.2 indexed semantic masks.
Use an explicitly reviewed mapping of the official config's label names.
No download or redistribution of restricted data."""
import argparse,json,hashlib
from pathlib import Path
import numpy as np
from PIL import Image
from training.labels import CLASSES,IGNORE
from training.provenance import sha256_file

def compile_mapping(config,mapping):
    labels=config['labels']
    names=[item['name'] for item in labels]
    if len(names)!=len(set(names)) or len(names)>255:raise ValueError('Unsupported taxonomy')
    if set(mapping)!=set(names):raise ValueError('Mapping must explicitly cover every official name')
    lut=np.full(256,IGNORE,np.uint8)
    for i,name in enumerate(names):
        dst=mapping[name]
        if dst!='ignore':lut[i]=CLASSES.index(dst)
    return lut

def convert_mask(mask,lut,n):
    if mask.ndim!=2 or mask.dtype.kind not in 'ui' or np.any((mask<0)|((mask>=n)&(mask!=255))):raise ValueError('Expected official indexed semantic label, not RGB/instance mask')
    return lut[mask]

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--root',required=True);p.add_argument('--config',required=True);p.add_argument('--mapping',required=True);p.add_argument('--out',required=True)
    p.add_argument('--accept-research-terms',action='store_true');p.add_argument('--max-side',type=int,default=1024)
    a=p.parse_args()
    if not a.accept_research_terms:raise ValueError('Read and accept official Mapillary dataset terms before conversion')
    if a.max_side<64:raise ValueError('Invalid max-side')
    config=json.loads(Path(a.config).read_text());mapping=json.loads(Path(a.mapping).read_text());lut=compile_mapping(config,mapping)
    root=Path(a.root);out=Path(a.out)
    if out.exists() and any(out.iterdir()):raise ValueError('Use empty output')
    pairs=[]
    for src,split in [('training','train'),('validation','val')]:
        files=sorted(p for p in (root/src/'images').iterdir() if p.suffix.lower() in ('.jpg','.jpeg','.png'))
        if not files:raise ValueError(f'No images in {src}')
        if len({p.stem for p in files})!=len(files):raise ValueError('Duplicate stems')
        for d in ('images','masks'):(out/split/d).mkdir(parents=True,exist_ok=True)
        for im in files:
            label=root/src/'labels'/f'{im.stem}.png'
            rgb=Image.open(im).convert('RGB');raw=np.asarray(Image.open(label))
            if raw.shape!=(rgb.height,rgb.width):raise ValueError(f'Mask dimensions differ: {label}')
            mask=convert_mask(raw,lut,len(config['labels']))
            scale=min(1.,a.max_side/max(rgb.size));size=tuple(max(1,round(v*scale)) for v in rgb.size)
            rgb.resize(size,Image.Resampling.BILINEAR).save(out/split/'images'/f'{im.stem}.png')
            Image.fromarray(mask).resize(size,Image.Resampling.NEAREST).save(out/split/'masks'/f'{im.stem}.png')
            pairs.append({'split':split,'image':str(im.relative_to(root)),'mask':str(label.relative_to(root)),'image_sha256':sha256_file(im),'mask_sha256':sha256_file(label)})
    (out/'source.json').write_text(json.dumps({'source':'Mapillary Vistas, officially acquired research edition','config_sha256':sha256_file(a.config),'mapping':mapping,'pairs':pairs,'note':'Official train/validation only. No official labeled test set. Do not select on validation and report as independent test.'},indent=2))
if __name__=='__main__':main()
