"""Pure mission state decisions, no actuator access."""
from enum import Enum
import math
class State(str,Enum):
    IDLE='idle'
    DELIVERING='delivering'
    WAIT_HANDOFF='wait_handoff'
    RETURNING='returning'
    COMPLETE='complete'
    STOPPED='stopped'
def battery_action(state,battery,fresh,estop):
    if estop or not fresh or not math.isfinite(battery) or not .15<battery<=1: return 'stop'
    if battery<=.25 and state in (State.DELIVERING,State.WAIT_HANDOFF):return 'return'
    return 'continue'
def on_success(state):
    if state==State.DELIVERING:return State.WAIT_HANDOFF
    if state==State.RETURNING:return State.COMPLETE
    raise ValueError('Unexpected navigation result')
