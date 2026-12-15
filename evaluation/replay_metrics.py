"""Semantic scoring with a dedicated abstention column; ignored GT stays ignored."""
import numpy as np

def accumulate(target,pred,n):
    t=np.asarray(target).ravel();p=np.asarray(pred).ravel()
    if t.shape!=p.shape:raise ValueError('Shape mismatch')
    valid=t!=255;t=t[valid];p=p[valid]
    if np.any((t<0)|(t>=n)) or np.any((p<0)|((p>=n)&(p!=255))):raise ValueError('Invalid IDs')
    p=np.where(p==255,n,p)
    return np.bincount((n+1)*t+p,minlength=n*(n+1)).reshape(n,n+1)

def summarize(cm,classes):
    n=len(classes);cm=np.asarray(cm)
    if cm.shape!=(n,n+1) or cm.sum()<=0:raise ValueError('Empty or invalid confusion matrix')
    tp=cm[:,:n].diagonal();actual=cm.sum(1);predicted=cm[:,:n].sum(0);union=actual+predicted-tp
    def ratio(a,b):return float(a/b) if b else None
    iou=[ratio(a,b) for a,b in zip(tp,union)]
    return {'miou_gt_present':float(np.mean([iou[i] for i in range(n) if actual[i]>0])),
       'coverage':float(cm[:,:n].sum()/cm.sum()),'abstained_labeled_pixels':int(cm[:,n].sum()),
       'per_class':{c:{'iou':iou[i],'recall':ratio(tp[i],actual[i]),'precision':ratio(tp[i],predicted[i]),'support_pixels':int(actual[i]),'abstained_pixels':int(cm[i,n])} for i,c in enumerate(classes)},'confusion_with_abstention_column':cm.tolist()}
