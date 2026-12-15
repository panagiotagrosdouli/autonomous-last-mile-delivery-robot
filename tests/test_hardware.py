from hardware.design import size
def test_sizing():
    result=size(25,8,.5,.3,.12,.03,.7,2,24,35,1.5)
    assert result['wheel_torque_Nm_per_drive']>0
    assert result['estimated_battery_Wh']>result['estimated_electrical_W']


def test_load_shift():
    from hardware.stability import margin
    center = margin(5,(0,0,.46))
    offset = margin(5,(.15,.10,.46))
    assert 0 < offset['estimated_min_margin_m'] < center['estimated_min_margin_m']
    assert margin(5,(0,0,.46),slope_deg=60)['estimated_min_margin_m'] < 0
