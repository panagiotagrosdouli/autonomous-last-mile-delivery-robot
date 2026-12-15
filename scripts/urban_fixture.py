"""Generate an optional isolated scene without changing the reference map."""
import argparse
import random
from pathlib import Path
import xml.etree.ElementTree as ET

BASE = Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot/worlds/urban.sdf'


def build(seed=42, density=3, light=.9):
    if not 0 <= density <= 6 or not .1 <= light <= 1:
        raise ValueError('Unsupported obstacle density or illumination')
    rng = random.Random(seed)
    tree = ET.parse(BASE)
    world = tree.find('world')
    world.find('light/diffuse').text = f'{light} {light} {light} 1'

    def box(name, pose, size, color, solid=True):
        obj = ET.SubElement(world,'model',name=name)
        ET.SubElement(obj,'static').text = 'true'
        ET.SubElement(obj,'pose').text = ' '.join(map(str,pose))+' 0 0 0'
        body = ET.SubElement(obj,'link',name='body')
        for tag in (['collision','visual'] if solid else ['visual']):
            part = ET.SubElement(body,tag,name=tag)
            geom = ET.SubElement(ET.SubElement(part,'geometry'),'box')
            ET.SubElement(geom,'size').text = ' '.join(map(str,size))
        mat = ET.SubElement(part,'material')
        for tag in ['ambient','diffuse']:
            ET.SubElement(mat,tag).text = color+' 1'

    for i,x in enumerate([-10,-5,0,5,10]):
        box(f'building_{i}',(x,-7,3),(4.7,3,6),'.55 .48 .41')
    for i,x in enumerate([-8,-2,4]):
        box(f'parked_{i}',(x,-1.2,.65),(3.8,1.6,1.3),'.16 .24 .45')
    box('curb_west',(-2.75,.43,.06),(19.5,.14,.12),'.78 .78 .75')
    box('curb_east',(10.75,.43,.06),(3.5,.14,.12),'.78 .78 .75')
    box('signal_post',(9.25,.78,1.17),(.12,.12,2.1),'.17 .17 .17')
    box('red_signal',(9.25,.78,2.35),(.24,.24,.26),'1 .02 .01')
    for i, x in enumerate(rng.sample([-10,-8,-6,6,10,12], density)):
        box(f'parcel_{i}',(x,rng.choice([.95,3]),.42),(.5,.5,.6),'.62 .42 .21')
    for name,x,col in [('base',0,'.1 .48 .9'),('delivery',2,'.1 .75 .4')]:
        box(name,(x,2,.122),(.55,.55,.003),col,False)
    return tree


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--seed',type=int,default=42)
    p.add_argument('--density',type=int,default=3)
    p.add_argument('--light',type=float,default=.9)
    p.add_argument('--out',type=Path,required=True)
    a = p.parse_args()
    with a.out.open('xb') as f:
        build(a.seed,a.density,a.light).write(f,encoding='utf-8',xml_declaration=True)
