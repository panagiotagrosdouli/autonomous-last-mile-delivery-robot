from pathlib import Path
import numpy as np
from PIL import Image
import torch
from torch.utils.data import Dataset
from .labels import CLASSES, IGNORE

class SegDataset(Dataset):
    def __init__(self,root,split,size=(512,1024)):
        root=Path(root)/split
        self.items=[(p,root/'masks'/f'{p.stem}.png') for p in sorted((root/'images').glob('*')) if p.suffix.lower() in ('.png','.jpg','.jpeg')]
        if not self.items or any(not m.is_file() for _,m in self.items):
            raise ValueError(f'No complete image/mask pairs in {root}')
        self.size=size; self.split=split
    def __len__(self): return len(self.items)
    def __getitem__(self,i):
        p,m=self.items[i]; h,w=self.size
        im=Image.open(p).convert('RGB').resize((w,h),Image.Resampling.BILINEAR)
        mask=Image.open(m).resize((w,h),Image.Resampling.NEAREST)
        x=np.array(im,dtype=np.float32)/255; y=np.array(mask,dtype=np.int64)
        if y.ndim!=2 or not np.isin(y,list(range(len(CLASSES)))+[IGNORE]).all():
            raise ValueError(f'Invalid class IDs: {m}')
        if self.split=='train':
            if torch.rand(())<.5: x=x[:,::-1].copy(); y=y[:,::-1].copy()
            brightness=float(torch.empty(1).uniform_(.8,1.2)); contrast=float(torch.empty(1).uniform_(.8,1.2))
            x=np.clip((x-.5)*contrast+.5,0,1); x=np.clip(x*brightness,0,1)
        x=(x-np.array([.485,.456,.406],dtype=np.float32))/np.array([.229,.224,.225],dtype=np.float32)
        return torch.from_numpy(x.transpose(2,0,1)),torch.from_numpy(y.copy())
