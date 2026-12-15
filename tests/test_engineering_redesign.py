import numpy as np
import pytest
from PIL import Image
from evaluation.calibration import Calibration
from evaluation.navigation_acceptance import assess,wilson
from scripts.audit_leakage import audit

def test_calibration_keeps_rejected_in_denominator():
    c=Calibration();c.update(np.array([1,1,255]),np.array([1,0,0]),np.array([.9,.6,1.]))
    r=c.report();assert r['labeled_pixels']==2
    assert r['top_label_ece']==pytest.approx(.35)
    assert r['selective_risk'][-1]['coverage']==0
    assert r['selective_risk'][-1]['error_rate'] is None
def test_invalid_confidence():
    with pytest.raises(ValueError):Calibration().update([0],[0],[float('nan')])
def test_exact_leak(tmp_path):
    for split in ('train','val'):
        d=tmp_path/split/'images';d.mkdir(parents=True)
        Image.new('RGB',(16,16),'red').save(d/'a.png')
    r=audit(tmp_path,('train','val'))
    assert r['exact_pairs']==1
def test_near_candidate_not_exact(tmp_path):
    for split,color in [('train','red'),('val','blue')]:
        d=tmp_path/split/'images';d.mkdir(parents=True)
        Image.new('RGB',(16,16),color).save(d/'a.png')
    r=audit(tmp_path,('train','val'))
    assert r['exact_pairs']==0 and r['near_candidate_pairs']==1
def test_missing_trial_and_contact():
    r=assess(list(range(100)),[{'trial_id':i,'success':True} for i in range(99)])
    assert r['success_rate']==.99 and r['missing']==1
    assert r['collisions'] is None and not r['collision_target_pass']
def test_confidence_not_point_estimate():
    assert wilson(96,100)[0]<.95
    assert assess(list(range(100)),[{'trial_id':i,'success':True,'contact_monitor_complete':True,'collision_count':0} for i in range(100)])['confidence_target_pass']
