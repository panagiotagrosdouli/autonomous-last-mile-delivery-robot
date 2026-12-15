"""Check archived metrics and original source manifests without downloading images."""
import argparse,hashlib,json,math,zipfile
from pathlib import Path
from training.labels import CLASSES

def audit(report):
    cm=report['confusion']; n=len(CLASSES)
    if len(cm)!=n or any(len(row)!=n for row in cm):raise ValueError('Wrong confusion dimensions')
    if any(type(x) is not int or x<0 for row in cm for x in row):raise ValueError('Non-integer or negative counts')
    rows=[sum(row) for row in cm];cols=[sum(row[i] for row in cm) for i in range(n)]
    def equal(a,b):
        if a is None or b is None:return a is b
        return math.isclose(a,b,abs_tol=1e-10,rel_tol=1e-10)
    def ratio(a,b):return a/b if b else None
    ious=[]
    for i,c in enumerate(CLASSES):
        tp=cm[i][i];iou=ratio(tp,rows[i]+cols[i]-tp);ious.append(iou)
        if rows[i]!=report['gt_support_pixels'][c]:raise ValueError(f'Support mismatch: {c}')
        for k,v in {'iou':iou,'recall':ratio(tp,rows[i]),'precision':ratio(tp,cols[i]),'dice':ratio(2*tp,rows[i]+cols[i])}.items():
            if not equal(v,report['per_class'][c][k]):raise ValueError(f'Metric mismatch: {c}/{k}')
    supported=[v for i,v in enumerate(ious) if rows[i]>0]
    union=[v for v in ious if v is not None]
    if not supported:raise ValueError('No labeled pixels')
    if not equal(sum(supported)/len(supported),report['miou_gt_present']) or not equal(sum(union)/len(union),report['miou']):raise ValueError('mIoU mismatch')
    return {'model':report['model'],'labeled_pixels':sum(rows),'supported_classes':len(supported),'miou_gt_present':sum(supported)/len(supported)}

def manifest_digest(path):
    with zipfile.ZipFile(path) as z:
        names=[x for x in z.namelist() if x.endswith('data_manifest.json')]
        if len(names)!=1:raise ValueError('Expected one data manifest')
        m=json.loads(z.read(names[0]))
    pairs=[p for p in m['pairs'] if p['split']=='test']
    return len(pairs),hashlib.sha256(json.dumps(pairs,sort_keys=True,separators=(',',':')).encode()).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('reports',nargs='+');p.add_argument('--artifact',action='append',default=[]);a=p.parse_args()
    reports=[json.loads(Path(x).read_text()) for x in a.reports]
    expected=reports[0]['test_manifest_canonical_sha256'];support=reports[0]['gt_support_pixels']
    for r in reports:
        if r['test_manifest_canonical_sha256']!=expected or r['gt_support_pixels']!=support:raise ValueError('Incompatible test set')
    results=[audit(r) for r in reports]
    for path in a.artifact:
        count,digest=manifest_digest(path)
        if count!=reports[0]['images'] or digest!=expected:raise ValueError('Artifact test manifest mismatch')
    print(json.dumps({'reports':results,'manifest_hash':expected,'original_artifacts_checked':len(a.artifact),'status':'pass'},indent=2))
if __name__=='__main__':main()
