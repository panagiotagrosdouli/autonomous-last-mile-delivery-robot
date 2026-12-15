import pytest
from scripts.audit_rosbag import timing
from scripts.replay_bag_sensors import select_topics
def test_timing():
    assert timing(11,0,1000000000,0)['mean_recorded_hz']==10
    assert timing(1,1,1,0)['mean_recorded_hz'] is None
def test_sensor_allowlist():
    types={'/scan':'sensor_msgs/msg/LaserScan','/cmd_vel':'geometry_msgs/msg/Twist','/motor/image':'sensor_msgs/msg/Image'}
    assert select_topics(types,['/scan'])==['/scan']
    with pytest.raises(ValueError):select_topics(types,['/cmd_vel'])
    with pytest.raises(ValueError):select_topics(types,['/motor/image'])
    with pytest.raises(ValueError):select_topics(types,['/scan','/scan'])


def test_header_delays():
    from scripts.hunter_headers import timing as headers
    stats = headers([10,20,20,19,30],[11,21,31])
    assert stats['duplicates']==stats['regressions']==1
    assert stats['nearest_mti_p95_ms']==pytest.approx(1.8e-6)
    with pytest.raises(ValueError):
        headers([1],[])
