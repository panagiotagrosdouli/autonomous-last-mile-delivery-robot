"""Content-level dataset identity and runtime provenance, without disclosing raw data."""
import hashlib,json,platform,sys
from pathlib import Path

def sha256_file(path):
    digest=hashlib.sha256()
    with Path(path).open('rb') as fp:
        for chunk in iter(lambda:fp.read(1024*1024),b''):digest.update(chunk)
    return digest.hexdigest()

def split_identity(root,split):
    root=Path(root)/split
    images=sorted(p for p in (root/'images').iterdir() if p.suffix.lower() in ('.png','.jpg','.jpeg'))
    if not images:raise ValueError(f'Empty split: {split}')
    if len({p.stem for p in images})!=len(images):raise ValueError('Duplicate stems')
    rows=[]
    for im in images:
        mask=root/'masks'/f'{im.stem}.png'
        if not mask.is_file():raise FileNotFoundError(mask)
        rows.append({'image':im.name,'image_sha256':sha256_file(im),'mask_sha256':sha256_file(mask)})
    payload=json.dumps(rows,sort_keys=True,separators=(',',':')).encode()
    return {'images':len(rows),'sha256':hashlib.sha256(payload).hexdigest()}

def runtime():
    import torch
    return {'python':sys.version.split()[0],'platform':platform.platform(),'torch':str(torch.__version__),
        'cuda':torch.version.cuda,'device_name':torch.cuda.get_device_name(0) if torch.cuda.is_available() else platform.processor() or platform.machine(),
        'torch_threads':torch.get_num_threads()}
