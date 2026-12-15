import sys
from pathlib import Path
from types import SimpleNamespace
import numpy as np
import pytest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot'))
from hermes_robot.semantic_cloud import decode_xyz, obstacle_indices
from scripts.semantic_grid_preflight import stream_health


def cloud(rows):
    a=np.asarray(rows,dtype='<f4').reshape(-1,3)
    return SimpleNamespace(height=1,width=len(a),point_step=12,is_bigendian=False,
        fields=[SimpleNamespace(name=n,offset=i*4,datatype=7,count=1) for i,n in enumerate('xyz')],
        row_step=12*len(a),data=a.tobytes())


def test_empty_and_nonfinite_cloud():
    assert decode_xyz(cloud([])).shape==(0,3)
    np.testing.assert_array_equal(decode_xyz(cloud([[1,2,3],[np.nan,1,1]])),[[1,2,3]])


@pytest.mark.parametrize('attr,value',[('row_step',13),('data',b'bad'),('width',2),
    ('is_bigendian',True),('fields',[]),('point_step',16)])
def test_bad_layout(attr,value):
    msg=cloud([[1,2,3]])
    setattr(msg,attr,value)
    with pytest.raises(ValueError):
        decode_xyz(msg)


def test_cells_and_out_of_bounds():
    points=decode_xyz(cloud([[0,0,1],[1e30,0,0],[0,0,3],[-1,-1,0]]))
    origin,ij=obstacle_indices(points,[0,0,0,1],[0,0,0],1,4)
    np.testing.assert_array_equal(origin,[-2,-2])
    np.testing.assert_array_equal(ij,[[2,2],[1,1]])


@pytest.mark.parametrize('q',[[0,0,0,0],[np.nan,0,0,1]])
def test_invalid_transform(q):
    with pytest.raises(ValueError):
        obstacle_indices(decode_xyz(cloud([])),q,[0,0,0],1,4)


def test_stream_detects_silence():
    assert stream_health([.5,1.5,2.5],[1,2,3],[1,2,3],0,3)['continuous_stream']
    assert not stream_health([.5,1.5,2.5],[1,2,3],[1,2,3],0,6)['continuous_stream']
    assert not stream_health([3,4,5],[1,2,3],[1,2,3],0,6)['continuous_stream']


def test_stream_detects_frozen_clock_and_replayed_stamps():
    assert not stream_health([.5,1.5],[1,2],[3,3],0,2)['continuous_stream']
    assert not stream_health([.5,1.5],[1,1],[3,4],0,2)['continuous_stream']
    assert not stream_health([],[],[],0,1)['continuous_stream']
