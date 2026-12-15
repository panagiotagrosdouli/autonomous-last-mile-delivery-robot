import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / 'ros2_ws/src/hermes_robot/urdf'

def test_lowres_profile_changes_only_camera_dimensions():
    full=ET.parse(ROOT/'hermes.urdf').getroot()
    low=ET.parse(ROOT/'hermes_ci_rgbd.urdf').getroot()
    query=".//sensor[@name='rgbd']/camera/image"
    assert (full.find(query+'/width').text,full.find(query+'/height').text)==('640','480')
    assert (low.find(query+'/width').text,low.find(query+'/height').text)==('320','240')
    low.find(query+'/width').text='640'
    low.find(query+'/height').text='480'
    assert ET.tostring(full)==ET.tostring(low)
