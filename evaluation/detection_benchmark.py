"""Offline COCO-format detection/instance benchmark; no training or threshold tuning."""
import argparse
import json
import time
from pathlib import Path
import numpy as np


def category_map(model_names, categories):
    wanted = {c['name']: c['id'] for c in categories}
    if len(wanted) != len(categories) or len(set(wanted.values())) != len(categories):
        raise ValueError('Ambiguous annotation taxonomy')
    return {i: wanted[name] for i,name in enumerate(model_names) if i > 0 and name in wanted and name != 'N/A'}


def boxes_to_coco(pred, image_id, mapping, width, height):
    boxes = np.asarray(pred['boxes']); labels = np.asarray(pred['labels']); scores = np.asarray(pred['scores'])
    if boxes.shape != (len(labels),4) or scores.shape != labels.shape or not np.isfinite(boxes).all() or not np.isfinite(scores).all() or (scores<0).any() or (scores>1).any():
        raise ValueError('Malformed predictions')
    output = []
    for i, (box, label, score) in enumerate(zip(boxes,labels,scores)):
        if label not in mapping: continue
        x1,y1,x2,y2 = np.clip(box,[0,0,0,0],[width,height,width,height])
        if x2<=x1 or y2<=y1: continue
        output.append((i,{'image_id':image_id,'category_id':mapping[label],'bbox':[float(x1),float(y1),float(x2-x1),float(y2-y1)],'score':float(score)}))
    return output


def main():
    import torch
    from PIL import Image
    from torchvision.models.detection import (ssdlite320_mobilenet_v3_large, SSDLite320_MobileNet_V3_Large_Weights, maskrcnn_resnet50_fpn_v2, MaskRCNN_ResNet50_FPN_V2_Weights)
    from pycocotools.coco import COCO
    from pycocotools.cocoeval import COCOeval
    from pycocotools import mask as mask_utils
    p=argparse.ArgumentParser();p.add_argument('--images',required=True);p.add_argument('--annotations',required=True);p.add_argument('--model',choices=['ssd','maskrcnn'],required=True);p.add_argument('--out',required=True);a=p.parse_args()
    root=Path(a.images).resolve(); gt=COCO(a.annotations)
    ids=sorted(gt.getImgIds())
    if not ids:raise ValueError('Empty evaluation set')
    dev='cuda' if torch.cuda.is_available() else 'cpu'
    if a.model=='ssd':
        weights=SSDLite320_MobileNet_V3_Large_Weights.DEFAULT;net=ssdlite320_mobilenet_v3_large(weights=weights,score_thresh=0.)
    else:
        weights=MaskRCNN_ResNet50_FPN_V2_Weights.DEFAULT;net=maskrcnn_resnet50_fpn_v2(weights=weights,box_score_thresh=0.)
    mapping=category_map(weights.meta['categories'],gt.loadCats(gt.getCatIds()))
    cats=sorted(set(mapping.values()))
    if not cats:raise ValueError('No matching categories')
    net=net.to(dev).eval();times=[];boxes=[];masks=[]
    def sync():
        if dev=='cuda':torch.cuda.synchronize()
    with torch.inference_mode():
        for j,i in enumerate(ids):
            info=gt.loadImgs([i])[0];path=(root/info['file_name']).resolve()
            if not path.is_relative_to(root):raise ValueError('Image path escapes root')
            with Image.open(path) as raw: rgb=np.asarray(raw.convert('RGB')).copy()
            h,w=rgb.shape[:2]
            if (w,h)!=(info['width'],info['height']):raise ValueError('Annotation image dimensions mismatch')
            x=torch.from_numpy(rgb).permute(2,0,1).float().to(dev)/255
            if j==0:
                for _ in range(3):net([x])
            sync();start=time.perf_counter();pred=net([x])[0];sync();times.append(time.perf_counter()-start)
            pred={k:v.cpu().numpy() for k,v in pred.items()}
            rows=boxes_to_coco(pred,i,mapping,w,h)
            boxes.extend(row for _,row in rows)
            if a.model=='maskrcnn':
                for k,row in rows:
                    rle=mask_utils.encode(np.asfortranarray((pred['masks'][k,0]>=.5).astype(np.uint8)))
                    rle['counts']=rle['counts'].decode('ascii')
                    masks.append({key:row[key] for key in ('image_id','category_id','score')}|{'segmentation':rle})
    def evaluate(rows,kind):
        if not rows:
            # COCO.loadRes requires a nonempty result list; preserve true empty predictions.
            dt=COCO();dt.dataset={'images':gt.loadImgs(ids),'categories':gt.loadCats(cats),'annotations':[]};dt.createIndex()
        else:dt=gt.loadRes(rows)
        ev=COCOeval(gt,dt,kind);ev.params.imgIds=ids;ev.params.catIds=cats;ev.evaluate();ev.accumulate();ev.summarize()
        precision=ev.eval['precision'][0,:,:,0,-1]
        clean=lambda v:float(v) if v>=0 and np.isfinite(v) else None
        return {'map_50_95':clean(ev.stats[0]),'map_50':clean(ev.stats[1]),'per_category_ap50':{gt.cats[c]['name']:float(precision[:,k][precision[:,k]>=0].mean()) if (precision[:,k]>=0).any() else None for k,c in enumerate(cats)}}
    result={'model':a.model,'weights':str(weights),'device':dev,'images':len(ids),'evaluated_categories':[gt.cats[c]['name'] for c in cats],'bbox':evaluate(boxes,'bbox'),'inference_fps':1/np.mean(times),'inference_ms_p95':1000*np.percentile(times,95),'note':'Pretrained baseline, matching categories only. No target-device or tracking performance claimed. Model forward timer excludes disk decoding and result serialization.'}
    if a.model=='maskrcnn':
        if not any('segmentation' in ann for ann in gt.anns.values()):raise ValueError('Instance masks required for segm benchmark')
        result['segm']=evaluate(masks,'segm')
    out=Path(a.out);out.parent.mkdir(parents=True,exist_ok=True);out.write_text(json.dumps(result,indent=2,allow_nan=False));print(json.dumps(result,indent=2,allow_nan=False))
if __name__=='__main__':main()
