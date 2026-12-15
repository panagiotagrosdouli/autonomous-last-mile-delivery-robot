import sys
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot'))
from hermes_robot.traffic_core import classify
def test_colors():
    rgb=np.zeros((20,20,3),np.uint8); rgb[2:10,2:10,0]=255
    assert classify(rgb)=='red'
    rgb[2:10,2:10,1]=255;rgb[2:10,2:10,0]=0
    assert classify(rgb)=='green'
    assert classify(np.zeros((20,20,3),np.uint8))=='unknown'
