"""Evaluate Cityscapes pretrained baseline with exactly the fine-tuned test geometry."""
import argparse,json,time
from pathlib import Path
import numpy as np
import torch
from torch.nn.functional import interpolate
from torch.utils.data import DataLoader
from transformers import SegformerForSemanticSegmentation
from training.data import SegDataset
from training.labels import CITYSCAPES,CLASSES
from evaluation.metrics import confusion,scores
from training.provenance import split_identity,runtime
def main():
    p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--out',required=True)
    p.add_argument('--height',type=int,default=192);p.add_argument('--width',type=int,default=320);a=p.parse_args()
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    net=SegformerForSemanticSegmentation.from_pretrained('nvidia/segformer-b0-finetuned-cityscapes-512-1024').eval().to(dev)
    lut=torch.tensor([CITYSCAPES[i] for i in range(19)],device=dev)
    data=SegDataset(a.data,'test',(a.height,a.width));cm=np.zeros((len(CLASSES),len(CLASSES)),np.int64);times=[]
    def sync():
        if dev=='cuda':torch.cuda.synchronize()
    with torch.inference_mode():
        for j,(x,y) in enumerate(DataLoader(data,batch_size=1)):
            x=x.to(dev)
            if j==0:
                for _ in range(5):net(pixel_values=x)
            sync();t=time.perf_counter();logits=net(pixel_values=x).logits
            pred=lut[interpolate(logits,size=y.shape[-2:],mode='bilinear',align_corners=False).argmax(1)]
            sync();times.append(time.perf_counter()-t);cm+=confusion(y.numpy(),pred.cpu().numpy(),len(CLASSES))
    s=scores(cm);clean=lambda v:float(v) if np.isfinite(v) else None
    report={'test_content_sha256':split_identity(a.data,'test')['sha256'],'runtime':runtime(),'model':'segformer_cityscapes_baseline','input_size':[a.height,a.width],'images':len(data),'device':dev,'miou':clean(s['miou']),'miou_gt_present':clean(np.nanmean(s['iou'][cm.sum(1)>0])),'gt_support_pixels':dict(zip(CLASSES,cm.sum(1).tolist())),'per_class':{c:{k:clean(s[k][i]) for k in ('iou','dice','recall','precision')} for i,c in enumerate(CLASSES)},'confusion':cm.tolist(),'inference_ms_p50':1000*np.percentile(times,50),'inference_ms_p95':1000*np.percentile(times,95),'inference_fps':1/np.mean(times),'note':'Baseline cannot predict crosswalk or curb separately.'}
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(report,indent=2,allow_nan=False));print(json.dumps(report,indent=2,allow_nan=False))
if __name__=='__main__':main()
