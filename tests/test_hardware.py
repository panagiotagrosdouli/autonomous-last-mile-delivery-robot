from hardware.design import size
def test_sizing():
    result=size(25,8,.5,.3,.12,.03,.7,2,24,35,1.5)
    assert result['wheel_torque_Nm_per_drive']>0
    assert result['estimated_battery_Wh']>result['estimated_electrical_W']
