import pytest
from scripts.semantic_grid_preflight import statistics
def test_freshness():
    s=statistics([-.1,0.,.2,.5,.6],[.1,.4])
    assert s['fresh_fraction']==pytest.approx(.6)
    assert s['max_receive_gap_wall_s']==.4
def test_empty_stream():
    assert statistics([],[])['fresh_fraction']==0
    assert statistics([],[])['age_p95_s'] is None


def test_grid_time():
    from scripts.semantic_grid_preflight import advancing
    assert advancing([1, 2, 3])
    for seq in ([], [0, 1], [1, 1], [2, 1]):
        assert not advancing(seq)


def test_signed_ros_grid_representation():
    import numpy as np
    from array import array
    data = np.array([[-1,0],[1,100]],dtype=np.int8)
    assert list(array('b',data.tobytes()))==data.ravel().tolist()
