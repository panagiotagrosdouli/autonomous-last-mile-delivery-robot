"""Generate a known static map from the axis-aligned urban SDF geometry (simulation only)."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET
import numpy as np
from PIL import Image

def main():
    p=argparse.ArgumentParser(); p.add_argument('--scene',choices=['urban.sdf','district.sdf'],default='urban.sdf'); p.add_argument('--out',required=True); p.add_argument('--resolution',type=float,default=.05); a=p.parse_args()
    res=a.resolution
    if not .01<=res<=.5: raise ValueError('Resolution outside supported range')
    world=ET.parse(Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot/worlds'/a.scene)
    origin=np.array([-15.,-10.]); w,h=np.ceil(np.array([30.,20.])/res).astype(int)
    # Map includes physical ground obstacles, not semantic rules. Outside sidewalk is unknown.
    grid=np.full((h,w),205,np.uint8)
    x=origin[0]+(np.arange(w)+.5)*res; y=origin[1]+(np.arange(h)+.5)*res
    xx,yy=np.meshgrid(x,y)
    grid[(abs(xx)<12.5)&(abs(yy-2)<1.5)]=254
    for model in world.findall('.//world/model'):
        if model.attrib['name'] in ('ground','sidewalk') or model.attrib['name'].startswith('stripe_'): continue
        pose=np.array(list(map(float,model.findtext('pose').split())))
        size=model.findtext('link/collision/geometry/box/size')
        if size is None: continue
        sx,sy,sz=map(float,size.split())
        if np.any(abs(pose[3:])>1e-8): raise ValueError('Rotated obstacle unsupported')
        grid[(abs(xx-pose[0])<=sx/2)&(abs(yy-pose[1])<=sy/2)]=0
    base=Path(a.out);base.parent.mkdir(parents=True,exist_ok=True)
    Image.fromarray(grid[::-1]).save(base.with_suffix('.pgm'))
    base.with_suffix('.yaml').write_text(f'image: {base.name}.pgm\nmode: trinary\nresolution: {res}\norigin: [-15.0, -10.0, 0.0]\nnegate: 0\noccupied_thresh: 0.65\nfree_thresh: 0.196\n')
if __name__=='__main__':main()
