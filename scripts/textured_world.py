"""Write urban_textured.sdf: the same collision geometry as urban.sdf with procedural textures and a sky.

All textures are generated here from a fixed seed, so no third-party images are needed.
Only <visual> materials change; maps, trials and ground-truth scoring stay valid."""
import xml.etree.ElementTree as ET
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
ROOT=Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot/worlds'
R=np.random.default_rng(7)

def noise(h,w,amp,blur=0):
    n=Image.fromarray(np.uint8(np.clip(R.normal(128,45,(h,w)),0,255)))
    if blur:n=n.filter(ImageFilter.GaussianBlur(blur))
    a=np.asarray(n,float);return ((a-a.mean())/(a.std()+1e-6)*amp)[...,None]
def finish(a):return Image.fromarray(np.uint8(np.clip(a,0,255)))
def tiles(size,ppm,tw,th,base,joint,var,gap=.012,stagger=True):
    """size in metres (width, height); tw, th tile size in metres."""
    w,h=int(size[0]*ppm),int(size[1]*ppm);a=np.empty((h,w,3),float);a[:]=joint;g=max(1,int(gap*ppm))
    for r,y in enumerate(np.arange(0,size[1],th)):
        for x in np.arange(-tw/2 if stagger and r%2 else 0,size[0],tw):
            y0,y1,x0,x1=int(y*ppm)+g,int((y+th)*ppm)-g,max(0,int(x*ppm)+g),int((x+tw)*ppm)-g
            if x1>x0 and y1>y0:a[y0:y1,x0:x1]=np.array(base)+R.normal(0,var)+R.normal(0,var/4,3)
    return a+noise(h,w,5)+noise(h,w,5,12)
def paving():
    # Gazebo maps the image's height to world x on a box's top face, hence the rotation.
    return finish(tiles((25,3),160,.5,.5,(168,165,158),(112,109,103),7)).transpose(Image.Transpose.ROTATE_90)
def asphalt():
    h,w=2000,3000;return finish(np.array((92,93,96.))+noise(h,w,9)+noise(h,w,5,25))
def facade():
    a=tiles((25,2),160,.25,.075,(150,92,72),(176,168,156),9,gap=.006);im=finish(a);d=ImageDraw.Draw(im);p=160
    for x in np.arange(1.2,24,2.6):  # ground-floor windows and doors
        door=int(x*10)%3==0;y0,y1=(.25,2.0) if door else (.45,1.35);b=[x*p,y0*p,(x+1.1)*p,y1*p]
        d.rectangle([b[0]-10,b[1]-10,b[2]+10,b[3]+10],fill=(222,218,208));d.rectangle(b,fill=(84,58,40) if door else (58,72,86))
        if not door:
            d.polygon([(b[0]+20,b[3]),(b[0]+80,b[3]),(b[0]+130,b[1]),(b[0]+70,b[1])],fill=(104,122,138));d.line([(b[0]+b[2])/2,b[1],(b[0]+b[2])/2,b[3]],fill=(222,218,208),width=8)
    d.rectangle([0,int(1.86*p),im.width,im.height],fill=(118,114,108));return im
def planks(w,h,base):
    a=np.empty((h,w,3),float)
    for i in range(6):a[i*h//6:(i+1)*h//6]=np.array(base)+R.normal(0,10)
    for i in range(1,6):a[i*h//6-3:i*h//6+3]=np.array(base)*.45
    return finish(a+noise(h,w,7,2))
def striped():
    im=Image.new('RGB',(400,720),(236,236,232));d=ImageDraw.Draw(im)
    for y in range(-400,1200,240):d.polygon([(0,y),(400,y-240),(400,y-120),(0,y+120)],fill=(196,38,32))
    d.rectangle([0,0,399,719],outline=(70,70,70),width=10);return finish(np.asarray(im,float)+noise(720,400,4)+noise(720,400,4,15))

def main():
    out=ROOT/'textures';out.mkdir(exist_ok=True);T={'ground':asphalt(),'sidewalk':paving(),'wall':facade(),'barrier':striped(),'bench':planks(900,360,(128,82,48))}
    for k,v in T.items():v.save(out/f'{k}.jpg',quality=88)
    tree=ET.parse(ROOT/'urban.sdf');world=tree.find('world')
    scene=ET.fromstring('<scene><ambient>.55 .57 .6 1</ambient><background>.62 .76 .92 1</background><shadows>true</shadows><sky/></scene>');world.insert(0,scene)
    for m in world.findall('model'):
        k=m.get('name')
        if k in T:
            mat=m.find('.//visual/material');mat.clear()
            for t in('ambient','diffuse'):ET.SubElement(mat,t).text='1 1 1 1'
            ET.SubElement(mat,'specular').text='.05 .05 .05 1';me=ET.SubElement(ET.SubElement(mat,'pbr'),'metal');ET.SubElement(me,'albedo_map').text=f'textures/{k}.jpg';ET.SubElement(me,'roughness').text='.95';ET.SubElement(me,'metalness').text='0'
    tree.write(ROOT/'urban_textured.sdf');print('written')
if __name__=='__main__':main()
