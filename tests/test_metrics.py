import numpy as np
from evaluation.metrics import confusion,scores
def test_confusion():
    cm=confusion(np.array([0,0,1,255]),np.array([0,1,1,0]),2)
    assert cm.tolist()==[[1,1],[0,1]]
    assert scores(cm)['miou']==.5
def test_ignore():
    cm=confusion([0,255],[0,1],2)
    assert scores(cm)['miou']==1.
