"""Image-level bootstrap for exploratory segmentation uncertainty.
Use independent route/session groups instead of images when available."""
import numpy as np


def _matrices(values):
    m=np.asarray(values)
    if m.ndim!=3 or m.shape[0]<2 or m.shape[1]!=m.shape[2] or m.dtype.kind not in 'iu' or (m<0).any():
        raise ValueError('Expected at least two square integer confusion matrices')
    return m.astype(np.int64)


def _metric(cm, support):
    tp=cm.diagonal(); actual=cm.sum(1); pred=cm.sum(0)
    union=actual+pred-tp
    if not (actual[support]>0).all():return None
    return float(np.mean(tp[support]/union[support]))


def bootstrap(values, other=None, repetitions=2000, seed=42):
    """Fixed GT-supported classes; paired resampling for model differences.
    Draws without GT for any required class are excluded and counted explicitly.
    This conditional interval is exploratory; it is not a safety guarantee.
    """
    m=_matrices(values); n=len(m); total=m.sum(0); support=total.sum(1)>0
    if not support.any() or repetitions<1:raise ValueError('No support or invalid repetitions')
    b=None if other is None else _matrices(other)
    if b is not None and (b.shape!=m.shape or not np.array_equal(b.sum(2),m.sum(2))):
        raise ValueError('Paired images must have identical GT support')
    estimate=_metric(total,support)
    if b is not None:estimate-=_metric(b.sum(0),support)
    rng=np.random.default_rng(seed); draws=[]
    for _ in range(repetitions):
        ids=rng.integers(0,n,size=n); a=_metric(m[ids].sum(0),support)
        if a is None:continue
        if b is not None:a-=_metric(b[ids].sum(0),support)
        draws.append(a)
    return {'estimate':estimate,'percentile_95_interval':np.percentile(draws,[2.5,97.5]).tolist() if draws else None,
            'accepted_draws':len(draws),'rejected_draws':repetitions-len(draws),'repetitions':repetitions,'seed':seed,
            'unit':'image','paired_difference':b is not None,'supported_class_indices':np.flatnonzero(support).tolist(),
            'note':'Conditional image-level interval; correlated images/routes and rare-class exclusions limit interpretation.'}
