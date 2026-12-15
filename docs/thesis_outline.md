# Thesis outline
Title: Design, Development and Evaluation of an Autonomous Last-Mile Delivery Robot Using Semantic Segmentation, Sensor Fusion and ROS 2 Navigation.

1. Introduction: last-mile delivery constraints, research questions, scope and ethical/safety limitations.
2. Related work: mobile robotics, ROS 2, semantic segmentation (CNN vs Transformers), datasets, embedded inference, SLAM and semantic navigation.
3. System design: hardware assumptions, differential-drive kinematics, sensors, ROS graph, TF, calibration, watchdog and safety architecture.
4. Methodology: label ontology, source license, data collection, annotation QA, route-level split, data leakage audit, pretraining/fine-tuning, loss functions, resolution, seeds and model selection.
5. Integration: semantic segmentation ROS node, RGB-D projection, costmap, EKF, navigation and controlled test scenarios.
6. Experiments: per-class IoU, mIoU, Dice, precision/recall, latency distribution, memory, power; paired navigation geometry vs semantic, distance, duration, interventions and clearance.
7. Results: insert verified metrics and plots only; include failure cases, supported/unavailable classes and uncertainty.
8. Discussion: domain shift, generalization, limitations of heuristics and non-certified safety system.
9. Conclusions and future work.

Research question: does a compact sidewalk-adapted segmentation model improve perception quality and navigation performance under matched controlled conditions, with acceptable latency on target compute? Primary hypothesis and decision thresholds must be registered before final test evaluation. No claim of superiority until controlled experiments.
