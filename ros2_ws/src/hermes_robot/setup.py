import os
from setuptools import setup
from glob import glob
package_name = 'hermes_robot'
setup(name=package_name, version='0.1.0', packages=[package_name],
      data_files=[('share/ament_index/resource_index/packages',['resource/'+package_name]),
                  ('share/'+package_name,['package.xml']),
                  *[('share/'+package_name+'/'+d, [f for f in glob(d+'/*') if os.path.isfile(f)]) for d in ['launch','urdf','worlds','worlds/textures','config']]],
      install_requires=['setuptools'], zip_safe=True,
      entry_points={'console_scripts': [
          'safety = hermes_robot.safety:main',
          'segmentation = hermes_robot.segmentation:main',
          'semantic_points = hermes_robot.semantic_points:main',
          'mission = hermes_robot.mission:main',
          'detection = hermes_robot.detection:main',
          'traversability = hermes_robot.traversability:main',
          'overlay = hermes_robot.overlay:main',
          'semantic_grid = hermes_robot.semantic_grid:main',
          'persistent_map = hermes_robot.persistent_map:main',
          'traffic_state = hermes_robot.traffic_state:main',
          'capture = hermes_robot.capture:main',
          'serial_bench = hermes_robot.serial_bench:main',
          'mission_supervisor = hermes_robot.mission_supervisor:main',
          'sim_battery = hermes_robot.sim_battery:main']})
