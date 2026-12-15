"""Heuristic advisory state; never authorizes crossing."""
import numpy as np
def classify(rgb):
    if rgb.ndim!=3 or rgb.shape[2]!=3 or min(rgb.shape[:2])<8: return 'unknown'
    x=rgb.astype(np.float32)/255.; r,g,b=x.transpose(2,0,1)
    bright=np.maximum.reduce([r,g,b])>.55
    red=bright&(r>1.5*g)&(r>1.5*b)
    green=bright&(g>1.35*r)&(g>1.35*b)
    amber=bright&(r>.60)&(g>.30)&(g<.95*r)&(b<.55*g)
    counts=np.array([red.sum(),amber.sum(),green.sum()])
    order=np.argsort(counts)
    if counts[order[-1]]<max(5,.015*r.size) or counts[order[-1]]<2*counts[order[-2]]: return 'unknown'
    return ('red','amber','green')[order[-1]]
