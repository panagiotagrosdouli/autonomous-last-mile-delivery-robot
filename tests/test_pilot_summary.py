from pathlib import Path
import json
from evaluation.pilot_summary import collect


def test_archived_validation():
    base = Path(__file__).resolve().parents[1] / 'experiments/results/validation18'
    expected = json.loads((base/'summary.json').read_text())
    actual = collect(base)
    assert len(actual['models'])==6
    assert actual['validation']==expected['validation']
    assert actual['support_pixels']==expected['support_pixels']
    for model, result in actual['models'].items():
        assert abs(result['miou']['mean']-expected['models'][model]['miou']['mean'])<1e-10


def test_full_training_validation():
    base = Path(__file__).resolve().parents[1] / 'experiments/results/full_cpu'
    r = collect(base)
    assert r['train']['images']==1057 and r['validation']['images']==224
    assert r['seeds']==[42,43,44]
    assert abs(r['models']['segformer']['miou']['mean']-.494482432)<1e-7


def test_frozen_official_test():
    from evaluation.aggregate_seeds import aggregate
    from evaluation.metrics import scores
    import numpy as np
    base = Path(__file__).resolve().parents[1] / 'experiments/results/full_cpu'
    reports = []
    for seed in [42,43,44]:
        val = json.loads((base/f'b0-{seed}.pt.json').read_text())
        r = json.loads((base/f'test/b0-{seed}.json').read_text())
        m = json.loads((base/f'test/b0-{seed}.matrices').read_text())
        assert r['checkpoint_sha256']==val['checkpoint_sha256']==m['checkpoint_sha256']
        assert r['evaluation_split']==m['split']=='test'
        assert r['test_content_sha256']==m['split_identity']['sha256']
        assert r['images']==len(m['matrices'])==222
        cm = np.asarray(m['matrices']).sum(0)
        assert np.array_equal(cm,r['confusion'])
        assert abs(scores(cm)['iou'][cm.sum(1)>0].mean()-r['miou_gt_present'])<1e-10
        reports.append(r)
    result = aggregate(reports)['models']['segformer']['supported_miou']
    assert abs(result['mean']-.496300147)<1e-8
