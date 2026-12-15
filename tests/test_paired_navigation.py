from evaluation.paired_navigation import summarize
import pytest

PLAN=[{'case':'short','goal_xy':[2.,2.]}]
def report(mode):
    return {'case':'short','mode':mode,'goal_xy':[2.,2.],'initial_xy':[0.,2.],'success':True,'action_status':'4','distance_m':1.8,'collision_count':None}
def test_unknown_collision_and_small_sample():
    s=summarize(PLAN,[report('geometry'),report('semantic')])['modes']
    assert s['geometry']['success_rate']==1
    assert s['geometry']['collision_count'] is None
    assert not s['geometry']['rate_target_pass']
    assert not s['geometry']['collision_target_pass']
def test_missing_failure():
    assert summarize(PLAN,[report('geometry')])['modes']['semantic']['success_rate']==0
def test_duplicate():
    with pytest.raises(ValueError):summarize(PLAN,[report('geometry'),report('geometry')])
def test_wrong_goal():
    r=report('semantic');r['goal_xy']=[0.,0.]
    assert summarize(PLAN,[r])['modes']['semantic']['successes']==0
