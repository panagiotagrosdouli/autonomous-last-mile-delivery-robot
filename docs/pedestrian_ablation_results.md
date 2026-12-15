# WalkScapes: pedestrian-focused ablation (validation only)

[Successful run 49523039450](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49523039450) · [original artifact](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49523039450/artifacts/16871777157) · [archived full reports](../experiments/results/walkscapes_pedestrian_ablation_verified.json).

Both SegFormer runs used the same 256 training and 64 validation real images, 192×320, seed 42, batch 4, up to 12 epochs. Exact training and validation content hashes match in the logged reports. Control selected by supported-class mIoU; focused recipe combined class-balanced CE, person boost 2, cosine schedule and 0.2 person-IoU selection weight. Thus this is a recipe-level comparison, not identification of one isolated causal effect.

| Metric | Control | Focused | Change (percentage points) |
|---|---:|---:|---:|
| GT-supported mIoU | 67.88% | 69.10% | 1.22 |
| Person IoU | 67.17% | 62.74% | -4.43 |
| Person recall | 73.39% | 82.36% | 8.97 |
| Person precision | 88.80% | 72.49% | -16.32 |
| Sidewalk IoU | 79.43% | 80.49% | 1.06 |

Focused training improves recall but worsens person precision and person IoU. This suggests a different false-positive/false-negative trade-off; no claim that the focused recipe is universally better or physically safer. Validation data was used for model selection, so these results cannot be presented as an independent test. One seed, no inferential claim. Freeze the final recipe using validation, then evaluate on untouched official test images across repeated seeds. Archived JSON comes from successful logs, not a new inference run.
