import copy
import numpy as np
import pytest
from evaluation.target95 import check
from evaluation.metrics import scores
from training.labels import CLASSES

def reports(cm):
    s=scores(cm); sup=cm.sum(1)
    return [dict(seed=seed,model='segformer',evaluation_split='test',images=222,
        input_size=[384,640],test_content_sha256='test',checkpoint_sha256=str(seed),
        training_provenance={'train':{'sha256':'train'},'val':{'sha256':'val'},'config':{'seed':seed}},
        gt_support_pixels=dict(zip(CLASSES,sup.tolist())),confusion=cm.tolist(),
        miou_gt_present=float(np.mean(s['iou'][sup>0])),
        per_class={c:{'iou':float(s['iou'][i])} for i,c in enumerate(CLASSES) if sup[i]>0})
        for seed in (42,43,44)]

def test_pass():
    assert check(reports(np.eye(len(CLASSES),dtype=int)*100))['all_seeds_pass']

def test_95_is_not_above_95():
    cm=np.eye(len(CLASSES),dtype=int)*100
    person=CLASSES.index('person')
    cm[person,person]=95;cm[person,CLASSES.index('road')]=5
    assert not check(reports(cm))['all_seeds_pass']

def test_missing_person_support():
    cm=np.eye(len(CLASSES),dtype=int)*100
    cm[CLASSES.index('person'),:]=0
    assert not check(reports(cm))['all_seeds_pass']

def test_no_validation():
    r=reports(np.eye(len(CLASSES),dtype=int)*100);r[0]['evaluation_split']='val'
    with pytest.raises(ValueError):check(r)

def test_inconsistent_support():
    r=reports(np.eye(len(CLASSES),dtype=int)*100)
    for x in r:x['gt_support_pixels']['person']=99
    with pytest.raises(ValueError):check(r)
