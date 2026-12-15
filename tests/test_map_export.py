import numpy as np
import pytest
from scripts.save_observed_map import occupancy_to_pgm

def test_flip_and_threshold():
    img,stats=occupancy_to_pgm([0,100,-1,50],2,2)
    assert img.tolist()==[[205,205],[254,0]]
    assert stats=={'free_cells':1,'occupied_cells':1,'unknown_cells':2}

def test_reject_invalid():
    with pytest.raises(ValueError):occupancy_to_pgm([101],1,1)
    with pytest.raises(ValueError):occupancy_to_pgm([0],2,1)
