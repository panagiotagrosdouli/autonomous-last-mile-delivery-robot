import torch
from torch.nn import functional as F
def segmentation_loss(logits,target,ignore=255,dice_weight=0.,class_weight=None):
    if not (target!=ignore).any(): return logits.sum()*0
    ce=F.cross_entropy(logits,target,ignore_index=ignore,weight=class_weight)
    if dice_weight==0: return ce
    valid=target!=ignore
    safe=target.masked_fill(~valid,0)
    truth=F.one_hot(safe,num_classes=logits.shape[1]).permute(0,3,1,2).float()*valid[:,None]
    pred=logits.float().softmax(1)*valid[:,None]  # FP32 reductions prevent AMP overflow
    axes=(0,2,3); support=truth.sum(axes)>0
    dice=(2*(pred*truth).sum(axes)+1e-6)/(pred.sum(axes)+truth.sum(axes)+1e-6)
    return ce+dice_weight*(1-dice[support].mean())
