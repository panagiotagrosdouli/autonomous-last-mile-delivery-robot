# Hermes — Autonomous Last-Mile Delivery Robot

Research prototype for sidewalk delivery using ROS 2 Jazzy, Gazebo Harmonic, semantic segmentation and autonomous navigation.

**Status:** simulation-first research prototype; not validated for public-road operation. See the implementation status in docs/roadmap.md.

## Objectives
- Urban semantic segmentation (sidewalk, road, pedestrian, vehicle, traffic light, crosswalk and other classes).
- Benchmark accuracy, latency and resource usage.
- Integrate RGB-D and LiDAR perception with ROS 2, localization, mapping and navigation.
- Compare geometry-only navigation against semantic-aware navigation in controlled trials.

Target platform: Ubuntu 24.04 / ROS 2 Jazzy / Gazebo Harmonic. Physical robot dimensions and electronics are provisional. No real-world performance claims are made.
