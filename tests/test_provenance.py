from training.provenance import split_identity
from evaluation.aggregate_seeds import aggregate
import pytest

def test_hash_changes_on_mask_change(tmp_path):
    root=tmp_path/'test';(root/'images').mkdir(parents=True);(root/'masks').mkdir()
    (root/'images'/'a.png').write_bytes(b'image');m=root/'masks'/'a.png';m.write_bytes(b'mask')
    a=split_identity(tmp_path,'test');m.write_bytes(b'changed');b=split_identity(tmp_path,'test')
    assert a['images']==b['images']==1 and a['sha256']!=b['sha256']

def report(seed,score):
    return {'model':'segformer','seed':seed,'test_content_sha256':'test','images':32,'input_size':[192,320],
       'gt_support_pixels':{'sidewalk':12},'miou_gt_present':score,'per_class':{'sidewalk':{'iou':score}},
       'training_provenance':{'train':{'sha256':'train'},'val':{'sha256':'val'},'config':{'seed':seed,'epochs':8}}}
def test_seed_stats():
    r=aggregate([report(42,.5),report(43,.7)])
    assert r['models']['segformer']['supported_miou']['mean']==pytest.approx(.6)
def test_mismatched_hash():
    a=report(42,.5);b=report(43,.7);b['test_content_sha256']='other'
    with pytest.raises(ValueError):aggregate([a,b])
def test_duplicate_seed():
    with pytest.raises(ValueError):aggregate([report(42,.5),report(42,.7)])
