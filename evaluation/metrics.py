import numpy as np

def confusion(target,pred,n,ignore=255):
    target=np.asarray(target).ravel(); pred=np.asarray(pred).ravel()
    if target.shape!=pred.shape: raise ValueError('Shape mismatch')
    keep=target!=ignore
    t=target[keep]; p=pred[keep]
    if ((t<0)|(t>=n)|(p<0)|(p>=n)).any(): raise ValueError('Invalid IDs')
    return np.bincount(n*t+p,minlength=n*n).reshape(n,n)

def scores(cm):
    cm=np.asarray(cm,dtype=float); tp=cm.diagonal(); actual=cm.sum(1); predicted=cm.sum(0)
    def div(a,b): return np.divide(a,b,out=np.full_like(a,np.nan),where=b>0)
    iou=div(tp,actual+predicted-tp); dice=div(2*tp,actual+predicted); recall=div(tp,actual)
    return {'iou':iou,'dice':dice,'recall':recall,'precision':div(tp,predicted),'miou':float(np.nanmean(iou))}
