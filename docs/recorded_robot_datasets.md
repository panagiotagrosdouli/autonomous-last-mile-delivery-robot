# Recorded real-robot sensor datasets (not yet executed)
These sources supplement the labeled RGB segmentation experiments; their raw data are not republished here.

- ARCO, Service Robotics Lab, Pablo de Olavide University: https://robotics.upo.es/datasets/ArcoDataset/main.html . Outdoor/partially covered trajectories, recorded ROS 2 LiDAR point clouds, radar, IMU and sensor transforms. CC BY-NC-SA 3.0; cite the authors and their ARS 548 RDI driver paper. The LiDAR-derived reference trajectory is not independent absolute ground truth. Download a trajectory from the official site after reviewing terms.
- ACME, multi-cultural social navigation dataset: https://raoshashank.github.io/acme-socnav-dataset/ ; official tools https://github.com/social-navigation-group/sbpd-dataset-pipeline ; data https://huggingface.co/datasets/acmesocnavdataset/ACME-dataset . ROS 2 Humble sqlite bags from multiple real robot platforms, including suitcase robots and Scout Mini. Modalities vary by trajectory; anonymization outputs are not necessarily human-verified semantic ground truth. Review dataset-specific license/access terms. Select a single authorized sequence instead of downloading the entire terabyte-scale collection.
- Larcher et al., Data in Brief 67 (2026), 112977, https://doi.org/10.1016/j.dib.2026.112977 ; data https://doi.org/10.5281/zenodo.20044662 . Controlled indoor ground robot, two RGB-D cameras, planar LiDAR and motion capture reference. Relevant to future person-tracking tests, not outdoor delivery-route evidence.

With ROS 2 Jazzy sourced, inspect an extracted authorized bag:
```bash
ros2 bag info /private/sequence
python3 -m scripts.audit_rosbag --bag /private/sequence --storage sqlite3 --out results/recorded_sensor_audit.json
```
For MCAP use --storage mcap and install the ROS 2 MCAP storage plugin. The audit counts actual serialized sensor records, duration and timestamp regressions. It does not publish or decode raw sensor measurements. The original source, sequence ID, checksum, license, calibration, recorded clock and type compatibility must be recorded before use. To replay only an explicitly chosen sensor topic (replace /scan with the exact recorded name), on a separate local-only ROS domain with no physical robot drivers:
```bash
export ROS_DOMAIN_ID=76 ROS_LOCALHOST_ONLY=1
python3 -m scripts.replay_bag_sensors --bag /private/sequence --topic /scan --isolated-research-only
```
The replay is restricted to standard sensor/odometry types and excludes control names; no arbitrary recorded actuator commands. It does not remap frames or fabricate calibration. ROS 2 Humble to Jazzy compatibility must be checked for each bag, especially custom message definitions. Use original calibrated transforms only after review. A recorded trajectory is an open-loop sensor replay, not closed-loop autonomy of Hermes. Actual bag download and execution remain pending.

## Executable real-data acquisition and audit
Anaya Palacios, F.; Galindo, C.; González-Jiménez, J. (2025), Mobile Robot Dataset with Ouster OS1-32 LiDAR at the University of Málaga, https://doi.org/10.5281/zenodo.15301791 , CC BY 4.0. Recorded on a Hunter 2.0 UGV over approximately 1 km. The main 1.4 GB archive contains a ROS 2 bag with RGB, IMU and GPS where available. Raw decoded 3D point clouds are absent and need reconstruction from original packets and metadata using the official Ouster tools; the present audit does not claim that reconstruction. The new real-robot-bag workflow fetches the official archive, verifies its published MD5 (1146236382cc736cfc8f66ef8bec3c91), records SHA-256, bounds archive extraction and reads actual sensor records in ROS 2 Jazzy. Only provenance and aggregate metadata are uploaded. No raw photos, bag, sensor traces or weights are uploaded; no commands or playback. Runtime and network access remain to be verified via Actions. This is a separate real UGV, not Hermes.
