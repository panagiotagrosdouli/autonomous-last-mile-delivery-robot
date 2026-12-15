import torch
from torch import nn
from torch.nn import functional as F
from .labels import CLASSES

class SegFormer(nn.Module):
    def __init__(self, pretrained=True, variant='b0'):
        super().__init__()
        from transformers import SegformerForSemanticSegmentation, SegformerConfig
        variants={'b0':('nvidia/segformer-b0-finetuned-cityscapes-512-1024',[2,2,2,2],[32,64,160,256],256),'b2':('nvidia/segformer-b2-finetuned-cityscapes-1024-1024',[3,4,6,3],[64,128,320,512],768),
                  'b3':('nvidia/segformer-b3-finetuned-cityscapes-1024-1024',[3,4,18,3],[64,128,320,512],768)}
        source,depths,hidden,decoder=variants[variant]
        if pretrained:
            # Transfer matching Cityscapes classifier channels as well as the encoder/decoder.
            from .labels import CITYSCAPES
            self.net=SegformerForSemanticSegmentation.from_pretrained(source)
            old=self.net.decode_head.classifier
            new=nn.Conv2d(old.in_channels,len(CLASSES),kernel_size=1)
            with torch.no_grad():
                for dst in range(len(CLASSES)):
                    src=[i for i,j in CITYSCAPES.items() if j==dst]
                    if src:
                        new.weight[dst].copy_(old.weight[src].mean(0))
                        new.bias[dst].copy_(old.bias[src].mean())
            self.net.decode_head.classifier=new
            self.net.config.num_labels=len(CLASSES)
        else:
            self.net=SegformerForSemanticSegmentation(SegformerConfig(num_labels=len(CLASSES),depths=depths,hidden_sizes=hidden,decoder_hidden_size=decoder))
    def forward(self,x):
        return F.interpolate(self.net(pixel_values=x).logits,size=x.shape[-2:],mode='bilinear',align_corners=False)

class CNN(nn.Module):
    def __init__(self):
        super().__init__()
        from torchvision.models.segmentation import deeplabv3_resnet50
        self.net=deeplabv3_resnet50(weights=None,weights_backbone=None,num_classes=len(CLASSES))
    def forward(self,x): return self.net(x)['out']

class DeepLabV3Plus(nn.Module):
    """ResNet-50 encoder, ASPP, low-level skip and spatial decoder."""
    def __init__(self,pretrained=False):
        super().__init__()
        from torchvision.models import resnet50,ResNet50_Weights
        from torchvision.models.segmentation.deeplabv3 import ASPP
        self.backbone=resnet50(weights=ResNet50_Weights.DEFAULT if pretrained else None,replace_stride_with_dilation=[False,False,True])
        self.backbone.fc=nn.Identity()
        self.aspp=ASPP(2048,[6,12,18])
        self.low=nn.Sequential(nn.Conv2d(256,48,1,bias=False),nn.BatchNorm2d(48),nn.ReLU())
        self.decoder=nn.Sequential(nn.Conv2d(304,256,3,padding=1,bias=False),nn.BatchNorm2d(256),nn.ReLU(),
            nn.Conv2d(256,256,3,padding=1,bias=False),nn.BatchNorm2d(256),nn.ReLU(),nn.Conv2d(256,len(CLASSES),1))
    def forward(self,x):
        b=self.backbone
        z=b.maxpool(b.relu(b.bn1(b.conv1(x))))
        low=b.layer1(z); high=b.layer4(b.layer3(b.layer2(low)))
        high=F.interpolate(self.aspp(high),size=low.shape[-2:],mode='bilinear',align_corners=False)
        logits=self.decoder(torch.cat([high,self.low(low)],1))
        return F.interpolate(logits,size=x.shape[-2:],mode='bilinear',align_corners=False)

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
        # Avoid a name collision with the local models/checkpoint directory.
        import importlib.util
        package=root/'models'
        spec=importlib.util.spec_from_file_location('hermes_pidnet_upstream',package/'__init__.py',submodule_search_locations=[str(package)])
        if spec is None or spec.loader is None: raise RuntimeError('Invalid PIDNet checkout')
        module=importlib.util.module_from_spec(spec);sys.modules[spec.name]=module
        # The upstream __init__ may import unrelated backbones; load only the needed submodule.
        from importlib import import_module
        get_pred_model=import_module('hermes_pidnet_upstream.pidnet').get_pred_model
        self.net=get_pred_model(name='pidnet_s',num_classes=len(CLASSES))
    def forward(self,x):
        return F.interpolate(self.net(x),size=x.shape[-2:],mode='bilinear',align_corners=False)

def build(name,pretrained=False):
    if name=='segformer': return SegFormer(pretrained)
    if name in ('segformer_b2','segformer_b3'): return SegFormer(pretrained,variant=name[-2:])
    if name=='deeplabv3': return CNN()
    if name=='deeplabv3plus': return DeepLabV3Plus(pretrained)
    if name=='lraspp': return LightweightCNN(pretrained)
    if name=='pidnet': return PIDNet()
    raise ValueError(name)
