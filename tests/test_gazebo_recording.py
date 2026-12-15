import pytest
from scripts.validate_gazebo_recording import EXPECTED,validate
def fixture():
    audit={'sensors':{k:{'type':v,'messages':3,'duration_s':1.,'timestamp_regressions':0} for k,v in EXPECTED.items()},'all_topics':{**EXPECTED,'/tf':'tf2_msgs/msg/TFMessage'}}
    motion={'motion_distance_m':.1,**{k:True for k in ('motion_forwarded','watchdog_zero','estop_zero','estop_latched','reset_zero','reset_accepts_new_command','stationary_after_stop')}}
    return audit,motion
def test_valid():
    validate(*fixture())
def test_missing_camera():
    a,m=fixture();del a['sensors']['/camera/image']
    with pytest.raises(ValueError):validate(a,m)
def test_no_control_records():
    a,m=fixture();a['all_topics']['/cmd_vel']='geometry_msgs/msg/Twist'
    with pytest.raises(ValueError):validate(a,m)
