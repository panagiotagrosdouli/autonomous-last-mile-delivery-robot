import numpy as np
import pytest
from PIL import Image

def test_textured_world_keeps_collision_geometry():
    import xml.etree.ElementTree as ET
    W='ros2_ws/src/hermes_robot/worlds/'
    def solid(f):return {m.get('name'):(m.findtext('pose'),[ET.tostring(c) for c in m.iter('collision')]) for m in ET.parse(W+f).iter('model')}
    assert solid('urban.sdf')==solid('urban_textured.sdf')

def data(tmp_path,size):
    for d in('images','masks'):(tmp_path/'val'/d).mkdir(parents=True)
    im=np.zeros((size[1],size[0],3),np.uint8);im[:,:size[0]//2]=255;Image.fromarray(im).save(tmp_path/'val/images/a.png')
    Image.fromarray(np.ones((size[1],size[0]),np.uint8)).save(tmp_path/'val/masks/a.png')

@pytest.mark.parametrize('size',[(300,600),(600,300)])
def test_aspect_is_kept_and_padding_ignored(tmp_path,size):
    pytest.importorskip('torch')
    from training.data import SegDataset
    data(tmp_path,size);x,y=SegDataset(tmp_path,'val',(128,128),True)[0]
    assert x.shape==(3,128,128);assert (y==1).sum()==128*64 and (y==255).sum()==128*64

def test_scoring_undoes_padding(tmp_path):
    torch=pytest.importorskip('torch')
    from evaluation.native_scale import logits_at_label_size
    x=torch.zeros(1,1,128,128);x[...,32:96]=1
    assert torch.equal(logits_at_label_size(lambda v:v,x,(600,300),True),torch.ones(1,1,600,300))
