import sys
from pathlib import Path
import pytest
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot'))
from hermes_robot.control_core import wheel_rates,body_velocity,gate
def test_inverse():
    assert body_velocity(*wheel_rates(.2,.3))==pytest.approx((.2,.3))
@pytest.mark.parametrize('distance,fresh,stopped',[(.2,True,False),(1.,False,False),(1.,True,True),(float('nan'),True,False)])
def test_stop(distance,fresh,stopped):
    assert gate((.2,.3),distance,fresh,stopped)==(0.,0.)
def test_limits():
    assert gate((1.,2.),2.,True,False)==(.25,.5)
    assert gate((-1.,0.),2.,True,False)==(0.,0.)
