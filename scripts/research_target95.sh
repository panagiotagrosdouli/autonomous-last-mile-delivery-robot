#!/usr/bin/env bash
# Full author splits, local CUDA GPU, no checkpoint or image redistribution.
set -euo pipefail
data="${1:?Usage: bash scripts/research_target95.sh /private/walkscapes /private/new-output-dir}"
out="${2:?Provide a new private output directory}"
python -c 'import torch; assert torch.cuda.is_available(), "CUDA GPU required; CPU experiments use existing workflows"'
if [[ -e "$out" ]]; then echo "Use a new output directory; do not overwrite evidence"; exit 1; fi
mkdir -p "$out"
python - "$data" <<'PY'
import sys
from training.provenance import split_identity
for split,n in [('train',1057),('val',224),('test',222)]:
    if split_identity(sys.argv[1],split)['images']!=n: raise ValueError(f'Expected full {split} split ({n})')
PY
python - "$data" <<'PY'
import json,sys
from pathlib import Path
m=json.loads((Path(sys.argv[1])/'source.json').read_text())
if m.get('formats')!='all' or m.get('max_side',0)<640: raise ValueError('Acquire all image formats at >=640 max side')
PY
python -m scripts.audit_dataset --data "$data" >"$out/class_coverage.json"
common=(--data "$data" --model segformer --height 384 --width 640 --epochs 50 --batch 4 --dice-weight .3 --selection gt-present --patience 12)
balanced=(--balanced-ce --person-boost 2 --cosine-lr --person-selection-weight .3)
for variant in control balanced; do
    extra=()
    if [[ "$variant" == balanced ]]; then extra=("${balanced[@]}"); fi
    python -m training.train "${common[@]}" --seed 42 --out "$out/$variant-42.pt" "${extra[@]}" | tee "$out/$variant-42-train.txt"
    python -m evaluation.evaluate --data "$data" --checkpoint "$out/$variant-42.pt" --split val >"$out/$variant-validation.json"
done
python -m scripts.select_validation_recipe --control "$out/control-validation.json" --balanced "$out/balanced-validation.json" --out "$out/selection.json"
winner=$(python -c 'import json,sys; print(json.load(open(sys.argv[1]))["selected"])' "$out/selection.json")
extra=()
case "$winner" in control) ;; balanced) extra=("${balanced[@]}");; *) exit 1;; esac
for seed in 43 44; do
    python -m training.train "${common[@]}" --seed "$seed" --out "$out/$winner-$seed.pt" "${extra[@]}" | tee "$out/$winner-$seed-train.txt"
done
# No test metrics are read until every checkpoint and the recipe are locked.
python -m evaluation.matched_baseline --data "$data" --height 384 --width 640 --out "$out/baseline.json"
for seed in 42 43 44; do
    python -m evaluation.evaluate --data "$data" --checkpoint "$out/$winner-$seed.pt" >"$out/test-$seed.json"
done
python -m evaluation.aggregate_seeds "$out"/test-{42,43,44}.json --out "$out/seed_summary.json"
python -m evaluation.target95 "$out"/test-{42,43,44}.json --out "$out/target95.json"
