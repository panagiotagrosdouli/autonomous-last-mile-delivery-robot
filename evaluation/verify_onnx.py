"""Check PyTorch/ONNX equivalence on either fixed synthetic input or real labeled images."""
import argparse,json
import numpy as np
import torch
import onnxruntime as ort
from training.model import build
from training.provenance import sha256_file,split_identity

def main():
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--onnx',required=True)
    p.add_argument('--data');p.add_argument('--split',choices=['val','test'],default='test');p.add_argument('--count',type=int,default=8);a=p.parse_args()
    if a.count<1:raise ValueError('Positive image count required')
    ck=torch.load(a.checkpoint,map_location='cpu',weights_only=True);net=build(ck['model']);net.load_state_dict(ck['state_dict']);net.eval()
    size=tuple(ck.get('input_size',[512,1024]))
    if a.data:
        from training.data import SegDataset
        ds=SegDataset(a.data,a.split,size)
        indices=np.linspace(0,len(ds)-1,min(len(ds),a.count),dtype=int).tolist()
        xs=(ds[i][0][None].numpy() for i in indices)
    else:
        indices=[0];xs=iter([np.random.default_rng(42).normal(size=(1,3,*size)).astype(np.float32)])
    sess=ort.InferenceSession(a.onnx,providers=['CPUExecutionProvider'])
    errors=[];agreements=[];close=True
    for x in xs:
        with torch.inference_mode():ref=net(torch.from_numpy(x)).numpy()
        pred=sess.run(None,{sess.get_inputs()[0].name:x})[0]
        if ref.shape!=pred.shape:raise ValueError('Shape mismatch')
        if not np.isfinite(ref).all() or not np.isfinite(pred).all():raise ValueError('Nonfinite output')
        errors.append(float(np.max(np.abs(ref-pred))));agreements.append(float((ref.argmax(1)==pred.argmax(1)).mean()))
        close=close and bool(np.allclose(ref,pred,rtol=1e-3,atol=1e-3))
    report={'max_abs_error':max(errors),'pixel_argmax_agreement':float(np.mean(agreements)),'min_image_argmax_agreement':min(agreements),'synthetic_input':not bool(a.data),'images':len(errors),'selected_indices':indices,'checkpoint_sha256':sha256_file(a.checkpoint),'onnx_sha256':sha256_file(a.onnx),'allclose':close}
    if a.data:report.update(split=a.split,split_identity=split_identity(a.data,a.split))
    print(json.dumps(report,indent=2,allow_nan=False))
    if not close or min(agreements)<.99:raise ValueError('ONNX verification failed')
if __name__=='__main__':main()
