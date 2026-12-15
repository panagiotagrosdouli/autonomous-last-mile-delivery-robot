import math
import torch
from torch.nn import functional as F

def boundary_pixels(target,ignore=255):
    """Mark both sides of valid label transitions, never ignore boundaries."""
    valid=target!=ignore
    edge=torch.zeros_like(valid)
    h=(target[...,1:]!=target[...,:-1]) & valid[...,1:] & valid[...,:-1]
    v=(target[...,1:,:]!=target[...,:-1,:]) & valid[...,1:,:] & valid[...,:-1,:]
    edge[...,1:] |= h;edge[...,:-1] |= h
    edge[...,1:,:] |= v;edge[...,:-1,:] |= v
    return edge

def segmentation_loss(logits,target,ignore=255,dice_weight=0.,class_weight=None,focal_gamma=0.,boundary_weight=0.):
    if any(not math.isfinite(x) or x<0 for x in (dice_weight,focal_gamma,boundary_weight)):
        raise ValueError('Loss weights must be finite and nonnegative')
    if not (target!=ignore).any(): return logits.sum()*0
    if focal_gamma==0 and boundary_weight==0:
        ce=F.cross_entropy(logits,target,ignore_index=ignore,weight=class_weight)
    else:
        valid=target!=ignore
        safe=target.masked_fill(~valid,0)
        # FP32, unweighted CE defines p_t even when class weighting is active.
        nll=F.cross_entropy(logits.float(),target,ignore_index=ignore,reduction='none')
        modulation=(-torch.expm1(-nll)).clamp(0,1).pow(focal_gamma) if focal_gamma else torch.ones_like(nll)
        weights=valid.float()
        if class_weight is not None: weights=weights*class_weight.float()[safe]
        if boundary_weight: weights=weights*(1+boundary_weight*boundary_pixels(target,ignore).float())
        ce=(nll*modulation*weights).sum()/weights.sum().clamp_min(1e-12)
    if dice_weight==0:return ce
    valid=target!=ignore
    safe=target.masked_fill(~valid,0)
    truth=F.one_hot(safe,num_classes=logits.shape[1]).permute(0,3,1,2).float()*valid[:,None]
    pred=logits.float().softmax(1)*valid[:,None]
    axes=(0,2,3);support=truth.sum(axes)>0
    dice=(2*(pred*truth).sum(axes)+1e-6)/(pred.sum(axes)+truth.sum(axes)+1e-6)
    return ce+dice_weight*(1-dice[support].mean())
