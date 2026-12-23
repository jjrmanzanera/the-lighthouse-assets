# The island: plan, heights, volume, mesh and the colour of every point. Fixed seed: the island never changes.
import numpy as np, time
from fl import *
from scipy.interpolate import splprep, splev
from scipy.ndimage import distance_transform_edt, gaussian_filter
from matplotlib.path import Path as MP
GH=.25; GX0,GY0=-70.,-110.; GNX,GNY=561,1000
gx=GX0+np.arange(GNX)*GH; gy=GY0+np.arange(GNY)*GH; X,Y=np.meshgrid(gx,gy)
def poly(pts,s=2.):
    p=np.array(pts+[pts[0]],float); t,_=splprep(p.T,s=s,per=True); return np.array(splev(np.linspace(0,1,700),t)).T
main=[(-33,5),(-31,19),(-21,29),(-7,33),(6,28),(16,32),(25,24),(28,13),(38,11.5),(38.5,4.5),(28,3),(26,-6),(16,-9),(9.5,-14),(11,-22),(13,-29),(5,-34),(-7,-31),(-17,-35),(-27,-25),(-24.5,-13),(-34,-7)]
isles=[([(32,33),(38,31),(41,36),(36,41),(31,38)],15.5,'n'),([(43,24),(47,22),(48.5,26),(44.5,28)],5.5,'n'),([(-43,-17),(-39,-21),(-35.5,-17),(-39,-13)],2.6,'r'),([(-45,-28),(-42,-30.5),(-40,-27),(-43,-25)],1.3,'r'),([(27,-24),(31,-26),(33,-22),(29,-20)],1.7,'r'),([(37,-14),(40,-15.5),(41,-12),(38,-11)],.9,'r'),([(-42,17),(-38.5,15),(-37,20),(-41,22)],4.2,'n'),([(20,-34),(23,-35),(23.6,-32),(21,-31.4)],.6,'r')]
SITE=dict(tower=(-11,11.),house=(3.5,4.5),store=(-1.,-15.5),jetty=(16.,-16.5))
def plan():
    pts=np.stack([X.ravel(),Y.ravel()],1); wp=np.stack([X.ravel(),Y.ravel(),0*X.ravel()],1)
    wx=(fbm(wp,.09,4,3)*5.0+fbm(wp,.33,3,5)*1.6).reshape(X.shape); wy=(fbm(wp,.09,4,13)*5.0+fbm(wp,.33,3,15)*1.6).reshape(X.shape)
    q=np.stack([(X+wx).ravel(),(Y+wy).ravel()],1)
    def sd(p): m=MP(p).contains_points(q).reshape(X.shape); return (distance_transform_edt(m)-distance_transform_edt(~m))*GH
    D=sd(poly(main)); g=lambda x,y,a,b:np.exp(-((X-x)/a)**2-((Y-y)/b)**2)
    P=7.4+.06*(Y+5)-.085*X+7.2*g(-11,12,15,14)+4.6*g(-25,19,9,10)+2.6*g(8,24,12,8)-1.2*g(24,2,7,9)+6.3*g(33,8,8,9)
    P=P+2.2*g(-20,-27,10,8)
    P=P*1.16-.6; cove=np.hypot((X-17.5)/1.15,(Y+17.5)); low=1-smooth(2.,17.,cove); P=P*(1-low)+1.9*low
    P+= .9*fbm(wp,.055,3,41).reshape(X.shape)+.35*fbm(wp,.2,3,42).reshape(X.shape)
    # level ground under the buildings
    for (x,y),r,o in ((SITE['tower'],5.2,4.5),(SITE['house'],6.6,4.0),(SITE['store'],4.2,3.)):
        m=np.hypot(X-x,Y-y); lv=P[np.unravel_index(m.argmin(),m.shape)]; w=1-smooth(r,r+o,m); P=P*(1-w)+lv*w
    W=3.3+11*low+1.2*fbm(wp,.08,2,44).reshape(X.shape)
    for p,h,kind in isles:
        d=sd(poly(p,.3)); near=d>D; D=np.maximum(D,d)
        P=np.where(near,h if kind=='r' else h*1.0,P); W=np.where(near,2.6 if kind=='r' else 3.1 if h<10 else 5.2,W)
    P=gaussian_filter(P,1.2); D=gaussian_filter(D,1.0)
    return D.astype(np.float32),P.astype(np.float32),W.astype(np.float32)
D,P,W=plan()
def ground(x,y): return samp(np.stack([np.atleast_1d(x),np.atleast_1d(y)],1),HT,GX0,GY0,GH)
if __name__=='__main__':
    import sys
    from skimage.measure import marching_cubes
    h=float(sys.argv[1]) if len(sys.argv)>1 else .2
    x0,y0,z0=-50.,-42.,-2.4; nx,ny,nz=int(102/h),int(90/h),int(24.5/h); t=time.time()
    vol=np.empty((nz,ny,nx),np.float32); L.volume(nx,ny,nz,x0,y0,z0,h,D,P,W,GNX,GNY,GX0,GY0,GH,vol); print('volume',vol.shape,time.time()-t)
    # the top of the volume, as a height map
    top=(vol>0); zz=z0+h*np.arange(nz); hm=np.where(top.any(0),zz[nz-1-top[::-1].argmax(0)],-2.4).astype(np.float32); del top
    v,fc,_,_=marching_cubes(vol,0.); del vol; print('mc',len(v),len(fc),time.time()-t)
    v=np.stack([x0+v[:,2]*h,y0+v[:,1]*h,z0+v[:,0]*h],1).astype(np.float32); fc=fc.astype(np.int32)
    np.savez('geo/island_raw.npz',v=v,f=fc,hm=hm,hx0=x0,hy0=y0,hh=h,D=D,P=P)
    from PIL import Image
    a=(np.clip(hm/20,0,1)*255).astype(np.uint8)[::-1]; Image.fromarray(a).save('out/hm.png')
