# Capture, traffic signal state and persistent map
Capture: ros2 run hermes_robot capture --ros-args -p output:=/absolute/private/data -p session:=route01 -p interval_s:=1.0 . Images and capture manifest are saved; fill mask paths after CVAT annotation, retain image session labels. Capture only with appropriate permission. Never commit identifiable raw footage.

Traffic: run detection and ros2 run hermes_robot traffic_state. The RGB heuristic estimates red/amber/green/unknown only from matching detected image crops. It is not a pedestrian-signal classifier, has no validated accuracy, and never authorizes crossing.

Persistent map: after SLAM or AMCL is stable, ros2 launch hermes_robot persistent_mapping.launch.py . Static-class projections in map frame are accumulated after three observations; dynamic classes are excluded. This research visualization is a bounded occupancy overlay, not a fully probabilistic semantic SLAM system. It cannot clear moved objects and is susceptible to localization drift. Reset on map changes using /perception/reset_persistent_map Trigger. Never use as sole navigation or clearance source.
