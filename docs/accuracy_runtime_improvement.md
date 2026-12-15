# Accuracy and runtime improvement trial

No new measured accuracy is claimed by this commit. Existing results remain unchanged.

* Semantic navigation: the previous run 49519407860 logged repeated costmap update timeouts. Test a configurable 192x320 pretrained input (previously 512x1024), warm-up before subscription and a 0.5 s image-age gate. The existing semantic layer freshness gate and velocity safety chain remain unchanged. Record actual inference latency and navigation outcome. Reduced input resolution may harm segmentation; compare independently before selecting a deployment setting.
* Segmentation: train two SegFormer recipes on the same pinned 256 training and 64 validation images, 256x448, 16 epochs, seed 42. The balanced recipe adds class-weighted CE, person-image oversampling, cosine scheduling and pedestrian-weighted checkpoint selection. Select only on validation using 0.7 supported-class mIoU + 0.3 person IoU. Then evaluate only the locked selected checkpoint and matched pretrained baseline on the 222 author test images. Save all measured reports and data/checkpoint identity; no weights or raw images uploaded. This is exploratory (one seed); the existing full-data repeated-seed workflow and independent robot-domain data remain required.
* Neither recipe nor input resolution is guaranteed to improve outcomes. Preserve failed trials. Do not retry changing hyperparameters after seeing the held-out test results and call it independent.
* Physical hardware, measured collision outcomes and target-device benchmarks remain separate acceptance gates.
