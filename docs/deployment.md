# Deployment & calibration
Checkerboard calibration: python -m scripts.calibrate_camera --images /data/calibration --cols 9 --rows 6 --square-m 0.025 --out calibration.json. Measure camera-LiDAR extrinsics separately; validate projections and time synchronization. No calibration values supplied. Semantic grid publishes /perception/semantic_grid in odom by default; unknown stays unknown, and it represents only the current point cloud, not persistent SLAM. 

ONNX benchmarking: install onnxruntime (or matching GPU build) and run python -m evaluation.benchmark_onnx --model models/hermes.onnx. This is inference-only synthetic timing, not accuracy or end-to-end ROS latency. TensorRT: install the version compatible with target CUDA/JetPack, then bash scripts/tensorrt_benchmark.sh models/hermes.onnx models/hermes.engine. Compare FP16 predictions against PyTorch on held-out data before deployment; engines are device/version-specific. No benchmark was run.

References: https://docs.nav2.org/jazzy/ ; https://gazebosim.org/docs/harmonic/ ; https://docs.pytorch.org/vision/main/models/lraspp.html ; https://github.com/XuJiacong/PIDNet .
