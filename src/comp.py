import cv2,numpy as np,sys
def over(b,p,o=1.):
    q=cv2.imread(p,-1).astype(np.float32)/255; q=cv2.resize(q,(b.shape[1],b.shape[0]),interpolation=cv2.INTER_CUBIC); a=np.clip(q[...,3:]*o,0,1); return b*(1-a)+q[...,:3]*a
