"""Offline pinhole checkerboard calibration. Supply real checkerboard images."""
import argparse,json
from pathlib import Path
import cv2
import numpy as np

def main():
    p=argparse.ArgumentParser(); p.add_argument('--images',required=True); p.add_argument('--cols',type=int,required=True); p.add_argument('--rows',type=int,required=True); p.add_argument('--square-m',type=float,required=True); p.add_argument('--out',required=True); a=p.parse_args()
    if min(a.cols,a.rows)<2 or a.square_m<=0: raise ValueError('Invalid checkerboard')
    pattern=(a.cols,a.rows); obj=np.zeros((a.cols*a.rows,3),np.float32); obj[:,:2]=np.mgrid[0:a.cols,0:a.rows].T.reshape(-1,2)*a.square_m
    points=[]; corners=[]; size=None
    for path in sorted(Path(a.images).iterdir()):
        im=cv2.imread(str(path),cv2.IMREAD_GRAYSCALE)
        if im is None: continue
        shape=im.shape[::-1]
        if size is not None and shape!=size: raise ValueError('Mixed resolutions')
        size=shape; ok,c=cv2.findChessboardCorners(im,pattern)
        if ok:
            points.append(obj.copy()); corners.append(cv2.cornerSubPix(im,c,(11,11),(-1,-1),(cv2.TERM_CRITERIA_EPS+cv2.TERM_CRITERIA_MAX_ITER,30,.001)))
    if len(points)<10: raise ValueError('Need at least ten successful diverse checkerboard views')
    rms,k,d,_,_=cv2.calibrateCamera(points,corners,size,None,None)
    Path(a.out).write_text(json.dumps({'width':size[0],'height':size[1],'K':k.tolist(),'D':d.ravel().tolist(),'rms_px':rms,'views':len(points)},indent=2))
if __name__=='__main__':main()
