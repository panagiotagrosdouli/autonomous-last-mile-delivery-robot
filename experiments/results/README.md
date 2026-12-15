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
