import pytest
from hardware.drive_screen import screen

def test_nominal():
    r=screen()
    assert r['acceleration_design_torque_Nm_per_wheel']==pytest.approx(4.40262902936)
    assert r['wheel_speed_rpm']==pytest.approx(39.78873577)
    assert screen(grade=0,rolling=0,accel=0)['steady_estimated_electrical_W']==pytest.approx(35)
    assert screen(mass=30)['nominal_pack_Wh']>r['nominal_pack_Wh']
    assert screen(usable=.5)['nominal_pack_Wh']>r['nominal_pack_Wh']

@pytest.mark.parametrize('kw',[{'mass':float('nan')},{'efficiency':0},{'grade':90},{'margin':.9},{'usable':1.1}])
def test_bad_input(kw):
    with pytest.raises(ValueError):
        screen(**kw)
