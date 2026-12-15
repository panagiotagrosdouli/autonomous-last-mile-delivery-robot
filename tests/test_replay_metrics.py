import numpy as np
import pytest
from evaluation.replay_metrics import accumulate,summarize
def test_abstention_is_false_negative():
    cm=accumulate([0,0,1,255],[0,255,1,0],2)
    s=summarize(cm,['road','sidewalk'])
    assert cm.tolist()==[[1,0,1],[0,1,0]]
    assert s['miou_gt_present']==pytest.approx(.75)
    assert s['coverage']==pytest.approx(2/3)
    assert s['per_class']['road']['recall']==.5
def test_wrong_label_rejected():
    with pytest.raises(ValueError):accumulate([0],[3],2)
