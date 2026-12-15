import copy
import pytest
from scripts.select_validation_recipe import select

def report(m,p):
    return {'evaluation_split':'val','evaluation_content_sha256':'abc','input_size':[192,320],
            'images':64,'gt_support_pixels':{'person':10},'model':'segformer','seed':42,
            'training_provenance':{'train':{'sha256':'train'},'val':{'sha256':'abc'}},
            'miou_gt_present':m,'per_class':{'person':{'iou':p}}}

def test_selection():
    assert select([('control',report(.6,.3)),('balanced',report(.59,.55))])['selected']=='balanced'

def test_no_test_selection():
    r=report(.9,.9);r['evaluation_split']='test'
    with pytest.raises(ValueError):select([('control',report(.6,.3)),('balanced',r)])

@pytest.mark.parametrize('field,value',[('evaluation_content_sha256','different'),('seed',43),('gt_support_pixels',{'person':0})])
def test_mismatched_comparison(field,value):
    r=report(.7,.5);r[field]=value
    with pytest.raises(ValueError):select([('control',report(.6,.3)),('balanced',r)])
