"""Pure differential-drive kinematics and conservative software velocity gate."""
import math

def wheel_rates(v,w,radius=.12,track=.5):
    if not all(map(math.isfinite,(v,w,radius,track))) or radius<=0 or track<=0: raise ValueError('Invalid kinematics')
    return (v-w*track/2)/radius,(v+w*track/2)/radius

def body_velocity(left,right,radius=.12,track=.5):
    if not all(map(math.isfinite,(left,right,radius,track))) or radius<=0 or track<=0: raise ValueError('Invalid kinematics')
    return radius*(left+right)/2,radius*(right-left)/track

def gate(command,distance,fresh,stopped,max_speed=.25,clearance=.65):
    v,w=command
    if stopped or not fresh or not all(map(math.isfinite,(distance,v,w))) or distance<clearance: return 0.,0.
    return max(0.,min(max_speed,v)),max(-.5,min(.5,w))
