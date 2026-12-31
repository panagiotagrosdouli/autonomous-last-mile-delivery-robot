"""Load officially published timm ImageNet backbones from a local, hash-checked file.

Used where download.pytorch.org is unreachable. These are different ImageNet weights
from torchvision's DEFAULT ones, so results are a separate experiment, not a rerun.
"""
import torch
from training.provenance import sha256_file

# Published by the timm author as GitHub release assets (Apache-2.0 code repository).
KNOWN = {
    'deeplabv3plus': ('resnet50_a1_0-14fe96d1.pth',
        '14fe96d1f9fb311a60490082d2077e6e60427dcfe21839ddf934cce948f72b0f'),
    'lraspp': ('mobilenetv3_large_100_ra-f55367f5.pth',
        'f55367f56f62fa6115a03033835fd60ef3094a1e0fdce6f38a5c97cbab27295f'),
}

def map_by_order(source, target):
    """Match parameters of two layouts of one architecture by order and exact shape."""
    skip = ('num_batches_tracked',)
    src = [(k, v) for k, v in source.items() if not k.endswith(skip)]
    dst = [k for k in target if not k.endswith(skip)]
    if len(src) < len(dst):
        raise ValueError(f'Backbone has {len(src)} tensors, {len(dst)} needed')
    out = {}
    for (sk, sv), dk in zip(src, dst):
        if sv.shape != target[dk].shape or sk.rsplit('.', 1)[1] != dk.rsplit('.', 1)[1]:
            raise ValueError(f'Backbone mismatch: {sk} {tuple(sv.shape)} -> {dk} {tuple(target[dk].shape)}')
        out[dk] = sv
    return out

def load_backbone(model, name, path):
    if name not in KNOWN:
        raise ValueError(f'No local backbone defined for {name}')
    digest = sha256_file(path)
    if digest != KNOWN[name][1]:
        raise ValueError('Backbone file hash differs from the reviewed release asset')
    source = torch.load(path, map_location='cpu', weights_only=True)
    if name == 'deeplabv3plus':
        source = {k: v for k, v in source.items() if not k.startswith('fc.')}
        missing, unexpected = model.backbone.load_state_dict(source, strict=False)
        missing = [k for k in missing if not k.endswith('num_batches_tracked')]
        if missing or unexpected:
            raise ValueError(f'Backbone mismatch: {missing} {unexpected}')
    else:
        target = model.net.backbone.state_dict()
        mapped = map_by_order(source, target)
        model.net.backbone.load_state_dict({**target, **mapped}, strict=True)
    return {'file': KNOWN[name][0], 'sha256': digest, 'source': 'huggingface/pytorch-image-models GitHub release'}
