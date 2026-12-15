import pytest
from evaluation.detection_benchmark import category_map,boxes_to_coco


def test_mapping_uses_names_not_numeric_ids():
    assert category_map(['background','person','N/A','car'],[{'name':'car','id':20},{'name':'person','id':7}])=={1:7,3:20}
    with pytest.raises(ValueError):category_map(['background','person'],[{'name':'person','id':1},{'name':'person','id':2}])


def test_clips_boxes_and_preserves_original_indices():
    p={'boxes':[[-1,2,12,8],[1,1,1,3],[0,0,2,2]],'labels':[1,1,3],'scores':[.9,.8,.7]}
    result=boxes_to_coco(p,4,{1:7},10,10)
    assert result==[(0,{'image_id':4,'category_id':7,'bbox':[0.,2.,10.,6.],'score':.9})]


def test_invalid_predictions_fail():
    with pytest.raises(ValueError):boxes_to_coco({'boxes':[[0,0,1,1]],'labels':[1],'scores':[float('nan')]},4,{1:7},10,10)
