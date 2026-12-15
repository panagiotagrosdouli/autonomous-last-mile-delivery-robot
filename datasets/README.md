# Dataset format
Download datasets according to their respective licenses: Cityscapes (https://www.cityscapes-dataset.com/), Mapillary Vistas (https://www.mapillary.com/dataset/vistas), sidewalk-semantic (https://huggingface.co/datasets/segments/sidewalk-semantic). No images included.
 
Processed directory: train/images, train/masks, val/images, val/masks, test/images, test/masks. Image stem must equal mask stem; masks are single-channel PNG class IDs (see training/labels.py), 255 ignore. Convert source taxonomies explicitly, never assign absent crosswalk/curb labels to other classes by guess. Annotate custom data in CVAT, group split by session, avoid publishing identifiable people/plates without appropriate permissions. 
