# Native-resolution dataset integrity gates

Training, evaluation (through SegDataset), class balancing and the standalone dataset audit now use the same pair validation. Native image/mask dimensions must agree, masks must be single-channel integer class indices, and all IDs must belong to the Hermes taxonomy or ignore=255 before resizing. Palette indices are preserved. Duplicate image stems and missing masks are rejected. Person-weighted checkpoint selection requires actual ground-truth person pixels in validation, not merely a finite IoU caused by false-positive predictions.

These checks reduce silent input corruption; they do not prove annotation quality, independent scenes, or absence of near-duplicate leakage. Existing split manifests and leakage audits remain necessary. No new accuracy claim or full dataset training is made.

Unit test command: `python -m pytest -q tests/test_pair_validation.py`. Synthetic fixtures test validation only, not segmentation performance.
