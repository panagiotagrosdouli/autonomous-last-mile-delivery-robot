import argparse
from pathlib import Path
import torch
from training.model import build
from training.labels import CLASSES

def main():
    p=argparse.ArgumentParser(); p.add_argument('--checkpoint',required=True); p.add_argument('--out',default='models/hermes.onnx'); a=p.parse_args()
    ck=torch.load(a.checkpoint,map_location='cpu',weights_only=True)
    if tuple(ck['classes'])!=CLASSES: raise ValueError('Taxonomy mismatch')
    model=build(ck['model']); model.load_state_dict(ck['state_dict']); model.eval()
    Path(a.out).parent.mkdir(parents=True,exist_ok=True)
    torch.onnx.export(model,torch.zeros(1,3,*ck.get('input_size',[512,1024])),a.out,input_names=['rgb_normalized'],output_names=['logits'],opset_version=17,dynamo=False)
    import onnx
    onnx.checker.check_model(onnx.load(a.out))
if __name__=='__main__': main()
