# Hermes — Research report (working draft)
**Design, development and evaluation of an autonomous last-mile delivery robot using semantic segmentation, sensor fusion and ROS 2 navigation**

## Abstract
Hermes investigates how a compact semantic segmentation model can support sidewalk-oriented robot perception and navigation. The modular architecture integrates a differential-drive simulation, RGB-D and LiDAR observations, ROS 2 localization and Nav2, and an experimental semantic costmap. Verified work includes ROS package compilation, stationary Gazebo sensor integration, a pretrained urban segmentation baseline, a small real-image training pilot and PIDNet/ONNX execution. Autonomous navigation and larger-data experiments are subject to separate acceptance gates. This report does not assert a completed physical robot or final model accuracy.

## 1. Research motivation and objectives
Last-mile delivery in pedestrian environments requires a perception system capable of distinguishing walkable surfaces from traffic infrastructure and dynamic obstacles. Camera viewpoint, lighting, occlusion and computational constraints affect performance. We investigate (i) segmentation accuracy on pedestrian-view data, (ii) computational cost of CNN and Transformer models, and (iii) whether semantic obstacle evidence improves controlled navigation relative to geometry-only sensing. The null hypothesis for the navigation study is that semantic integration does not improve the prespecified mission success or intervention rate under matched scenarios. Final claims require independent test data and repeated trials.

## 2. System architecture and mathematical basis
For differential drive with wheel radius r and track b, body velocity v = r(omega_R + omega_L)/2 and yaw rate w = r(omega_R - omega_L)/b. Inverse kinematics are omega_L = (v - b*w/2)/r and omega_R = (v + b*w/2)/r. The nominal simulation uses r=0.12 m and b=0.5 m. These are geometric assumptions, not physical measurements.

An RGB image I of shape H x W x 3 is mapped by a segmentation network to class logits of shape C x H x W. Softmax gives per-pixel class probabilities and argmax gives class IDs; low-confidence runtime pixels become unknown (255). The threshold is uncalibrated. For aligned metric depth Z and calibrated intrinsics fx, fy, cx, cy, a pixel (u,v) is projected to ((u-cx)Z/fx, (v-cy)Z/fy, Z) in the camera optical frame. TF2 maps points to odom/map; obstacle evidence is rasterized. A semantic grid cannot infer safe traversability from a label alone. The C++ layer marks observed occupied cells and preserves geometry layers.

The local EKF combines odometry and IMU data. SLAM Toolbox or AMCL supplies map->odom, never both simultaneously. Outdoor GNSS requires a calibrated ENU heading and dual-filter configuration. The command chain is Nav2 -> velocity smoother -> Collision Monitor -> independent software gate -> simulator. Physical safety remains outside the validated scope.

## 3. Dataset methodology
Cityscapes supports pretraining but has no distinct crosswalk in its standard 19 classes. The Segments.ai sidewalk sample supports an initial exploratory evaluation. The full dataset is gated and requires approved access. WalkScapes (Chabros et al., 2026) provides 1503 real pedestrian-view images with author-defined train/validation/test splits. We preserve those splits and record pinned file hashes. The 128/32/32 subset is a resource-limited research experiment, not final evaluation. WalkScapes lacks separate labels for traffic lights and curbs; aggregate vehicle and obstacle classes are explicitly documented. Custom robot camera data must be collected with appropriate permissions, annotated and split by route/session. The test set remains frozen. Audit class support, exact duplicates and possible near duplicates.

## 4. Models and training
The candidate set comprises SegFormer-B0, LR-ASPP MobileNet, a ResNet-50-based DeepLabV3+ adaptation, and PIDNet-S with main-head-only training. Initialization differs (Cityscapes versus ImageNet versus random PIDNet), and must be reported rather than attributing all differences to architecture. Cross entropy plus optional Dice loss addresses overlap and imbalance. Training uses AdamW, horizontal flip and photometric augmentation, validation-based checkpoint selection and early stopping. The full local benchmark uses three seeds and matched resolution; GPU memory may require documented batch-size adjustments.

## 5. Evaluation methodology
For class i, IoU_i = TP_i/(TP_i+FP_i+FN_i), Dice_i = 2TP_i/(2TP_i+FP_i+FN_i), precision_i = TP_i/(TP_i+FP_i), recall_i = TP_i/(TP_i+FN_i). Report both mean over classes with nonzero union and mean over ground-truth-supported classes, support counts and undefined values. Pixel recall does not establish instance detection reliability. Report inference p50/p95 latency, throughput, memory and target-device power; separate inference-only timings from ROS end-to-end delay. For paired navigation trials, use identical routes and seeds, record action outcome, traveled distance, duration, independent collision evidence and interventions. Raw LiDAR range is not footprint clearance. Evaluate differences across repeated trials and independent sessions, not pixels as independent samples.

## 6. Verified preliminary results
The initial ROS build passed for both Python and C++ packages. Nine stationary Gazebo topic checks passed; no movement was established by that run. Pretrained SegFormer-B0 on ten labeled sidewalk images achieved exploratory mIoU 37.24%, with IoU 36.00% for sidewalk and 1.69% for person. The crosswalk class was not available in the pretrained model. On a distinct tiny 6/2/2 pilot at 128x256 and two epochs, SegFormer, LR-ASPP and DeepLabV3+ achieved 6.07%, 4.50% and 0.99% mIoU respectively. Two test images are insufficient for ranking models. These results cannot be compared directly with the ten-image baseline. The PIDNet synthetic ONNX test yielded maximum absolute logit difference 0.00046849 and 100% argmax agreement on one fixed input; this is numerical verification, not real-image accuracy.
The initial Nav2 trial failed (goal rejected, no motion) because AMCL expected an absent base_footprint frame. Diagnostics also showed multiple publishers on the requested command topic. Corrected frame and remap configuration is under test. The initial ROS perception smoke failed during topic discovery before model initialization; the retry explicitly waits for message types. The larger real-data training run subsequently completed, as documented below. See [verified evidence](../experiments/results/README.md) and GitHub Actions for source logs.

A subsequent controlled motion experiment (run 49516458355) recorded 0.36255 m odometry movement and passed all seven Boolean checks for command forwarding, watchdog, E-stop, reset and stationary stopping. SLAM and EKF messages were observed, but map_saver_cli failed to acquire the map within its timeout. The overall workflow failed; a bounded transient-local OccupancyGrid export is under test. These are simulated results, not physical braking measurements.

A first corrected geometry-only Nav2 experiment (run 49516063072, commit 60e3820) reached the requested pose, with action status SUCCEEDED, 1.86743 m odometry distance and 26.713 s wall duration. The minimum recorded LiDAR range was 1.90012 m; no collision count was measured. The run precedes the final stricter command-publisher validation and does not establish semantic navigation superiority.

The stricter geometry-only navigation workflow (49516606367) also passed the final command-publisher checks and achieved a goal with 1.72810 m travel and 9.55562 s wall duration. The matched WalkScapes pretrained baseline (49517031846) yielded 21.86% union mIoU and 29.14% ground-truth-supported mIoU on 32 images at 192x320. It is not the final robot-domain test. The complete confusion matrix is preserved with the results. 

The larger WalkScapes experiment trained three models for eight epochs (128/32/32 author-split images, 192x320, seed 42). Both run artifacts were downloaded and exact ordered test image/mask hashes matched. | Model | Union mIoU | GT-supported mIoU | Sidewalk IoU | Person IoU | Crosswalk IoU | p95 ms | FPS |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pretrained Cityscapes SegFormer | 21.86% | 29.14% | 19.72% | 14.15% | 0.00% | 66.15 | 15.75 |
| segformer | 41.39% | 59.79% | 82.23% | 45.84% | 71.92% | 68.42 | 15.09 |
| lraspp | 25.75% | 37.20% | 72.73% | 2.63% | 43.61% | 32.38 | 32.89 |
| deeplabv3plus | 60.68% | 60.68% | 79.64% | 38.71% | 86.61% | 136.70 | 7.66 |

The supported-class mIoU provides the common nine-class denominator. SegFormer improves sidewalk and crosswalk segmentation substantially compared with the pretrained baseline, but pedestrian IoU remains under 50%; this is not evidence of safe autonomous operation. The slight DeepLabV3+ advantage in supported-class mIoU is not statistically conclusive, and timing is CPU inference-only. All full confusion matrices are preserved in experiments/results, with limitations and source run links.

The corrected SLAM/EKF/motion workflow (49517875684) succeeded, including export of the actual OccupancyGrid. The observed map was 463 x 45 cells at 0.05 m resolution, with 6699 free, 164 occupied and 13972 unknown cells. All seven Boolean software safety checks passed and odometry distance was 0.35325 m. This is a simulated mapping test, not absolute map accuracy or physical robot validation. The ROS RGB-D workflow (49516458128) also passed the full ten-topic check using pretrained SegFormer inference on simulator RGB-D images. Real-image replay and fine-tuned deployment remain separate tests.

The additional PIDNet-S real-image run (49520149838) completed on the identical test manifest, achieving 24.15% supported-class mIoU, 61.66% sidewalk IoU, 0% person IoU and 20.83% crosswalk IoU. Its simplified main-head-only training from random initialization differs from the pretrained alternatives. The result is not suitable for safe deployment. All four pilot model reports are archived.

An archival consistency audit recomputed the support, IoU and supported-class mIoU of all five archived WalkScapes reports; each matched. Three original artifact test manifests independently produced the same SHA-256. The 1,903,534 valid labeled pixels must not be interpreted as independent scenes. The internal car category merges vehicles and trains; walls and animals are merged into obstacles. The official sidewalk annotation includes some stairs and curb cuts, so sidewalk classification is not sufficient for traversability. See the pinned upstream taxonomy and evidence audit.

## 7. Limitations and future acceptance
The robot is not physically built. Hardware dimensions, motor sizing, CAD, electrical architecture and firmware are provisional. No public-space autonomy, crosswalk authorization, physical calibration, embedded TensorRT timing or safety certification is established. The final thesis must report actual full-data and robot-domain results, including unsuccessful trials. A complete deployment requires selected hardware, independent emergency stop, measured braking and calibrated sensor transforms.

## References
1. Cordts et al., The Cityscapes Dataset for Semantic Urban Scene Understanding, CVPR 2016.
2. Neuhold et al., The Mapillary Vistas Dataset for Semantic Understanding of Street Scenes, ICCV 2017.
3. Xie et al., SegFormer: Simple and Efficient Design for Semantic Segmentation with Transformers, NeurIPS 2021.
4. Xu et al., PIDNet: A Real-time Semantic Segmentation Network Inspired by PID Controllers, CVPR 2023.
5. Chen et al., Encoder-Decoder with Atrous Separable Convolution for Semantic Image Segmentation, ECCV 2018.
6. Chabros et al., WalkScapes: A Pedestrian-View Urban Semantic Segmentation Dataset for Public-Space Monitoring and Autonomous Mobility, Applied Sciences 16(19), 9781, 2026. https://doi.org/10.3390/app16199781
7. ROS 2 Jazzy, Gazebo Harmonic and Nav2 technical documentation (see bibliography).
