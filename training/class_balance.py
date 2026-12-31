"""Training-only class frequency weighting and rare-image sampling."""
import numpy as np
from PIL import Image
from .pair_validation import read_aligned_pair

def class_weights(counts, cap=4.0):
    counts=np.asarray(counts,dtype=np.float64)
    if counts.ndim!=1 or not np.isfinite(counts).all() or (counts<0).any() or not (counts>0).any() or not np.isfinite(cap) or cap<1:
        raise ValueError('Invalid class counts or cap')
    present=counts>0
    w=np.ones_like(counts)
    w[present]=np.clip(np.sqrt(np.median(counts[present])/counts[present]),1/cap,cap)
    # Absent categories never occur as targets. Do not mask their logits or hide false positives.
    return w.astype(np.float32)

def image_weights(histograms, rare_id, boost=2.0):
    hist=np.asarray(histograms)
    if hist.ndim!=2 or len(hist)==0 or not 0<=rare_id<hist.shape[1] or (hist<0).any() or not np.isfinite(hist).all() or not np.isfinite(boost) or boost<1:
        raise ValueError('Invalid sampling configuration')
    # Only training images with a visible annotated rare-class pixel are oversampled.
    return np.where(hist[:,rare_id]>0,boost,1.).astype(np.float64)

def training_histograms(dataset,n):
    if dataset.split!='train':raise ValueError('Class balancing must use training data only')
    h,w=dataset.size
    rows=[]
    for image,mask in dataset.items:
        _,indexed=read_aligned_pair(image,mask,n)
        y=np.asarray(indexed.resize((w,h),Image.Resampling.NEAREST),dtype=np.int64)
        if y.ndim!=2 or not np.isin(y,list(range(n))+[255]).all():raise ValueError('Invalid training mask')
        rows.append(np.bincount(y[y!=255],minlength=n))
    if not rows:raise ValueError('No training masks')
    return np.stack(rows)
