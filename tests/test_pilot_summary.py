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
