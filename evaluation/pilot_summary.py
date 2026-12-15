"""Audit matched validation experiments, including split and per-image supports."""
import argparse
import json
from pathlib import Path
from statistics import mean, stdev
import numpy as np
from training.labels import CLASSES
from evaluation.metrics import scores
from evaluation.scene_statistics import bootstrap


def collect(directory):
    runs = {}
    identity = None
    samples = None
    for path in sorted(directory.glob('*.pt.json')):
        r = json.loads(path.read_text())
        m = json.loads(path.with_suffix('.matrices').read_text())
        history = json.loads(path.with_suffix('.history.json').read_text())
        train = r['training_provenance']
        if (r['evaluation_split']!='val' or m['split']!='val' or m['classes']!=list(CLASSES)
                or m['split_identity']!=train['val'] or r['evaluation_content_sha256']!=train['val']['sha256']
                or m['checkpoint_sha256']!=r['checkpoint_sha256'] or m['model']!=r['model']
                or m['input_size']!=r['input_size'] or len(m['matrices'])!=r['images']
                or len(m['image_order'])!=r['images'] or r['images']!=train['val']['images']):
            raise ValueError(f'Inconsistent provenance in {path}')
        match = (train['train'],train['val'],m['image_order'],r['input_size'])
        if identity is not None and match!=identity:
            raise ValueError('Different splits or resolution')
        identity = match
        a = np.array(m['matrices'])
        if a.shape!=(r['images'],len(CLASSES),len(CLASSES)) or a.dtype.kind not in 'iu' or (a<0).any():
            raise ValueError('Invalid confusion matrices')
        if samples is not None and not np.array_equal(samples,a.sum(2)):
            raise ValueError('Different annotation support')
        samples = a.sum(2)
        cm = a.sum(0)
        s = scores(cm)
        miou = float(s['iou'][cm.sum(1)>0].mean())
        if not np.array_equal(cm,r['confusion']) or abs(miou-r['miou_gt_present'])>1e-10:
            raise ValueError('Metric mismatch')
        if not np.isclose(history[r['best_epoch']-1]['score'],r['validation_score']):
            raise ValueError('Checkpoint selection mismatch')
        model = runs.setdefault(r['model'],{})
        if r['seed'] in model:
            raise ValueError('Duplicate seed')
        model[r['seed']] = dict(miou=miou, person_recall=float(s['recall'][2]),
            person_iou=float(s['iou'][2]), sidewalk_iou=float(s['iou'][1]),
            p95_ms=r['inference_ms_p95'], checkpoint=r['checkpoint_sha256'],
            config={k:v for k,v in train['config'].items() if k!='seed'}, matrices=a)
    if 'segformer' not in runs:
        raise ValueError('Missing reference')
    summary = {}
    for model, series in runs.items():
        if sorted(series)!=[42,43,44] or any(v['config']!=series[42]['config'] for v in series.values()):
            raise ValueError('Expected fixed recipe for seeds 42,43,44')
        summary[model] = {}
        for field in ('miou','person_recall','person_iou','sidewalk_iou','p95_ms'):
            values = [series[i][field] for i in sorted(series)]
            summary[model][field] = dict(values=values,mean=mean(values),sd=stdev(values))
        if model!='segformer':
            summary[model]['paired_minus_B0_seed42'] = bootstrap(series[42]['matrices'],
                runs['segformer'][42]['matrices'],repetitions=2000)
    return dict(split='val',train=identity[0],validation=identity[1],size=identity[3],
                seeds=[42,43,44],support_pixels=dict(zip(CLASSES,samples.sum(0).tolist())),models=summary)


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('directory',type=Path)
    print(json.dumps(collect(p.parse_args().directory),indent=2,allow_nan=False))
