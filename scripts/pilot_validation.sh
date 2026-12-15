#!/usr/bin/env bash
# Run only after authorized acquisition into a fresh private directory.
set -euo pipefail
D="${1:?Processed WalkScapes pilot directory required}"
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2
python -m scripts.audit_dataset --data "$D" > "$D/audit.json"
for seed in 42 43 44; do
  for m in segformer segformer_b2 segformer_b3 lraspp deeplabv3plus pidnet; do
    ck="$D/$m-$seed.pt"
    opt=()
    if [ "$m" = pidnet ]; then opt+=(--scratch); fi
    python -m training.train --data "$D" --model "$m" --seed "$seed" --height 128 --width 256 --epochs 2 --batch 2 --balanced-ce --cosine-lr --dice-weight .3 --out "$ck" "${opt[@]}"
    python -m evaluation.evaluate --data "$D" --checkpoint "$ck" --split val --bootstrap 1000 --per-image-out "$ck.matrices" > "$ck.json"
    python -m scripts.check_model_report "$ck" "$ck.json"
    if [[ "$m-$seed" == segformer-42 ]]; then
      python -m evaluation.export_onnx --checkpoint "$ck" --out "$D/b0.onnx"
      python -m evaluation.verify_onnx --checkpoint "$ck" --onnx "$D/b0.onnx" --data "$D" --split val > "$D/real.json"
      python -m evaluation.visualize_test --data "$D" --checkpoint "$ck" --out "$D/panels" --split val --count 8
    fi
  done
done
python -m evaluation.pilot_summary "$D" > "$D/summary.json"
