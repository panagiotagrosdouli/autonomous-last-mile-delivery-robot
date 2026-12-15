# Verified trained-model ROS and Gazebo integration

[Successful run](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49526390329) · [original artifact](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49526390329/artifacts/16874296609) · [archived raw reports](../experiments/results/trained_model_ros_verified_49526390329.json).

One SegFormer seed 42, 128/32/32 real WalkScapes training/validation/test images, 8 epochs. Identical test content hash for offline and ROS replay; identical checkpoint hash for offline and ONNX. Real ONNX check on 8 test images gave 100% argmax agreement, max absolute output difference 0.000049591064453125. This is numerical equivalence, not 100% semantic accuracy.

| Metric | Offline | ROS replay |
|---|---:|---:|
| GT-supported mIoU | 59.79% | 48.29% |
| Person IoU | 45.84% | 10.55% |
| Person recall | 48.55% | 10.55% |

ROS replay coverage 83.87%, 1019090 abstentions including 19450 of 21981 labeled person pixels. Successful-attempt p95 83.32 ms; full roundtrip p95 4584.55 ms with 2 retries. Do not report only the successful-attempt latency. Offline scores use resized GT at network input resolution; ROS uses source derivative resolution and confidence cutoff 0.5. Thus the difference is not a controlled threshold ablation. The test data must not be used to select a new threshold.

Live Gazebo checked six perception outputs (/perception/mask, /perception/confidence, /perception/latency, /perception/overlay, /perception/obstacles, /perception/semantic_grid). This verifies topic delivery, not calibrated accuracy, continuous semantic freshness, Nav2 motion, or mission completion. Physical construction is outside the active scope. Reports extracted from job logs; original ZIP not independently downloaded in this audit.
