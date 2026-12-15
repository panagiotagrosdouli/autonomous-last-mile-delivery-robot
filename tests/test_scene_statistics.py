import numpy as np
import pytest
from evaluation.scene_statistics import bootstrap


def test_perfect_and_paired_identical():
    m=np.array([[[5,0],[0,2]],[[2,0],[0,3]]])
    a=bootstrap(m,repetitions=50)
    assert a['estimate']==1 and a['percentile_95_interval']==[1,1]
    b=bootstrap(m,m,repetitions=50)
    assert b['estimate']==0 and b['percentile_95_interval']==[0,0]


def test_missing_rare_class_draws_reported():
    m=np.array([[[5,0],[0,0]],[[1,0],[0,1]]])
    a=bootstrap(m,repetitions=100,seed=42)
    assert 0<a['rejected_draws']<100
    assert a['accepted_draws']+a['rejected_draws']==100


def test_incompatible_pairs():
    m=np.array([[[5,0],[0,2]],[[2,0],[0,3]]])
    with pytest.raises(ValueError):bootstrap(m,m*2)
    with pytest.raises(ValueError):bootstrap(m[:1])
