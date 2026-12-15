import argparse,json,time
import numpy as np
import torch
from torch.utils.data import DataLoader
from training.data import SegDataset
from training.labels import CLASSES
from training.model import build
from training.provenance import split_identity,sha256_file,runtime
from evaluation.metrics import confusion,scores
from evaluation.calibration import Calibration

def main():
    p=argparse.ArgumentParser(); p.add_argument('--data',required=True); p.add_argument('--checkpoint',required=True); p.add_argument('--split',choices=['val','test'],default='test'); a=p.parse_args()
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    ck=torch.load(a.checkpoint,map_location='cpu',weights_only=True)
    if tuple(ck['classes'])!=CLASSES: raise ValueError('Taxonomy mismatch')
    test_identity=split_identity(a.data,a.split)
    training=ck.get('provenance',{})
    if any(test_identity['sha256']==training.get(s,{}).get('sha256') for s in (('train','val') if a.split=='test' else ('train',))):raise ValueError('Identical train/validation and test split')
    net=build(ck['model']).to(dev); net.load_state_dict(ck['state_dict']); net.eval()
    cm=np.zeros((len(CLASSES),len(CLASSES)),dtype=np.int64); times=[]; calibration=Calibration()
    with torch.inference_mode():
        for i,(x,y) in enumerate(DataLoader(SegDataset(a.data,a.split,tuple(ck.get('input_size',[512,1024]))),batch_size=1)):
            x=x.to(dev)
            if i==0:
                for _ in range(5): net(x)
            if dev=='cuda': torch.cuda.synchronize()
            t=time.perf_counter(); logits=net(x); pred=logits.argmax(1)
            if dev=='cuda': torch.cuda.synchronize()
            times.append(time.perf_counter()-t); cm+=confusion(y.numpy(),pred.cpu().numpy(),len(CLASSES))
            confidence=logits.float().softmax(1).amax(1).cpu().numpy()
            calibration.update(y.numpy(),pred.cpu().numpy(),confidence)
    s=scores(cm)
    def clean(x): return None if not np.isfinite(x) else float(x)
    print(json.dumps({'evaluation_split':a.split,'evaluation_content_sha256':test_identity['sha256'],**({'test_content_sha256':test_identity['sha256']} if a.split=='test' else {}),'checkpoint_sha256':sha256_file(a.checkpoint),'seed':ck.get('seed'),'best_epoch':ck.get('best_epoch'),'validation_score':ck.get('validation_score'),'runtime':runtime(),'training_provenance':training,'model':ck['model'],'input_size':ck.get('input_size',[512,1024]),'images':len(times),'device':dev,'miou':clean(s['miou']),'miou_gt_present':clean(np.nanmean(s['iou'][cm.sum(1)>0])),'gt_support_pixels':dict(zip(CLASSES,cm.sum(1).tolist())),'per_class':{c:{k:clean(s[k][i]) for k in ('iou','dice','recall','precision')} for i,c in enumerate(CLASSES)},'confusion':cm.tolist(),'calibration':calibration.report(),'inference_ms_p50':1000*np.percentile(times,50),'inference_ms_p95':1000*np.percentile(times,95),'inference_fps':1/np.mean(times)},indent=2,allow_nan=False))
if __name__=='__main__': main()
