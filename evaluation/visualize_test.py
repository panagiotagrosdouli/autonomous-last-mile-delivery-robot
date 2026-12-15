"""Private, deterministic qualitative panels from genuine held-out photos and masks."""
import argparse,json
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
import torch
from training.data import SegDataset
from training.labels import CLASSES
from training.model import build
from training.provenance import sha256_file,split_identity
from evaluation.metrics import confusion,scores

PALETTE=np.array([[128,64,128],[244,35,232],[220,20,60],[0,0,142],[250,170,30],[255,255,255],[161,98,7],[0,180,180],[100,100,100],[107,142,35],[70,70,70],[70,130,180],[22,22,22]],np.uint8)
def colorize(mask):
    lut=np.zeros((256,3),np.uint8);lut[:len(CLASSES)]=PALETTE;lut[255]=[128,128,128]
    return Image.fromarray(lut[mask.astype(np.uint8)])
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--checkpoint',required=True)
    p.add_argument('--out',required=True);p.add_argument('--split',choices=['val','test'],default='test');p.add_argument('--count',type=int,default=12);a=p.parse_args()
    if a.count<1:raise ValueError('Positive count required')
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    ck=torch.load(a.checkpoint,map_location='cpu',weights_only=True)
    if tuple(ck['classes'])!=CLASSES:raise ValueError('Taxonomy mismatch')
    model=build(ck['model']).to(dev);model.load_state_dict(ck['state_dict']);model.eval()
    h,w=ck.get('input_size',[512,1024]);ds=SegDataset(a.data,a.split,(h,w))
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    # Equally spaced ordered indices chosen without inspecting predictions; not cherry-picked.
    indices=np.linspace(0,len(ds)-1,min(len(ds),a.count),dtype=int)
    rows=[]
    with torch.inference_mode():
        for i in indices:
            x,y=ds[int(i)];target=y.numpy();pred=model(x[None].to(dev)).argmax(1)[0].cpu().numpy()
            src=Image.open(ds.items[int(i)][0]).convert('RGB').resize((w,h),Image.Resampling.BILINEAR)
            truth=colorize(target);prediction=colorize(pred)
            error=np.zeros((h,w,3),np.uint8);error[target==255]=[128,128,128];error[(target!=255)&(target==pred)]=[32,130,80];error[(target!=255)&(target!=pred)]=[220,45,45]
            canvas=Image.new('RGB',(2*w,2*h+54),(25,32,42));draw=ImageDraw.Draw(canvas)
            for image,(px,py),label in [(src,(0,22),'RGB photo'),(truth,(w,22),'Ground truth'),(prediction,(0,h+44),'Prediction'),(Image.fromarray(error),(w,h+44),'Error: red / correct: green / ignored: gray')]:
                canvas.paste(image,(px,py));draw.text((px+5,py-16),label,fill='white')
            filename=f'panel-{int(i):04d}.png';canvas.save(out/filename)
            cm=confusion(target,pred,len(CLASSES));s=scores(cm);rows.append({'index':int(i),'file':filename,'image':ds.items[int(i)][0].name,'miou_gt_present':float(np.nanmean(s['iou'][cm.sum(1)>0])) if cm.sum()>0 else None})
    (out/'manifest.json').write_text(json.dumps({'split':a.split,'split_identity':split_identity(a.data,a.split),'checkpoint_sha256':sha256_file(a.checkpoint),'panels':rows,'note':'Private research visualization; retain dataset attribution and do not publish without reviewing license/privacy.'},indent=2,allow_nan=False))
    print(f'Created {len(rows)} panels locally: {out}')
if __name__=='__main__':main()
