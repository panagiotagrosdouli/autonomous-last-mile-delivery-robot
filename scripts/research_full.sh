#!/usr/bin/env bash
# Local GPU, after approving dataset terms. Preserve checkpoints locally.
set -euo pipefail
data="${1:?Usage: bash scripts/research_full.sh /path/to/processed_dataset [epochs]}"
epochs="${2:-50}"
mkdir -p results/full models/full
python -m scripts.audit_dataset --data "$data" | tee results/full/class_coverage.json
bash scripts/install_pidnet.sh
python -m evaluation.matched_baseline --data "$data" --height 512 --width 1024 --out results/full/baseline.json
for seed in 42 43 44; do
  for model in segformer lraspp deeplabv3plus pidnet; do
    dest="models/full/${model}-${seed}.pt"
    python -m training.train --data "$data" --model "$model" --height 512 --width 1024 --epochs "$epochs" --batch 4 --dice-weight .3 --selection gt-present --seed "$seed" --out "$dest" | tee "results/full/${model}-${seed}-train.txt"
    python -m evaluation.evaluate --data "$data" --checkpoint "$dest" | tee "results/full/${model}-${seed}.json"
  done
  python -m evaluation.compare results/full/baseline.json "results/full/segformer-$seed.json" "results/full/lraspp-$seed.json" "results/full/deeplabv3plus-$seed.json" "results/full/pidnet-$seed.json" --out "results/full/seed-$seed"
done

python -m evaluation.aggregate_seeds results/full/{segformer,lraspp,deeplabv3plus,pidnet}-{42,43,44}.json --out results/full/seed_summary.json
