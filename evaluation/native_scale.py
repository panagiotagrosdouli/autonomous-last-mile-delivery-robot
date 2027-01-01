"""Score checkpoints on labels at their stored resolution, so input sizes and aspect handling are comparable."""
import argparse,json
import numpy as np
import torch
from PIL import Image
from torch.nn import functional as F
from evaluation.metrics import confusion,scores
from training.data import SegDataset
from training.labels import CLASSES
from training.model import build
from training.provenance import sha256_file,split_identity

def logits_at_label_size(net,x,shape,keep_aspect):
    """Undo padding and resizing of the network input; shape is the label's (height, width)."""
    H,W=shape;h,w=x.shape[-2:];z=net(x)
    if keep_aspect:
        f=min(h/H,w/W);nh,nw=max(1,round(H*f)),max(1,round(W*f));dy,dx=(h-nh)//2,(w-nw)//2;z=z[...,dy:dy+nh,dx:dx+nw]
    return F.interpolate(z,(H,W),mode='bilinear',align_corners=False)

def main():
    p=argparse.ArgumentParser();p.add_argument('--data',required=True);p.add_argument('--checkpoint',required=True);p.add_argument('--split',choices=['val','test'],required=True);p.add_argument('--flip',action='store_true',help='Average with the mirrored image');a=p.parse_args()
    ck=torch.load(a.checkpoint,map_location='cpu',weights_only=True);net=build(ck['model']);net.load_state_dict(ck['state_dict']);net.eval()
    keep=ck.get('keep_aspect',False);ds=SegDataset(a.data,a.split,tuple(ck['input_size']),keep);per=[]
    with torch.inference_mode():
        for i in range(len(ds)):
            x=ds[i][0][None];y=np.array(Image.open(ds.items[i][1]),dtype=np.int64);z=logits_at_label_size(net,x,y.shape,keep).softmax(1)
            if a.flip:z=z+logits_at_label_size(net,x.flip(-1),y.shape,keep).softmax(1).flip(-1)
            per.append(confusion(y[None],z.argmax(1).numpy(),len(CLASSES)))
    c=np.sum(per,0);s=scores(c);ok=c.sum(1)>0;n=c/np.maximum(c.sum(1,keepdims=True),1);road,walk=CLASSES.index('road'),CLASSES.index('sidewalk')
    print(json.dumps({'split':a.split,'split_sha256':split_identity(a.data,a.split)['sha256'],'checkpoint_sha256':sha256_file(a.checkpoint),'model':ck['model'],'seed':ck['seed'],'input_size':ck['input_size'],'keep_aspect':keep,'flip':a.flip,'images':len(ds),'scored_at':'stored label resolution','miou_gt_present':float(np.nanmean(s['iou'][ok])),'iou':{k:float(s['iou'][i]) for i,k in enumerate(CLASSES) if ok[i]},'recall':{k:float(s['recall'][i]) for i,k in enumerate(CLASSES) if ok[i]},'road_called_sidewalk':float(n[road,walk]),'confusion':c.tolist(),'per_image':[x.tolist() for x in per]}))
if __name__=='__main__':main()
