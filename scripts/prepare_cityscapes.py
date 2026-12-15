"""Convert official labelTrainIds masks; keep Cityscapes's official split.
The official test labels are not public. Use a held-out custom test set for evaluation."""
import argparse
from pathlib import Path
import shutil
import numpy as np
from PIL import Image
from training.labels import CITYSCAPES, CITYSCAPES_EXTENDED, IGNORE

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--extended',action='store_true'); p.add_argument('--source',required=True); p.add_argument('--out',required=True); a=p.parse_args()
    root=Path(a.source); out=Path(a.out); lut=np.full(256,IGNORE,dtype=np.uint8)
    if out.exists() and any(out.iterdir()): raise ValueError('Use an empty output to prevent mixed taxonomies')
    out.mkdir(parents=True,exist_ok=True)
    (out/'taxonomy.txt').write_text('extended16' if a.extended else 'legacy13')
    for k,v in (CITYSCAPES_EXTENDED if a.extended else CITYSCAPES).items(): lut[k]=v
    for split in ('train','val'):
        files=sorted((root/'leftImg8bit'/split).glob('*/*_leftImg8bit.png'))
        if not files: raise ValueError(f'No Cityscapes images in {split}')
        for image in files:
            stem=image.name.removesuffix('_leftImg8bit.png')
            label=root/'gtFine'/split/image.parent.name/(stem+'_gtFine_labelTrainIds.png')
            if not label.is_file(): raise FileNotFoundError(f'{label}; generate official labelTrainIds first')
            mask=np.asarray(Image.open(label))
            if mask.ndim!=2 or not np.isin(mask,list(range(19))+[255]).all(): raise ValueError(str(label))
            for sub in ('images','masks'): (out/split/sub).mkdir(parents=True,exist_ok=True)
            shutil.copyfile(image,out/split/'images'/(stem+'.png'))
            Image.fromarray(lut[mask]).save(out/split/'masks'/(stem+'.png'))
        print(split,len(files))
if __name__=='__main__': main()
