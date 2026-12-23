# Cut-outs of boats and animals in each light
import sys,os,numpy as np,cv2,glob
from develop import load,tone
from grade import MOODS,LC,K,W3
KEYS=['dawn','morning','noonlow','noonhigh','afternoon','golden','sunset','overcast','dim','blue','night0','night2']
def grade(path,mood,out=None,size=.5):
    c=load(path); g=lambda n:np.stack([c['ViewLayer.%s.%s'%(n,q)] for q in 'RGB'],-1); A=np.clip(c['ViewLayer.Combined.A'],0,1); m=MOODS[mood]; z,h=m['sky']; L=g('Combined_sky')*(z*.8+h*.2)
    for k,s in m['sun'].items(): L=L+np.minimum(g('Combined_'+k),6)*s
    L=np.nan_to_num(L)*(.62 if mood[:5]=='night' else .85 if mood in('blue','dim') else .90); win=np.nan_to_num(c['ViewLayer.window.X'])[...,None]; lam=np.nan_to_num(c['ViewLayer.lamp.X'])[...,None]; ex=m['ex']; lit=m['win']
    L=L*(1-win*min(1,lit*1.3))+win*LC*lit*3.2/ex+lam*K(1.6,1.3,.8)*m['lamp']*6/ex
    a=m['h']*.6; L=L*(1-a)+m['hz']*a*A[...,None]
    if lam.max()>.2 and m['lamp']>.2: q=cv2.GaussianBlur(lam[...,0].astype(np.float32),(0,0),9); q=q/q.max(); L=L+q[...,None]*K(1.,.7,.35)*m['lamp']*.55/ex; A=np.maximum(A,q*.65*m['lamp'])
    f=lambda x:cv2.resize(x.astype(np.float32),None,fx=size,fy=size,interpolation=cv2.INTER_AREA); L,A=f(L),f(A); u=L/np.maximum(A,.02)[...,None]; im=tone(u.astype(np.float32),ex); return np.clip(im,0,1),A
def save(p,im,A):
    q=np.dstack([im[...,::-1],A]); q[A<.012]=0; cv2.imwrite(p,(q*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,9])
if __name__=='__main__':
    F=sorted(glob.glob('life/*.exr')); T=[]
    for m in sys.argv[2].split(','):
        row=[]
        for f in F:
            im,A=grade(f,m,size=.75); bg=np.array(dict(noonhigh=(.10,.32,.38),night0=(.02,.04,.09),night2=(.03,.07,.13),golden=(.2,.27,.25)).get(m,(.25,.35,.38))); im=im*A[...,None]+bg*(1-A[...,None]); c=np.full((330,470,3),bg); s=min(1,330/im.shape[0],470/im.shape[1]); im=cv2.resize(im,None,fx=s,fy=s,interpolation=cv2.INTER_AREA); c[:im.shape[0],:im.shape[1]]=im; row.append(c)
        while len(row)%6: row.append(row[0]*0)
        T+= [np.hstack(row[i:i+6]) for i in range(0,len(row),6)]
    cv2.imwrite(sys.argv[1],(np.vstack(T)[...,::-1]*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,90])
