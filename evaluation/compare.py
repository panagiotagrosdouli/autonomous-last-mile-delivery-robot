"""Create plots and report from actual matched evaluation JSONs."""
import argparse,json,csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def main():
    p=argparse.ArgumentParser();p.add_argument('reports',nargs='+');p.add_argument('--out',required=True);a=p.parse_args()
    reports=[json.loads(Path(x).read_text()) for x in a.reports]
    first=reports[0]
    for r in reports:
        for field in ('input_size','images','device','gt_support_pixels'):
            if r.get(field)!=first.get(field) or field not in r:raise ValueError(f'Incompatible reports: {field}')
    for key in ('test_content_sha256','test_manifest_canonical_sha256'):
        hashes=[r.get(key) for r in reports]
        if any(hashes) and (not all(hashes) or len(set(hashes))!=1):raise ValueError(f'Different or missing {key}')
    out=Path(a.out);out.mkdir(parents=True,exist_ok=True)
    models=[r['model'] for r in reports]
    keys=['model','miou','miou_gt_present','inference_ms_p95','inference_fps']
    with (out/'comparison.csv').open('w',newline='') as fp:
        w=csv.DictWriter(fp,fieldnames=keys);w.writeheader();w.writerows({k:r.get(k) for k in keys} for r in reports)
    for metric,title,scale in [('miou_gt_present','mIoU on ground-truth-supported classes (%)',100),('inference_ms_p95','p95 inference latency (ms)',1)]:
        fig,ax=plt.subplots(figsize=(8,4));ax.bar(models,[r[metric]*scale for r in reports]);ax.set_ylabel(title);ax.tick_params(axis='x',rotation=15);fig.tight_layout();fig.savefig(out/f'{metric}.svg');plt.close(fig)
    classes=list(first['gt_support_pixels'])
    fig,ax=plt.subplots(figsize=(10,5));x=np.arange(len(classes));width=.8/len(reports)
    for j,r in enumerate(reports):
        values=[np.nan if r['per_class'][c]['iou'] is None else 100*r['per_class'][c]['iou'] for c in classes]
        ax.bar(x+(j-(len(reports)-1)/2)*width,values,width,label=r['model'])
    ax.set_xticks(x,classes,rotation=35,ha='right');ax.set_ylabel('IoU (%)');ax.legend(fontsize=8);fig.tight_layout();fig.savefig(out/'per_class_iou.svg');plt.close(fig)
    (out/'README.md').write_text('Matched input resolution, image count, device type and label support. Verify exact source manifest and hardware; these checks do not prove an independent route split or comparable initialization. Unavailable classes and null IoU must be disclosed. No safety claims.\n')
if __name__=='__main__':main()
