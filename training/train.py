import argparse, random
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import DataLoader
from training.data import SegDataset
from training.model import build
from training.losses import segmentation_loss
from training.labels import CLASSES,IGNORE
from evaluation.metrics import confusion,scores

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--data',required=True); p.add_argument('--model',choices=['segformer','deeplabv3','deeplabv3plus','lraspp','pidnet'],default='segformer')
    p.add_argument('--epochs',type=int,default=50); p.add_argument('--batch',type=int,default=4)
    p.add_argument('--height',type=int,default=512); p.add_argument('--width',type=int,default=1024)
    p.add_argument('--dice-weight',type=float,default=0.); p.add_argument('--lr',type=float,default=6e-5)
    p.add_argument('--scratch',action='store_true')
    p.add_argument('--seed',type=int,default=42); p.add_argument('--out',default='models/checkpoint.pt')
    a=p.parse_args(); random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    train=DataLoader(SegDataset(a.data,'train',(a.height,a.width)),batch_size=a.batch,shuffle=True,drop_last=(a.model in ('deeplabv3','deeplabv3plus','pidnet')))
    if len(train)==0 or (a.model in ('deeplabv3','deeplabv3plus','pidnet') and a.batch<2): raise ValueError('CNN training requires at least one full batch of two or more images')
    val=DataLoader(SegDataset(a.data,'val',(a.height,a.width)),batch_size=1)
    model=build(a.model,pretrained=not a.scratch).to(dev)
    opt=torch.optim.AdamW(model.parameters(),lr=a.lr)
    best=-1.; stale=0
    for epoch in range(a.epochs):
        model.train()
        for x,y in train:
            x,y=x.to(dev),y.to(dev)
            if not (y!=IGNORE).any(): continue
            opt.zero_grad(); loss=segmentation_loss(model(x),y,IGNORE,a.dice_weight); loss.backward(); opt.step()
        model.eval(); cm=np.zeros((len(CLASSES),len(CLASSES)),dtype=np.int64)
        with torch.inference_mode():
            for x,y in val: cm+=confusion(y.numpy(),model(x.to(dev)).argmax(1).cpu().numpy(),len(CLASSES))
        miou=scores(cm)['miou']; print(f'epoch={epoch+1} val_mIoU={miou:.4f}')
        if miou>best:
            best=miou; stale=0; Path(a.out).parent.mkdir(parents=True,exist_ok=True)
            torch.save({'model':a.model,'state_dict':model.state_dict(),'classes':CLASSES,'seed':a.seed,'input_size':[a.height,a.width]},a.out)
        else:
            stale+=1
            if stale>=10: break
if __name__=='__main__': main()
