"""Exploratory cross-domain evaluation: pretrained Cityscapes model, no fine-tuning."""
import argparse,json,time
from pathlib import Path
import numpy as np
from PIL import Image
import torch
from torch.nn.functional import interpolate
from transformers import SegformerForSemanticSegmentation
from training.labels import CITYSCAPES,CLASSES,IGNORE
from evaluation.metrics import confusion,scores

def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); p.add_argument('--out',required=True); p.add_argument('--height',type=int,default=512);p.add_argument('--width',type=int,default=1024);a=p.parse_args()
    root=Path(a.data); dev='cuda' if torch.cuda.is_available() else 'cpu'
    model=SegformerForSemanticSegmentation.from_pretrained('nvidia/segformer-b0-finetuned-cityscapes-512-1024').eval().to(dev)
    lut=np.array([CITYSCAPES[i] for i in range(19)],np.uint8)
    files=sorted((root/'images').glob('*.png'))
    if not files: raise ValueError('No images')
    cm=np.zeros((len(CLASSES),len(CLASSES)),np.int64); times=[]
    with torch.inference_mode():
        for path in files:
            im=Image.open(path).convert('RGB'); y=np.asarray(Image.open(root/'masks'/path.name))
            x=np.asarray(im.resize((a.width,a.height)),np.float32)/255
            x=(x-np.array([.485,.456,.406],np.float32))/np.array([.229,.224,.225],np.float32)
            x=torch.from_numpy(x.transpose(2,0,1)).unsqueeze(0).to(dev)
            if dev=='cuda': torch.cuda.synchronize()
            t=time.perf_counter(); logits=model(pixel_values=x).logits
            pred=interpolate(logits,size=y.shape,mode='bilinear',align_corners=False).argmax(1)[0].cpu().numpy()
            if dev=='cuda': torch.cuda.synchronize()
            times.append(time.perf_counter()-t); cm+=confusion(y,lut[pred],len(CLASSES))
    s=scores(cm); clean=lambda v: float(v) if np.isfinite(v) else None
    report={'note':'exploratory sample; not an independent robot-domain test; includes classes unavailable in pretrained model','images':len(files),'input_size':[a.height,a.width],'device':dev,'miou':clean(s['miou']),'per_class':{c:{'iou':clean(s['iou'][i]),'support_pixels':int(cm[i].sum()),'available_in_pretrained':i in CITYSCAPES.values()} for i,c in enumerate(CLASSES)},'confusion':cm.tolist(),'pipeline_ms_p95':1000*np.percentile(times,95)}
    out=Path(a.out); out.parent.mkdir(parents=True,exist_ok=True); out.write_text(json.dumps(report,indent=2,allow_nan=False)); print(json.dumps(report,indent=2,allow_nan=False))
if __name__=='__main__':main()
