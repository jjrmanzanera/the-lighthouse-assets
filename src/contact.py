import numpy as np,cv2,sys
from develop import tone,C
d=np.load(sys.argv[1]); g={k:d[k].astype(np.float32) for k in d.files}
def mix(exp,**w): return tone(sum(g[k]*np.array(c,np.float32) for k,c in w.items()),exp)
P=[mix(1.,sky=(.34,.46,.62),s3=(2.1,1.8,1.45)),mix(1.,sky=(.36,.48,.66),s4=(2.2,2.1,1.9)),mix(1.,sky=(.34,.44,.60),s5=(2.2,1.95,1.55)),
   mix(1.,sky=(.36,.38,.50),s7=(3.2,1.45,.55)),mix(1.,sky=(.40,.40,.50),s1=(2.2,1.2,.62)),mix(1.,sky=(.60,.65,.70)),
   mix(1.,sky=(.030,.052,.10),moon=(.12,.16,.24),lamp=(1.3,.85,.4),win=(1.3,.75,.3)),mix(1.,sky=(.012,.022,.045),lamp=(1.3,.85,.4),win=(1.3,.75,.3))]
r=[np.hstack(P[:4]),np.hstack(P[4:])]; im=(np.clip(np.vstack(r),0,1)*255).astype(np.uint8)[...,::-1]; cv2.imwrite(sys.argv[2],im,[cv2.IMWRITE_JPEG_QUALITY,92])

if len(sys.argv)>3:
    for i in sys.argv[3].split(','): cv2.imwrite(sys.argv[2].replace('.jpg','_%s.jpg'%i),(np.clip(P[int(i)],0,1)*255).astype(np.uint8)[...,::-1],[cv2.IMWRITE_JPEG_QUALITY,93])
