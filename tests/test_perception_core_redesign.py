import sys
from pathlib import Path
import numpy as np
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot'))
from hermes_robot.perception_core import fresh,pair_stamp,project


def test_freshness_before_and_after_inference():
    assert fresh(1_000_000_000,1_499_000_000,.5)
    assert not fresh(1_000_000_000,1_501_000_000,.5)
    assert not fresh(1_000_000_000,999_000_000,.5)
    assert not fresh(0,0,.5)
    assert not fresh(1,2,float('nan'))


def test_pair_age_cannot_be_refreshed_by_depth():
    assert pair_stamp(1_000_000_000,1_020_000_000)==1_000_000_000
    with pytest.raises(ValueError):pair_stamp(1_000_000_000,1_040_000_000)
    with pytest.raises(ValueError):pair_stamp(0,1)


def test_projection_and_invalid_depth():
    labels=np.array([[2,2,1],[2,2,2]])
    z=np.array([[1.,2.,3.],[np.nan,0.,9.]])
    xyz=project(labels,z,(2.,2.,0.,0.),[2],stride=1)
    np.testing.assert_allclose(xyz,[[0,0,1],[1,0,2]])
    assert xyz.dtype==np.dtype('<f4')


def test_invalid_geometry_and_empty_observation():
    with pytest.raises(ValueError):project(np.zeros((2,2)),np.zeros((1,2)),(1,1,0,0),[2])
    with pytest.raises(ValueError):project(np.zeros((2,2)),np.zeros((2,2)),(0,1,0,0),[2])
    assert project(np.zeros((2,2)),np.ones((2,2)),(1,1,0,0),[2]).shape==(0,3)
