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
