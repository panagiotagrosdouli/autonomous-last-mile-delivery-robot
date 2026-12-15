import pytest
torch=pytest.importorskip('torch')
from torch.nn import functional as F
from training.losses import boundary_pixels,segmentation_loss

def test_default_matches_cross_entropy():
    torch.manual_seed(42)
    x=torch.randn(1,3,2,3); y=torch.tensor([[[0,1,255],[2,1,0]]]); w=torch.tensor([1.,2.,3.])
    assert torch.allclose(segmentation_loss(x,y,class_weight=w),F.cross_entropy(x,y,ignore_index=255,weight=w))

def test_boundary_does_not_count_ignore():
    y=torch.tensor([[[0,0,255],[0,1,255]]])
    assert boundary_pixels(y).tolist()==[[[False,True,False],[True,True,False]]]

def test_focal_boundary_backward():
    torch.manual_seed(42)
    x=torch.randn(1,3,2,3,requires_grad=True);y=torch.tensor([[[0,1,255],[2,1,0]]])
    l=segmentation_loss(x,y,dice_weight=.3,focal_gamma=2.,boundary_weight=1.)
    l.backward()
    assert torch.isfinite(l) and torch.isfinite(x.grad).all()
    assert (x.grad[0,:,0,2]==0).all()

def test_ignore_only_is_zero():
    x=torch.randn(1,3,2,2,requires_grad=True);y=torch.full((1,2,2),255)
    l=segmentation_loss(x,y,focal_gamma=2.,boundary_weight=1.);l.backward()
    assert l.item()==0 and (x.grad==0).all()
