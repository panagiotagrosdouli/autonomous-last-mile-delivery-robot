from pathlib import Path
import numpy as np
from PIL import Image
import torch
from torch.utils.data import Dataset
from .labels import CLASSES, IGNORE

class SegDataset(Dataset):
    def __init__(self,root,split,size=(512,1024),keep_aspect=False,scale=(1.,1.)):
        root=Path(root)/split
        self.items=[(p,root/'masks'/f'{p.stem}.png') for p in sorted((root/'images').glob('*')) if p.suffix.lower() in ('.png','.jpg','.jpeg')]
        if not self.items or any(not m.is_file() for _,m in self.items):
            raise ValueError(f'No complete image/mask pairs in {root}')
        self.size=size; self.split=split; self.keep_aspect=keep_aspect; self.scale=scale
    def __len__(self): return len(self.items)
    def place(self,im,mask):
        """Resize without distortion, then crop or pad to the network size. Padding is ignored."""
        h,w=self.size;f=min(h/im.height,w/im.width)
        if self.split=='train':f*=float(torch.empty(1).uniform_(*self.scale))
        nw,nh=max(1,round(im.width*f)),max(1,round(im.height*f))
        a=np.array(im.resize((nw,nh),Image.Resampling.BILINEAR),dtype=np.float32)/255
        b=np.array(mask.resize((nw,nh),Image.Resampling.NEAREST),dtype=np.int64)
        def cut(n,size):
            if self.split!='train':return max(0,(n-size)//2),max(0,(size-n)//2)
            r=float(torch.rand(()));return int(r*(max(0,n-size)+.999)),int(r*(max(0,size-n)+.999))
        sy,dy=cut(nh,h);sx,dx=cut(nw,w);ch,cw=min(nh,h),min(nw,w)
        x=np.empty((h,w,3),np.float32);x[:]=(.485,.456,.406);y=np.full((h,w),IGNORE,np.int64)
        if b.ndim!=2:raise ValueError('Mask must have one channel')
        x[dy:dy+ch,dx:dx+cw]=a[sy:sy+ch,sx:sx+cw];y[dy:dy+ch,dx:dx+cw]=b[sy:sy+ch,sx:sx+cw]
        return x,y
    def __getitem__(self,i):
        p,m=self.items[i]; h,w=self.size
        im=Image.open(p).convert('RGB');mask=Image.open(m)
        if self.keep_aspect: x,y=self.place(im,mask)
        else:
            x=np.array(im.resize((w,h),Image.Resampling.BILINEAR),dtype=np.float32)/255
            y=np.array(mask.resize((w,h),Image.Resampling.NEAREST),dtype=np.int64)
        if y.ndim!=2 or not np.isin(y,list(range(len(CLASSES)))+[IGNORE]).all():
            raise ValueError(f'Invalid class IDs: {m}')
        if self.split=='train':
            if torch.rand(())<.5: x=x[:,::-1].copy(); y=y[:,::-1].copy()
            brightness=float(torch.empty(1).uniform_(.8,1.2)); contrast=float(torch.empty(1).uniform_(.8,1.2))
            x=np.clip((x-.5)*contrast+.5,0,1); x=np.clip(x*brightness,0,1)
        x=(x-np.array([.485,.456,.406],dtype=np.float32))/np.array([.229,.224,.225],dtype=np.float32)
        return torch.from_numpy(x.transpose(2,0,1)),torch.from_numpy(y.copy())
