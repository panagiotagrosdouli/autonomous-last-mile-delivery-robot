import pytest
from scripts.dashboard_state import Telemetry


def test_missing_stale_and_recovery():
    now = [0.0]
    t = Telemetry(clock=lambda: now[0])
    assert t.snapshot()['streams']['battery']['status'] == 'unavailable'
    t.update('battery', {'percentage': 0.8})
    assert t.snapshot()['streams']['battery']['value']['percentage'] == 0.8
    now[0] = 3.0
    assert t.snapshot()['streams']['battery']['status'] == 'stale'
    assert t.snapshot()['streams']['battery']['value'] is None
    t.update('battery', {'percentage': 0.7})
    assert t.snapshot()['streams']['battery']['status'] == 'live'


def test_frames_expire():
    now = [0.0]
    t = Telemetry(clock=lambda: now[0])
    t.update('rgb', frame=b'jpeg')
    assert t.frame('rgb') == b'jpeg'
    now[0] = 2.01
    assert t.frame('rgb') is None
    assert t.frame('missing') is None


def test_rates_and_bounded_history():
    now = [0.0]
    t = Telemetry(clock=lambda: now[0])
    for i in range(300):
        now[0] = i / 10
        t.update('scan')
    assert len(t.arrivals['scan']) == 256
    assert t.snapshot()['streams']['scan']['wall_hz'] == pytest.approx(10)


def test_invalid_inputs():
    with pytest.raises(ValueError):
        Telemetry(stale_after=0)
    t = Telemetry()
    with pytest.raises(ValueError):
        t.update('unknown')
    with pytest.raises(ValueError):
        t.update('battery', frame=b'x')
    with pytest.raises(ValueError):
        t.update('rgb', frame=b'x'*2_000_001)
