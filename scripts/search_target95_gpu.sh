#!/usr/bin/env bash
# Bounded validation-only experiment. Never uses the test split for recipe selection.
set -euo pipefail
data="${1:?Usage: bash scripts/search_target95_gpu.sh /private/walkscapes /private/new-output-dir [epochs] [batch]}"
out="${2:?Provide new output directory}"
epochs="${3:-100}"
batch="${4:-2}"
python -c 'import torch; assert torch.cuda.is_available(), "CUDA GPU required"'
if [[ -e "$out" ]]; then echo "Use a new private output directory"; exit 1; fi
mkdir -p "$out"
python - "$data" <<'PY'
import sys
from training.provenance import split_identity
for split,n in [('train',1057),('val',224)]:
    if split_identity(sys.argv[1],split)['images']!=n:raise ValueError(f'Expected full {split} split')
PY
common=(--data "$data" --height 512 --width 1024 --epochs "$epochs" --batch "$batch" --require-cuda --amp --cosine-lr --dice-weight .3 --selection gt-present --patience 15)
for model in segformer segformer_b2; do
  for variant in standard balanced; do
    extra=()
    if [[ "$variant" = balanced ]]; then extra=(--balanced-ce --person-boost 2 --person-selection-weight .3); fi
    name="$model-$variant"
    python -m training.train "${common[@]}" --model "$model" --seed 42 --out "$out/$name-42.pt" "${extra[@]}" | tee "$out/$name-train-42.txt"
    python -m evaluation.evaluate --data "$data" --checkpoint "$out/$name-42.pt" --split val >"$out/$name.json"
  done
done
python -m evaluation.validation_target_search "$out"/segformer-{standard,balanced}.json "$out"/segformer_b2-{standard,balanced}.json --out "$out/selection.json"
winner=$(python -c 'import json,sys; print(json.load(open(sys.argv[1]))["selected"])' "$out/selection.json")
case "$winner" in segformer-standard|segformer-balanced|segformer_b2-standard|segformer_b2-balanced) ;; *) exit 1;; esac
model="${winner%-*}"
extra=()
if [[ "$winner" == *-balanced ]]; then extra=(--balanced-ce --person-boost 2 --person-selection-weight .3); fi
for seed in 43 44; do
  python -m training.train "${common[@]}" --model "$model" --seed "$seed" --out "$out/$winner-$seed.pt" "${extra[@]}" | tee "$out/$winner-train-$seed.txt"
  python -m evaluation.evaluate --data "$data" --checkpoint "$out/$winner-$seed.pt" --split val >"$out/$winner-validation-$seed.json"
done
python - "$out" "$winner" <<'PY'
import json,sys
from pathlib import Path
from evaluation.validation_target_search import measure
out=Path(sys.argv[1]); w=sys.argv[2]
files=[out/f'{w}.json']+[out/f'{w}-validation-{s}.json' for s in (43,44)]
reports=[json.loads(f.read_text()) for f in files]
metrics=[{'seed':r['seed'],'metrics':measure(r)} for r in reports]
passed=all(min(x['metrics'].values())>.95 for x in metrics)
result={'selected_recipe':w,'validation_metrics':metrics,'all_seeds_above_95':passed,'note':'No test evaluation. Freeze configuration and obtain untouched independent robot-view test data.'}
(out/'validation_gate.json').write_text(json.dumps(result,indent=2,allow_nan=False))
print(json.dumps(result,indent=2,allow_nan=False))
if not passed:raise SystemExit(1)
PY
