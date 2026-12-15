import pytest
from scripts.monitor_perception import summary
def test_summary():
    assert summary([10,20,30])['p50_ms']==20
    assert summary([])['p95_ms'] is None
    with pytest.raises(ValueError):summary([-1])
