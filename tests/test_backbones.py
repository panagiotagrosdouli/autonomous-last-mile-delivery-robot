import pytest
torch=pytest.importorskip('torch')
from training.backbones import map_by_order, load_backbone

def test_order_mapping_checks_shape_and_role():
    src={'a.weight':torch.ones(2,3),'a.bias':torch.zeros(2),'a.num_batches_tracked':torch.tensor(1),'head.weight':torch.ones(1)}
    dst={'x.weight':torch.zeros(2,3),'x.bias':torch.ones(2)}
    out=map_by_order(src,dst);assert torch.equal(out['x.weight'],src['a.weight']) and set(out)==set(dst)
    with pytest.raises(ValueError):map_by_order(src,{'x.weight':torch.zeros(3,2)})
def test_unreviewed_file_is_rejected(tmp_path):
    f=tmp_path/'w.pth';torch.save({},f)
    with pytest.raises(ValueError):load_backbone(None,'lraspp',f)
