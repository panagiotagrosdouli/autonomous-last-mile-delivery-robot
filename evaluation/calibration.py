"""Streaming top-label calibration and selective risk, on all labeled pixels."""
import numpy as np

class Calibration:
    def __init__(self,bins=15,thresholds=(0.,.5,.7,.9,.95)):
        if bins<2: raise ValueError('Need at least two bins')
        self.bins=bins; self.thresholds=tuple(thresholds)
        self.count=np.zeros(bins,np.int64); self.correct=np.zeros(bins,np.float64); self.conf=np.zeros(bins,np.float64)
        self.accepted=np.zeros(len(thresholds),np.int64); self.errors=np.zeros(len(thresholds),np.int64)
    def update(self,target,pred,confidence,ignore=255):
        t,p,c=map(np.asarray,(target,pred,confidence))
        if t.shape!=p.shape or t.shape!=c.shape:raise ValueError('Shape mismatch')
        valid=t!=ignore;t,p,c=t[valid],p[valid],c[valid]
        if not np.isfinite(c).all() or (c<0).any() or (c>1).any():raise ValueError('Invalid confidence')
        ok=t==p; b=np.minimum((c*self.bins).astype(int),self.bins-1)
        self.count+=np.bincount(b,minlength=self.bins)
        self.correct+=np.bincount(b,weights=ok,minlength=self.bins)
        self.conf+=np.bincount(b,weights=c,minlength=self.bins)
        for i,v in enumerate(self.thresholds):
            keep=c>=v; self.accepted[i]+=keep.sum();self.errors[i]+=(keep&~ok).sum()
    def report(self):
        n=int(self.count.sum())
        if not n:raise ValueError('No labeled pixels')
        ece=float(np.abs(self.correct-self.conf).sum()/n)
        return {'labeled_pixels':n,'top_label_ece':ece,'bins':[{'count':int(k),'accuracy':float(a/k) if k else None,'mean_confidence':float(c/k) if k else None} for k,a,c in zip(self.count,self.correct,self.conf)],
            'selective_risk':[{'threshold':v,'coverage':int(k)/n,'error_rate':int(e)/int(k) if k else None,'rejected_pixels':n-int(k)} for v,k,e in zip(self.thresholds,self.accepted,self.errors)],
            'note':'Pixel-weighted top-label ECE; correlated pixels are not independent samples. Thresholds are descriptive, not selected on test. Unfiltered IoU is reported separately.'}
