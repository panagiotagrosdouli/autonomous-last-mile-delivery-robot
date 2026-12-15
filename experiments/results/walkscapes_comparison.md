# WalkScapes matched real-data experiment — verified 2026-12-15

Sources: [training run 49515491727](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49515491727) and [baseline run 49517031846](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49517031846). Both passed. Training used 128 train / 32 validation / 32 test author-split images, 8 epochs, seed 42, 192x320, CPU; baseline evaluated the same 32 test images at the same resolution. The downloaded data_manifest.json artifacts were compared: the ordered test entries (image and mask paths and Git blob hashes) are identical, revision 938f6ab86028e51a66cc4196a432c055e1fb981c. Canonical SHA-256 of the test-entry list (Python json.dumps(sort_keys=True,separators=(',',':')) encoded UTF-8): 4b50b8ff29fd39236aa4d6b8acab3bdf99ec64a0b39c15225c26ab4170eb7097. The full reports below were extracted from actual successful workflow logs, and the headline metrics checked against downloaded JSON artifacts.

| Model | Union mIoU | GT-supported mIoU | Sidewalk IoU | Person IoU | Crosswalk IoU | p95 ms | FPS |
|---|---:|---:|---:|---:|---:|---:|---:|
| Pretrained Cityscapes SegFormer | 21.86% | 29.14% | 19.72% | 14.15% | 0.00% | 66.15 | 15.75 |
| segformer | 41.39% | 59.79% | 82.23% | 45.84% | 71.92% | 68.42 | 15.09 |
| lraspp | 25.75% | 37.20% | 72.73% | 2.63% | 43.61% | 32.38 | 32.89 |
| deeplabv3plus | 60.68% | 60.68% | 79.64% | 38.71% | 86.61% | 136.70 | 7.66 |
| PIDNet-S (scratch) | 16.72% | 24.15% | 61.66% | 0.00% | 20.83% | 38.62 | 27.29 |

The principal accuracy comparison is mIoU over the same nine GT-supported classes; union mIoU includes predicted classes with no GT and therefore varies in denominator. SegFormer improved sidewalk IoU by 62.51 percentage points, crosswalk by 71.92 points, and supported-class mIoU by 30.65 points. DeepLabV3+ has slightly higher supported-class mIoU on this subset; SegFormer has lower inference latency in the recorded CPU runs and higher person/sidewalk IoU. LR-ASPP has the fastest recorded inference but low person IoU. These are exploratory tradeoffs, not a statistically established winner. CPU runner hardware may differ between workflows; FPS is inference-only and not comparable to target-device ROS latency. Initializations differ. Four project classes (traffic_light, curb, bicycle, building) have no separate GT support; no claims about those classes. One seed, modest data, no independent robot-camera test and no safety conclusion. Do not select thresholds on the test set. Preserve these results and perform independent multi-seed validation before deployment.

No raw images, masks or trained weights are redistributed. Reproduce weights locally using the pinned data acquisition and training commands under the noncommercial research license.

## Figures
![Supported-class mIoU](figures/walkscapes_miou.svg)

![CPU inference latency p95](figures/walkscapes_latency.svg)

Figures are derived directly from the archived metrics JSON, not generated estimates. PIDNet real-image run 49520149838 completed successfully. The downloaded artifact's ordered test image/mask manifest was checked against both previous artifacts; all three canonical SHA-256 values match. PIDNet was trained from random initialization with simplified main-head-only training; the 8-epoch result is not a full reproduction of the published PIDNet method. Its zero person IoU is a serious limitation, not evidence that the architecture is intrinsically inferior.

## PIDNet completed
| PIDNet-S (scratch) | 16.72% | 24.15% | 61.66% | 0.00% | 20.83% | 38.62 | 27.29 |
Source: [run 49520149838](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49520149838), [full JSON](walkscapes_pidnet.json). All four fine-tuned architectures now have observed real-image pilot metrics. Test manifests were verified from downloaded artifacts. No weights or raw images redistributed.
