import numpy as np
import pytest
from evaluation.localization import errors
from training.labels import CITYSCAPES_EXTENDED, CITYSCAPES, to_legacy


def test_se2():
    a = [[0, 0, 0, np.pi/2, 0, 0, 0], [1, 0, 1, np.pi/2, 1, 0, 0]]
    r = errors(a)
    assert r['step_rpe_rmse_m'] == pytest.approx(0)
    assert r['ate_rmse_m'] == pytest.approx(1)
    assert r['drift_m'] == pytest.approx(np.sqrt(2))
    a[1][3] += 2*np.pi
    assert errors(a)['step_yaw_rmse_rad'] == pytest.approx(0)
    with pytest.raises(ValueError):
        errors(a[::-1])


def test_legacy_projection():
    assert to_legacy([*CITYSCAPES_EXTENDED.values(),255]).tolist()==[*CITYSCAPES.values(),255]
    with pytest.raises(ValueError):
        to_legacy([16])
