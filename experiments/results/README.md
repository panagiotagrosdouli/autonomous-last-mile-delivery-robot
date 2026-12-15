# Verified exploratory results
[Baseline run 49513480849](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49513480849) completed on 2026-12-15. SegFormer-B0 pretrained on Cityscapes, no fine-tuning, 10 labeled sidewalk images, CPU. mIoU 37.24%. Crosswalk and curb are unavailable in pretrained taxonomy. This small sample is not an independent robot-domain test; no safety claim. Full metrics and confusion matrix are in workflow artifact. The synthetic training smoke [run 49513480931](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49513480931) successfully executed training, evaluation and visualization, but synthetic accuracy is not research evidence.

## Tiny real-image model comparison — verified
[Run 49514275872](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49514275872) passed. 6/2/2 train/validation/evaluation images, 2 epochs, 128x256 CPU. Results transcribed from logs; complete JSON metrics are in the run artifact.

| Model | mIoU | p95 inference ms | FPS |
|---|---:|---:|---:|
| SegFormer-B0 | 6.07% | 29.27 | 35.24 |
| LR-ASPP | 4.50% | 15.68 | 68.24 |
| DeepLabV3+ | 0.99% | 69.12 | 14.50 |

Not a representative accuracy or embedded-performance benchmark; only two evaluation images, short training, different initialization, no route metadata. Do not rank models or compare with the 10-image, original-size pretrained baseline.

## Gazebo stationary sensor integration — verified
[Run 49513593219](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49513593219) completed on 2026-12-15. Both ROS packages compiled and messages received on /clock, /scan, /odom, /camera/image, /camera/depth_image, /camera/camera_info, /imu/data, /gps/fix, /cmd_vel. No movement or GUI test in this run. Separate Nav2 and ROS perception workflows are pending verification.


## PIDNet and ONNX execution
[Run 49516256986](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516256986) passed synthetic PIDNet training, evaluation, ONNX export and ONNX Runtime numerical agreement. Maximum logit absolute error 0.00046849, pixel argmax agreement 100% on one synthetic input. CPU latency at 64x128 is not target hardware FPS. See pidnet_onnx_smoke.json. No real-image PIDNet accuracy established.

## Motion, software safety, SLAM and EKF — partial pass
[Run 49516458355](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516458355) received a SLAM map and filtered odometry, measured 0.36255 m of movement, and passed all seven Boolean motion/watchdog/E-stop checks. The overall workflow failed at the final map_saver_cli subscription timeout. See motion_safety.json. The replacement exporter reads actual SLAM OccupancyGrid messages with transient-local QoS and writes PGM/YAML plus cell statistics. Retry required; no physical safety claim or claim of map accuracy.

## First successful controlled Nav2 goal
[Run 49516063072](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516063072) passed on commit 60e3820. The NavigateToPose action returned status 4 (SUCCEEDED), traveled distance 1.867433 m, duration 26.713145 wall seconds, minimum recorded raw LiDAR range 1.900116 m. Collision count was not measured. This is a geometry-only single simulation mission; the newer strict command-chain configuration must independently pass before being considered validated. Not a semantic ablation or proof of general navigation reliability.

## Strict command-chain geometry Nav2 trial
[Run 49516606367](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516606367) passed on ee917108 including the checks for safety as sole /cmd_vel publisher and Collision Monitor as sole /cmd_vel_requested publisher, followed by goal status SUCCEEDED. Odometry distance 1.72810 m, wall duration 9.55562 s. No measured collision count. This is the more recent validated geometry-only configuration; no semantic comparison or physical safety certification yet.

## Matched WalkScapes baseline
[Run 49517031846](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49517031846) passed on 32 author test images at 192x320, CPU. mIoU 21.86% over classes with nonzero union; 29.14% on ground-truth-supported classes. Sidewalk IoU 19.72%, person 14.15%, crosswalk 0% (not represented as a separate Cityscapes class). The full observed confusion matrix, support and precision/recall are stored in walkscapes_matched_baseline.json. Traffic lights, curbs, bicycles and buildings lack separate ground-truth support in this mapped dataset. Verify exact test manifests before comparing fine-tuned results.

## Completed larger real-image experiment
[Matched WalkScapes comparison](walkscapes_comparison.md) contains the actual 128/32/32 experiment and three trained-model reports. Both run artifacts have exactly matching test manifests. Supported-class mIoU: baseline 29.14%, SegFormer 59.79%, LR-ASPP 37.20%, DeepLabV3+ 60.68%. These are preliminary single-seed results, not final robot-domain validation.

## Local exact-source tests: provenance and map encoding
Seven pure Python tests passed (7/7), using byte-identical copies of the five files from commit 2f4b1d7, verified against their Git blob hashes. See [local_provenance_map_tests.json](local_provenance_map_tests.json) for file identities and test scope. This verifies hash-change detection, repeated-seed summary/rejection checks, occupancy-grid orientation, invalid data rejection and preservation of unknown occupancy. No live ROS map export or new training run is established by these tests.

PIDNet real-image run 49518604166 failed at dataset tree acquisition (HTTP 403 rate limit exceeded), before training. The subsequent workflow passes the standard read-only GitHub Actions token to the API request; no model result is inferred from this failure.

## Acquisition regression tests
Six new acquisition regression cases passed locally, plus the previous seven map and provenance cases (13/13 in one run). HTTP calls were mocked, so this validates error handling, token routing, retry behavior and blob-integrity checking, not live API access. See [local_acquisition_tests.json](local_acquisition_tests.json).

## Verified ROS 2 RGB-D perception integration
[Run 49516458128](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49516458128) passed: two ROS packages built, pretrained model loaded and ten clock, camera and perception topics received messages. See [ros_rgbd_integration.json](ros_rgbd_integration.json). Sensor images are from Gazebo, not a physical robot. Fine-tuned checkpoint integration and real-image ROS replay remain separate tests.

## Successful full SLAM/EKF/motion integration retry
[Run 49517875684](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49517875684) passed, including actual map export. Odometry travel 0.35325 m, all seven Boolean safety checks passed, observed map 463 x 45 cells at 0.05 m resolution (6699 free, 164 occupied, 13972 unknown). See [slam_ekf_motion_verified.json](slam_ekf_motion_verified.json). Original map files and logs are in the [run artifact](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49517875684/artifacts/16869805322). This corrects the earlier map-export failure; no claim of real sensor or absolute mapping accuracy.

The original observed SLAM map artifact was additionally inspected offline: its legacy gray value 205 would decode as free at threshold 0.25. A cell-preserving corrected PNG/YAML derivative and source hashes are archived in [maps](maps/README.md). Decoded cell counts were verified locally; no new map-server runtime test claimed.

## PIDNet real-image training completed
[Run 49520149838](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49520149838) passed: 128/32/32 real WalkScapes images, 8 epochs, seed 42, 192x320, from scratch. Matched manifest verified against both previous artifacts. Supported-class mIoU 24.15%, sidewalk IoU 61.66%, person IoU 0%, crosswalk IoU 20.83%, inference p95 38.62 ms, 27.29 FPS on CPU. [Full report](walkscapes_pidnet.json). This is a simplified training baseline and unsuitable for safety decisions.

## Independent arithmetic and artifact audit
[walkscapes_evidence_audit.json](walkscapes_evidence_audit.json) records the verified repository blob IDs, recomputed supported-class mIoU and identical original test-manifest SHA-256 from the three downloaded workflow ZIPs. All five reports agree with their archived confusion matrices for support, per-class IoU and supported-class mean IoU (floating point tolerance 1e-10). Each contains 1,903,534 valid labeled pixels across nine supported classes; these pixels are not independent statistical samples. This is a consistency audit, not a new inference experiment. The reproducible audit script also checks Dice, precision, recall and union mIoU. See [taxonomy caveats](../../docs/walkscapes.md).

## Full dataset and mission failure diagnoses
[Full dataset run 49521900142](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49521900142) failed before training because the original downloader selected only PNG files. The pinned upstream Git tree has train 335 PNG + 537 JPG + 185 JPEG = 1057; val 66 + 115 + 43 = 224; test 71 + 122 + 29 = 222. The new --formats all option includes all three formats and validates matching masks; legacy PNG remains default for exact pilot reproduction. [Mission run 49519407761](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49519407761) failed when the MissionTrial constructor attempted assignment to the read-only ROS Node.clients property. Renamed to mission_clients; retry needed. Neither failed run establishes a performance result.

## Physical robot recording successfully audited in ROS 2
[Run 49521799720](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49521799720): 1.423 GB official archive downloaded and checksum verified; 207345 actual sensor records read across seven sensor topics, no recorded timestamp regressions, approximately 864 seconds of IMU and Ouster image measurements. GNSS coverage only 19 seconds. The actual recording has no conventional RGB or decoded point cloud. [Full source and measured counts](hunter_ugv_real_sensor_audit.json). No physical Hermes experiment or fusion accuracy claimed.

## Semantic-aware navigation failure
[Run 49521900082](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49521900082) loaded the semantic layer and received sensor messages, but Nav2 repeatedly reported costmap update timeouts; travel was effectively zero over the 120-second goal deadline. [Full failed-trial evidence](semantic_navigation_timeout.json). The retry uses a 192x320 pretrained baseline (not the final trained checkpoint), reports actual grid message ages and logs costmap freshness transitions. The 0.5 s semantic timeout and independent safety gate remain unchanged. The cause of the timeout is not yet isolated; reduced inference resolution is an experimental intervention, not an established fix.

## Partial trained checkpoint integration evidence
[Run 49520984558](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49520984558) completed real-image training and offline evaluation (supported-class mIoU 59.7883%, person IoU 45.8449%, p95 CPU inference 74.0694 ms). ONNX synthetic fixed-input max absolute difference 1.81198e-5 and argmax agreement 100%. The ROS process loaded the actual checkpoint, but no matching mask was received for the first replay photograph; the live Gazebo step was not reached. [Complete partial evidence](trained_checkpoint_partial_ros.json). The retry adds bounded transport-only retransmission, explicit failure evidence, and separate numerical agreement on eight deterministically chosen real test inputs. Neither the new retry nor live fine-tuned ROS pipeline is yet verified.

[Extended archived metrics](walkscapes_extended_metrics.json) recomputes pixel accuracy and mean class recall from the same five real-image confusion matrices. These are not new experiments. Future per-image reports support paired exploratory bootstrap; no CI is inferred from old pooled pixel counts.
