CLASSES = ('road','sidewalk','person','car','traffic_light','crosswalk','curb','bicycle','obstacle','vegetation','building','sky','other')
IGNORE = 255
# Cityscapes train IDs, not raw label IDs. Unrepresented classes remain unavailable.
CITYSCAPES = {0:0,1:1,2:10,3:8,4:8,5:8,6:4,7:8,8:9,9:9,10:11,11:2,12:2,13:3,14:3,15:3,16:3,17:7,18:7}

# Opt-in source annotations. IDs 0..12 keep legacy meanings on disk.
EXTENDED = CLASSES + ('motorcycle', 'traffic_sign', 'other_vehicle')
CITYSCAPES_EXTENDED = {**CITYSCAPES, 7:14, 14:15, 15:15, 16:15, 17:13}
LEGACY_PROJECTION = (*range(len(CLASSES)), 7, 8, 3)


def to_legacy(mask):
    import numpy as np
    mask = np.asarray(mask)
    if mask.dtype.kind not in 'ui' or not np.isin(mask, [*range(len(EXTENDED)), IGNORE]).all():
        raise ValueError('Invalid extended label')
    lut = np.full(256, IGNORE, dtype=np.uint8)
    lut[:len(EXTENDED)] = LEGACY_PROJECTION
    return lut[mask]
