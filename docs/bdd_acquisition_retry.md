# BDD100K acquisition retry

Run [49528115395](https://github.com/panagiotagrosdouli/autonomous-last-mile-delivery-robot/actions/runs/49528115395) acquired 64/16/32 WalkScapes train/val/test images and then failed before training because the duplicate BDD100K repository's README described a directory not present in the pinned revision. Inspected actual source trees:
- https://huggingface.co/datasets/liqijia/BDD100K-Semantic-Segmentation/tree/main/data/images_10k/10k/val
- https://huggingface.co/datasets/liqijia/BDD100K-Semantic-Segmentation/tree/main/data/seg_maps/labels/val
- https://huggingface.co/datasets/dronefreak/BDD100K-Semantic-Segmentation/blob/main/data/metadata_validation.jsonl (original distributor; demonstrates matching ID and _train_id.png suffix).

Use the pinned duplicate's actual file inventory instead of its stale README layout. Validate exact image/mask stem matching, expected 1000 validation pairs, raw trainId values and dimensions, record inventory digest and per-file hashes. Color visualizations are excluded. The deterministic subset is selected before training. This is a proposed repair, not yet a successful BDD acquisition or cross-domain experiment. No raw image redistribution.
