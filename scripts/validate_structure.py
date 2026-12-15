from pathlib import Path
import xml.etree.ElementTree as ET
import yaml
root=Path(__file__).resolve().parents[1]/'ros2_ws/src/hermes_robot'
for path in [root/'package.xml',root/'urdf/hermes.urdf',root/'worlds/urban.sdf']:
    ET.parse(path)
robot=ET.parse(root/'urdf/hermes.urdf').getroot()
links={e.attrib['name'] for e in robot.findall('link')}
children=set()
for j in robot.findall('joint'):
    parent=j.find('parent').attrib['link']; child=j.find('child').attrib['link']
    assert parent in links and child in links and child not in children
    children.add(child)
assert links-children=={'base_link'}
bridges=yaml.safe_load((root/'config/bridge.yaml').read_text())
assert len({b['ros_topic_name'] for b in bridges})==len(bridges)
assert next(b for b in bridges if b['ros_topic_name']=='/cmd_vel')['direction']=='ROS_TO_GZ'
print('XML structure, URDF tree and bridge direction checks passed (not runtime validation)')
