import argparse, random
from pathlib import Path
import numpy as np
import torch
from torch.utils.data import DataLoader,WeightedRandomSampler
from training.class_balance import class_weights,image_weights,training_histograms
from training.data import SegDataset
from training.model import build
from training.backbones import load_backbone
from training.losses import segmentation_loss
from training.labels import CLASSES,IGNORE
from evaluation.metrics import confusion,scores
from training.provenance import split_identity,runtime

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--data',required=True); p.add_argument('--model',choices=['segformer','segformer_b2','deeplabv3','deeplabv3plus','lraspp','pidnet'],default='segformer')
    p.add_argument('--epochs',type=int,default=50); p.add_argument('--batch',type=int,default=4)
    p.add_argument('--height',type=int,default=512); p.add_argument('--width',type=int,default=1024)
    p.add_argument('--dice-weight',type=float,default=0.); p.add_argument('--lr',type=float,default=6e-5)
    p.add_argument('--scratch',action='store_true')
    p.add_argument('--backbone-weights',help='Local reviewed timm ImageNet file; see training/backbones.py')
    p.add_argument('--selection',choices=['union','gt-present'],default='gt-present')
    p.add_argument('--deterministic',action='store_true')
    p.add_argument('--require-cuda',action='store_true')
    p.add_argument('--amp',action='store_true')
    p.add_argument('--cpu-bf16',action='store_true',help='bfloat16 autocast with channels-last on CPU; validation stays FP32')
    p.add_argument('--keep-aspect',action='store_true',help='No distortion: resize, then crop or pad')
    p.add_argument('--scale',type=float,nargs=2,default=(1.,1.),help='Random training scale range with --keep-aspect')
    p.add_argument('--balanced-ce',action='store_true')
    p.add_argument('--person-boost',type=float,default=1.)
    p.add_argument('--cosine-lr',action='store_true')
    p.add_argument('--patience',type=int,default=10)
    p.add_argument('--person-selection-weight',type=float,default=0.)
    p.add_argument('--seed',type=int,default=42); p.add_argument('--out',default='models/checkpoint.pt')
    a=p.parse_args(); random.seed(a.seed); np.random.seed(a.seed); torch.manual_seed(a.seed)
    if min(a.epochs,a.batch,a.height,a.width)<1 or a.lr<=0 or a.dice_weight<0 or not 0<a.scale[0]<=a.scale[1] or (tuple(a.scale)!=(1.,1.) and not a.keep_aspect):raise ValueError('Invalid training configuration')
    if a.deterministic:
        torch.use_deterministic_algorithms(True);torch.backends.cudnn.benchmark=False
    provenance={'train':split_identity(a.data,'train'),'val':split_identity(a.data,'val'),'runtime':runtime(),'config':vars(a).copy()}
    provenance['config'].pop('data');provenance['config'].pop('out');provenance['config'].pop('backbone_weights')
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    if (a.require_cuda or a.amp) and dev!='cuda':raise RuntimeError('CUDA required; refusing silent CPU fallback')
    scaler=torch.amp.GradScaler('cuda',enabled=a.amp)
    if a.patience<1 or not np.isfinite(a.person_boost) or a.person_boost<1 or not 0<=a.person_selection_weight<=1:raise ValueError('Invalid balance or selection settings')
    if a.cpu_bf16 and dev!='cpu':raise ValueError('--cpu-bf16 is CPU only')
    ds=SegDataset(a.data,'train',(a.height,a.width),a.keep_aspect,tuple(a.scale));sampler=None;weight=None
    if a.balanced_ce or a.person_boost>1:
        hist=training_histograms(ds,len(CLASSES));counts=hist.sum(0)
        provenance['training_pixels']=dict(zip(CLASSES,counts.tolist()))
        if a.balanced_ce:
            weights=class_weights(counts);weight=torch.tensor(weights,device=dev);provenance['class_weights']=dict(zip(CLASSES,weights.tolist()))
        if a.person_boost>1:
            per_image=image_weights(hist,CLASSES.index('person'),a.person_boost)
            if not (hist[:,CLASSES.index('person')]>0).any():raise ValueError('No labeled person pixels in training')
            sampler=WeightedRandomSampler(per_image,len(ds),replacement=True,generator=torch.Generator().manual_seed(a.seed))
    train=DataLoader(ds,batch_size=a.batch,shuffle=sampler is None,sampler=sampler,drop_last=(a.model in ('deeplabv3','deeplabv3plus','pidnet')))
    if len(train)==0 or (a.model in ('deeplabv3','deeplabv3plus','pidnet') and a.batch<2): raise ValueError('CNN training requires at least one full batch of two or more images')
    val=DataLoader(SegDataset(a.data,'val',(a.height,a.width),a.keep_aspect),batch_size=1)
    if a.backbone_weights:
        if a.scratch:raise ValueError('Choose --scratch or --backbone-weights')
        model=build(a.model,pretrained=False);provenance['backbone']=load_backbone(model,a.model,a.backbone_weights);model=model.to(dev)
    else:model=build(a.model,pretrained=not a.scratch).to(dev)
    if a.cpu_bf16:model=model.to(memory_format=torch.channels_last)
    opt=torch.optim.AdamW(model.parameters(),lr=a.lr)
    scheduler=torch.optim.lr_scheduler.CosineAnnealingLR(opt,T_max=a.epochs,eta_min=a.lr*.1) if a.cosine_lr else None
    best=-1.; stale=0
    for epoch in range(a.epochs):
        model.train()
        for x,y in train:
            x,y=x.to(dev),y.to(dev)
            if not (y!=IGNORE).any(): continue
            opt.zero_grad(set_to_none=True)
            with torch.autocast(device_type=dev,dtype=torch.bfloat16 if a.cpu_bf16 else None,enabled=a.amp or a.cpu_bf16):
                loss=segmentation_loss(model(x),y,IGNORE,a.dice_weight,weight)
            if not torch.isfinite(loss):raise RuntimeError('Nonfinite training loss')
            scaler.scale(loss).backward()
            if a.balanced_ce:
                scaler.unscale_(opt);torch.nn.utils.clip_grad_norm_(model.parameters(),1.0,error_if_nonfinite=not a.amp)
            scaler.step(opt);scaler.update()
        model.eval(); cm=np.zeros((len(CLASSES),len(CLASSES)),dtype=np.int64)
        with torch.inference_mode():
            for x,y in val: cm+=confusion(y.numpy(),model(x.to(dev)).argmax(1).cpu().numpy(),len(CLASSES))
        stats=scores(cm); supported=cm.sum(1)>0
        miou=stats['miou'] if a.selection=='union' else float(np.nanmean(stats['iou'][supported]))
        if not np.isfinite(miou):raise ValueError('Validation has no usable labeled pixels')
        print(f'epoch={epoch+1} val_mIoU={miou:.4f} selection={a.selection}',flush=True)
        person=stats['iou'][CLASSES.index('person')]
        if a.person_selection_weight and not np.isfinite(person):raise ValueError('No usable person IoU on validation')
        criterion=(1-a.person_selection_weight)*miou+a.person_selection_weight*float(person) if a.person_selection_weight else miou
        print(f'val_person_iou={person:.4f} selection_score={criterion:.4f}',flush=True)
        if scheduler:scheduler.step()
        if criterion>best:
            best=criterion; stale=0; Path(a.out).parent.mkdir(parents=True,exist_ok=True)
            torch.save({'model':a.model,'state_dict':model.state_dict(),'classes':CLASSES,'seed':a.seed,'input_size':[a.height,a.width],'keep_aspect':a.keep_aspect,'provenance':provenance,'best_epoch':epoch+1,'validation_score':float(criterion),'validation_miou':float(miou)},a.out)
        else:
            stale+=1
            if stale>=a.patience: break
if __name__=='__main__': main()
