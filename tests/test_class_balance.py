import numpy as np
import pytest
from training.class_balance import class_weights,image_weights,training_histograms

def test_rare_class_weight():
    w=class_weights([10000,100,0],cap=4)
    assert w[1]>w[0] and w[2]==1
    assert (w>=.25).all() and (w<=4).all()

def test_sampling():
    assert image_weights([[100,0],[90,10],[0,1]],1,3).tolist()==[1,3,3]

def test_reject_nontraining():
    class Val:split='val'
    with pytest.raises(ValueError):training_histograms(Val(),3)

def test_invalid_counts():
    with pytest.raises(ValueError):class_weights([0,0])
    with pytest.raises(ValueError):class_weights([1,-1])
    with pytest.raises(ValueError):image_weights([[0,1]],1,float('nan'))
