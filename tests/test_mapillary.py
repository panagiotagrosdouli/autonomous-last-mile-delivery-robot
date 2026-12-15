import numpy as np
import pytest
from scripts.prepare_mapillary import compile_mapping,convert_mask

def test_explicit_taxonomy():
    cfg={'labels':[{'name':'flat--road'},{'name':'object--traffic-light'},{'name':'construction--barrier--curb'}]}
    mapping={'flat--road':'road','object--traffic-light':'traffic_light','construction--barrier--curb':'curb'}
    lut=compile_mapping(cfg,mapping)
    assert convert_mask(np.array([[0,1,2,255]],np.uint8),lut,3).tolist()==[[0,4,6,255]]
    with pytest.raises(ValueError):compile_mapping(cfg,{'flat--road':'road'})
    with pytest.raises(ValueError):convert_mask(np.array([[3]],np.uint8),lut,3)
    with pytest.raises(ValueError):convert_mask(np.zeros((1,1,3),np.uint8),lut,3)
