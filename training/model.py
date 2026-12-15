import torch
from torch import nn
from torch.nn import functional as F
from .labels import CLASSES

class SegFormer(nn.Module):
    def __init__(self, pretrained=True):
        super().__init__()
        from transformers import SegformerForSemanticSegmentation, SegformerConfig
        if pretrained:
            self.net=SegformerForSemanticSegmentation.from_pretrained('nvidia/segformer-b0-finetuned-cityscapes-512-1024',num_labels=len(CLASSES),ignore_mismatched_sizes=True)
        else:
            self.net=SegformerForSemanticSegmentation(SegformerConfig(num_labels=len(CLASSES),depths=[2,2,2,2],hidden_sizes=[32,64,160,256],decoder_hidden_size=256))
    def forward(self,x):
        return F.interpolate(self.net(pixel_values=x).logits,size=x.shape[-2:],mode='bilinear',align_corners=False)

class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        from torchvision.models.segmentation import deeplabv3_resnet50
        self.net=deeplabv3_resnet50(weights=None,weights_backbone=None,num_classes=len(CLASSES))
    def forward(self,x): return self.net(x)['out']

class LightweightCNN(nn.Module):
    def __init__(self, pretrained=False):
        super().__init__()
        from torchvision.models.segmentation import lraspp_mobilenet_v3_large
        from torchvision.models import MobileNet_V3_Large_Weights
        self.net=lraspp_mobilenet_v3_large(weights=None,weights_backbone=MobileNet_V3_Large_Weights.DEFAULT if pretrained else None,num_classes=len(CLASSES))
    def forward(self,x): return self.net(x)['out']

class PIDNet(nn.Module):
    """Official inference architecture trained with main-head cross entropy only."""
    def __init__(self):
        super().__init__()
        import os, sys
        from pathlib import Path
        root=Path(os.environ.get('PIDNET_ROOT','third_party/PIDNet')).resolve()
        if not (root/'models/pidnet.py').is_file():
            raise RuntimeError('Set PIDNET_ROOT to a checkout of https://github.com/XuJiacong/PIDNet')
        sys.path.insert(0,str(root))
        from models.pidnet import get_pred_model
        self.net=get_pred_model(name='pidnet_s',num_classes=len(CLASSES))
    def forward(self,x):
        return F.interpolate(self.net(x),size=x.shape[-2:],mode='bilinear',align_corners=False)

def build(name,pretrained=False):
    if name=='segformer': return SegFormer(pretrained)
    if name=='deeplabv3': return CNN()
    if name=='lraspp': return LightweightCNN(pretrained)
    if name=='pidnet': return PIDNet()
    raise ValueError(name)
