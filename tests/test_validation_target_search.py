import numpy as np
import pytest
from evaluation.validation_target_search import select
from training.labels import CLASSES

def report(cm):
    return {'evaluation_split':'val','evaluation_content_sha256':'val','checkpoint_sha256':'ck','images':224,'input_size':[512,1024],'seed':42,'model':'segformer',
        'gt_support_pixels':dict(zip(CLASSES,cm.sum(1).tolist())),'confusion':cm.tolist(),
        'training_provenance':{'train':{'sha256':'train'},'val':{'sha256':'val'}}}

def test_target_and_selection():
    cm=np.eye(len(CLASSES),dtype=int)*100
    bad=cm.copy();i=CLASSES.index('person');bad[i,i]=50;bad[i,0]=50
    result=select([('bad',report(bad)),('good',report(cm))])
    assert result['selected']=='good'
    assert result['all_metrics_above_95']

def test_undefined_person_precision_fails():
    cm=np.eye(len(CLASSES),dtype=int)*100
    i=CLASSES.index('person');cm[i,i]=0;cm[i,0]=100
    result=select([('bad',report(cm))])
    assert not result['all_metrics_above_95']
    assert result['candidates'][0]['metrics']['person_precision']==0

def test_no_test_selection():
    r=report(np.eye(len(CLASSES),dtype=int)*100);r['evaluation_split']='test'
    with pytest.raises(ValueError):select([('bad',r)])
