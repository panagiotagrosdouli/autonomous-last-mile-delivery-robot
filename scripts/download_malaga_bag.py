"""Fetch the official CC BY 4.0 Málaga Hunter UGV ROS 2 recording.
No source data or sensor images are uploaded by this script."""
import argparse,hashlib,json,shutil,stat,zipfile
from pathlib import Path
from urllib.request import urlopen,Request

URL='https://zenodo.org/records/15301791/files/etsii_rosbag.zip?download=1'
MD5='1146236382cc736cfc8f66ef8bec3c91'
MAX_ARCHIVE=2_000_000_000
MAX_EXTRACTED=6_000_000_000

def extract_checked(archive,out):
    out=Path(out).resolve()
    with zipfile.ZipFile(archive) as z:
        infos=z.infolist()
        if sum(i.file_size for i in infos)>MAX_EXTRACTED:raise ValueError('Extracted size exceeds limit')
        for i in infos:
            dest=(out/i.filename).resolve()
            if not dest.is_relative_to(out) or stat.S_ISLNK(i.external_attr>>16):
                raise ValueError('Unsafe archive entry')
        z.extractall(out)
    bags=sorted(p.parent for p in out.rglob('metadata.yaml') if any(p.parent.glob('*.db3')) or any(p.parent.glob('*.mcap')))
    if len(bags)!=1:raise ValueError(f'Expected a single ROS 2 bag, found {len(bags)}')
    return bags[0]

def main():
    p=argparse.ArgumentParser();p.add_argument('--out',required=True);p.add_argument('--accept-license',action='store_true');a=p.parse_args()
    if not a.accept_license:raise ValueError('Review the source CC BY 4.0 license first')
    root=Path(a.out).resolve();root.mkdir(parents=True,exist_ok=False)
    archive=root/'etsii_rosbag.zip';md5=hashlib.md5(usedforsecurity=False);sha=hashlib.sha256();size=0
    with urlopen(Request(URL,headers={'User-Agent':'Hermes-academic-research'}),timeout=120) as r, archive.open('wb') as fp:
        while chunk:=r.read(1024*1024):
            size+=len(chunk)
            if size>MAX_ARCHIVE:raise ValueError('Download exceeds configured archive limit')
            md5.update(chunk);sha.update(chunk);fp.write(chunk)
    if md5.hexdigest()!=MD5:raise ValueError('Archive differs from published Zenodo MD5')
    bag=extract_checked(archive,root/'extracted')
    storage='sqlite3' if any(bag.glob('*.db3')) else 'mcap'
    report={'source':'https://doi.org/10.5281/zenodo.15301791','authors':'Francisco Anaya Palacios, Cipriano Galindo, Javier González-Jiménez','license':'CC BY 4.0','archive_md5':md5.hexdigest(),'archive_sha256':sha.hexdigest(),'download_bytes':size,'bag':str(bag),'storage':storage,'note':'Real recorded robot; not Hermes. Raw decoded 3D clouds not supplied in original main bag.'}
    (root/'source.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
if __name__=='__main__':main()
