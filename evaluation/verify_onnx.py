"""Numerical agreement on a fixed input; not a model accuracy evaluation."""
import argparse,json
import numpy as np
import torch
import onnxruntime as ort
from training.model import build
def main():
    p=argparse.ArgumentParser();p.add_argument('--checkpoint',required=True);p.add_argument('--onnx',required=True);a=p.parse_args()
    ck=torch.load(a.checkpoint,map_location='cpu',weights_only=True);net=build(ck['model']);net.load_state_dict(ck['state_dict']);net.eval()
    x=np.random.default_rng(42).normal(size=(1,3,*ck.get('input_size',[512,1024]))).astype(np.float32)
    with torch.inference_mode():ref=net(torch.from_numpy(x)).numpy()
    sess=ort.InferenceSession(a.onnx,providers=['CPUExecutionProvider']);pred=sess.run(None,{sess.get_inputs()[0].name:x})[0]
    if ref.shape!=pred.shape:raise ValueError('Shape mismatch')
    err=float(np.max(np.abs(ref-pred))); agreement=float((ref.argmax(1)==pred.argmax(1)).mean())
    print(json.dumps({'max_abs_error':err,'pixel_argmax_agreement':agreement,'synthetic_input':True},indent=2))
    if not np.allclose(ref,pred,rtol=1e-3,atol=1e-3) or agreement<.99:raise ValueError('ONNX verification failed')
if __name__=='__main__':main()
