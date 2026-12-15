import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot'))
from hermes_robot.mission_policy import State,battery_action,on_success
def test_battery_policy():
    assert battery_action(State.DELIVERING,.8,True,False)=='continue'
    assert battery_action(State.DELIVERING,.2,True,False)=='return'
    assert battery_action(State.RETURNING,.2,True,False)=='continue'
    assert battery_action(State.RETURNING,.1,True,False)=='stop'
    assert battery_action(State.DELIVERING,.8,False,False)=='stop'
    assert battery_action(State.DELIVERING,.8,True,True)=='stop'
def test_handoff():
    assert on_success(State.DELIVERING)==State.WAIT_HANDOFF
    assert on_success(State.RETURNING)==State.COMPLETE
