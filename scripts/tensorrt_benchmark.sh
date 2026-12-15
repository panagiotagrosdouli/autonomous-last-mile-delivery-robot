#!/usr/bin/env bash
set -euo pipefail
if [ "$#" -ne 2 ]; then echo "Usage: bash scripts/tensorrt_benchmark.sh model.onnx model.engine"; exit 2; fi
command -v trtexec >/dev/null || { echo "Install compatible NVIDIA TensorRT first"; exit 1; }
trtexec --onnx="$1" --saveEngine="$2" --fp16 --warmUp=1000 --duration=10
