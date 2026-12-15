import argparse
from pathlib import Path
import numpy as np
from PIL import Image
import torch
from training.model import build
from training.labels import CLASSES

PALETTE=np.array([[128,64,128],[244,35,232],[220,20,60],[0,0,142],[250,170,30],[255,255,255],[161,98,7],[70,130,180],[100,100,100],[107,142,35],[70,70,70],[70,130,180],[22,22,22]],dtype=np.uint8)

def main():
    p=argparse.ArgumentParser(); p.add_argument('--checkpoint',required=True); p.add_argument('--image',required=True); p.add_argument('--out',default='results/overlay.png'); a=p.parse_args()
    ck=torch.load(a.checkpoint,map_location='cpu',weights_only=True)
    if tuple(ck['classes'])!=CLASSES: raise ValueError('Taxonomy mismatch')
    model=build(ck['model']); model.load_state_dict(ck['state_dict']); model.eval()
    im=Image.open(a.image).convert('RGB'); x=np.array(im.resize(tuple(reversed(ck.get('input_size',[512,1024])))),np.float32)/255
    x=(x-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
    with torch.inference_mode(): pred=model(torch.from_numpy(x.transpose(2,0,1)).unsqueeze(0)).argmax(1)[0].numpy()
    mask=Image.fromarray(PALETTE[pred]).resize(im.size,Image.Resampling.NEAREST)
    out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True); Image.blend(im,mask,.45).save(out)
if __name__=='__main__': main()
