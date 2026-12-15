#!/usr/bin/env bash
# Full research run; requires user-authorized real GPU and locally acquired labeled data.
set -euo pipefail
data="${1:?Usage: bash scripts/research_gpu.sh /private/processed_dataset [epochs] [batch]}"
epochs="${2:-100}"
batch="${3:-2}"
python -c 'import torch; assert torch.cuda.is_available(), "CUDA GPU required"'
out=results/gpu
mkdir -p "$out" models/gpu
python -m scripts.audit_dataset --data "$data" | tee "$out/class_coverage.json"
# The validation-only stage compares B0, B2 and B3. Do not select the recipe using test metrics.
for seed in 42 43 44; do
  for model in segformer segformer_b2 segformer_b3; do
    dest="models/gpu/${model}-${seed}.pt"
    python -m training.train --data "$data" --model "$model" --height 512 --width 1024 --epochs "$epochs" --batch "$batch" --dice-weight .3 --selection gt-present --seed "$seed" --require-cuda --amp --balanced-ce --person-boost 2 --cosine-lr --person-selection-weight .2 --out "$dest" | tee "$out/${model}-${seed}-train.txt"
    python -m evaluation.evaluate --data "$data" --checkpoint "$dest" --split val | tee "$out/${model}-${seed}-validation.json"
  done
done
echo 'Validation complete. Freeze a model/recipe before independent test evaluation.'
echo 'Use evaluation.evaluate and evaluation.visualize_test with the selected local checkpoint. Keep weights and real photos private.'
