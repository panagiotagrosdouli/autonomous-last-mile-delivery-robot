# Semantic stream validation (simulation)

The rolling grid accepts only the compact little-endian XYZ FLOAT32 contract emitted by semantic_points. Malformed layouts, absent source frames/timestamps and invalid transforms are rejected; valid empty observations stay unknown. Grid indexing filters points before integer conversion.

The semantic-navigation preflight now measures silence including the beginning and end of the observation, requires advancing source stamps and ROS time, and rejects wall gaps over 2 seconds by default. This is an experimental preflight threshold, configurable via --max-wall-gap; the costmap's existing 0.5 s simulation-time freshness criterion is unchanged. The added preflight is not a continuous runtime safety guarantee.

Pure Python regression checks: python -m pytest -q tests/test_semantic_stream.py tests/test_semantic_grid_preflight.py

Runtime validation is pending. No new navigation or physical safety success is claimed.
