# Simulation validation
The headless workflow starts Gazebo server with software rendering, checks all stationary sensor topics, and uploads logs. EGL/renderer compatibility on hosted runners is not guaranteed. Missing data fail the test. This is separate from build checks.
For local GUI use the normal launch. Generate a static ground-truth map using python -m scripts.world_map --out /tmp/urban; this is a simulation convenience, not SLAM output. Unknown cells outside the modeled sidewalk are not free. Start Nav2 with the map and set initial pose near (0,2,0). Never run SLAM and AMCL together.
