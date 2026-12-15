"""Acquire the authors' public anonymized pedestrian dataset for noncommercial research.
Uses a pinned Git tree and author-defined splits, verifies each downloaded blob.
No raw data are published by this project."""
import argparse, concurrent.futures, hashlib, io, json, os, random, time
from urllib.error import HTTPError
from urllib.parse import urlparse
from pathlib import Path
from urllib.request import Request,urlopen
import numpy as np
from PIL import Image
from scripts.prepare_labels import convert

REPO='KNSyNAPS-org/walkscapes-dataset-data'
REV='938f6ab86028e51a66cc4196a432c055e1fb981c'
MAP={'0':'road','1':'sidewalk','2':'obstacle','3':'obstacle','4':'other','5':'sky','6':'person','7':'car','8':'vegetation','9':'other','10':'crosswalk','11':'obstacle','12':'car','13':'other','255':'ignore'}
def fetch(url):
    headers={'User-Agent':'Hermes-academic-research'}
    # Send the optional read-only Actions token ONLY to the API host, never raw image URLs.
    if urlparse(url).hostname=='api.github.com':
        token=os.environ.get('GITHUB_TOKEN')
        if token: headers['Authorization']='Bearer '+token
        headers['Accept']='application/vnd.github+json'
        headers['X-GitHub-Api-Version']='2022-11-28'
    for attempt in range(3):
        try:
            with urlopen(Request(url,headers=headers),timeout=90) as r: return r.read()
        except HTTPError as exc:
            if exc.code in (401,403,429):
                raise RuntimeError(f'GitHub access/rate limit ({exc.code}); use authorized read-only access or retry after the provider reset. No images were substituted.') from exc
            if exc.code<500 or attempt==2:raise
            time.sleep(2**attempt)
        except OSError:
            if attempt==2:raise
            time.sleep(2**attempt)
def blob(path,entries,rev):
    data=fetch(f'https://raw.githubusercontent.com/{REPO}/{rev}/{path}')
    actual=hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    if actual!=entries[path]['sha']:raise ValueError(f'Git blob mismatch: {path}')
    return data
def select_images(entries,split,formats='png'):
    suffixes=('.png',) if formats=='png' else ('.png','.jpg','.jpeg')
    imgs=sorted(x for x in entries if x.startswith(f'dataset/imgs/{split}/') and Path(x).suffix.lower() in suffixes)
    if len({Path(x).stem for x in imgs})!=len(imgs):raise ValueError(f'Duplicate image stems in {split}')
    for x in imgs:
        if f'dataset/masks/{split}/{Path(x).stem}_mask.png' not in entries:raise ValueError(f'Missing mask for {x}')
    random.Random(42).shuffle(imgs)
    return imgs

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--out',required=True);p.add_argument('--revision',default=REV)
    p.add_argument('--train',type=int,default=128);p.add_argument('--val',type=int,default=32);p.add_argument('--test',type=int,default=32)
    p.add_argument('--formats',choices=['png','all'],default='png',help='png reproduces the original pilot; all includes JPEG')
    p.add_argument('--max-side',type=int,default=640)
    p.add_argument('--accept-research-terms',action='store_true'); a=p.parse_args()
    if not a.accept_research_terms:raise ValueError('Review the upstream CC BY-NC 4.0 terms first')
    if a.max_side<64:raise ValueError('Invalid max-side')
    if min(a.train,a.val,a.test)<1:raise ValueError('Positive split sizes required')
    root=Path(a.out)
    if root.exists() and any(root.iterdir()):raise ValueError('Use empty output')
    tree=json.loads(fetch(f'https://api.github.com/repos/{REPO}/git/trees/{a.revision}?recursive=1'))
    if tree.get('truncated'):raise ValueError('Truncated source tree')
    entries={e['path']:e for e in tree['tree'] if e['type']=='blob'}
    manifest=[]
    for split,n in [('train',a.train),('val',a.val),('test',a.test)]:
        imgs=select_images(entries,split,a.formats)
        if len(imgs)<n:raise ValueError(f'Not enough images in {split}: {len(imgs)}')
        for d in ('images','masks'):(root/split/d).mkdir(parents=True,exist_ok=True)
        def pair(path):
            name=Path(path).stem; maskpath=f'dataset/masks/{split}/{name}_mask.png'
            if maskpath not in entries:raise FileNotFoundError(maskpath)
            rgb=Image.open(io.BytesIO(blob(path,entries,a.revision))).convert('RGB')
            label=Image.open(io.BytesIO(blob(maskpath,entries,a.revision)))
            raw=np.asarray(label)
            if raw.ndim==3 and raw.shape[2]>=3 and np.array_equal(raw[:,:,0],raw[:,:,1]) and np.array_equal(raw[:,:,0],raw[:,:,2]):raw=raw[:,:,0]
            if raw.shape!=(rgb.height,rgb.width) or not np.isin(raw,list(map(int,MAP))).all():raise ValueError(f'Unexpected mask format or class IDs: {maskpath}, {label.mode}, {raw.shape}')
            # Store a bounded-resolution local derivative; training resizes again to its configured shape.
            scale=min(1.,a.max_side/max(rgb.size));size=(max(1,round(rgb.width*scale)),max(1,round(rgb.height*scale)))
            rgb.resize(size,Image.Resampling.BILINEAR).save(root/split/'images'/f'{name}.png')
            Image.fromarray(convert(raw,MAP)).resize(size,Image.Resampling.NEAREST).save(root/split/'masks'/f'{name}.png')
            return {'split':split,'image':path,'mask':maskpath,'image_git_sha':entries[path]['sha'],'mask_git_sha':entries[maskpath]['sha']}
        with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
            for i,item in enumerate(pool.map(pair,imgs[:n]),1):
                manifest.append(item)
                if i%16==0:print(split,i,flush=True)
    (root/'source.json').write_text(json.dumps({'repo':REPO,'revision':a.revision,'license':'CC BY-NC 4.0','attribution':'WalkScapes Dataset, © 2026 Kacper Chabros et al.; DOI 10.3390/app16199781','modifications':'class aggregation, resolution reduction, deterministic subset of author splits','mapping':MAP,'formats':a.formats,'max_side':a.max_side,'pairs':manifest},indent=2))
if __name__=='__main__':main()
