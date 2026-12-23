# Colour of every point of the island, the turf and the flowers
import numpy as np
from fl import *
def normals(v,f):
    n=np.zeros_like(v); a=np.cross(v[f[:,1]]-v[f[:,0]],v[f[:,2]]-v[f[:,0]])
    for k in range(3):
        for c in range(3): n[:,c]+=np.bincount(f[:,k],a[:,c],len(v))
    return n/(np.linalg.norm(n,axis=1)[:,None]+1e-9)
def lerp(a,b,t): return a+(b-a)*t[:,None]
def path_dist(v):
    from arch import spline,PATH
    from scipy.spatial import cKDTree
    return cKDTree(spline(PATH,.2)).query(v[:,:2],distance_upper_bound=6)[0]
def paint(v,f,D,P,GX0,GY0,GH):
    n=normals(v,f); z=v[:,2]; nz=n[:,2]
    b1=fbm(v,.10,4,51); b2=fbm(v,.45,4,52); b3=fbm(v,1.7,3,53); b4=fbm(v,5.,2,54)
    d=samp(v[:,:2],D,GX0,GY0,GH); p=samp(v[:,:2],P,GX0,GY0,GH)
    s=.95*z+.24*v[:,0]-.10*v[:,1]+.55*b1*2; lay=s/1.05+.35*np.sin(s/1.05*1.7); li=np.floor(lay); lh=np.modf(np.abs(np.sin(li*12.9898)*43758.5453))[0]
    grey=np.array([.215,.222,.228]);warm=np.array([.30,.245,.205]);dark=np.array([.105,.112,.122]);pale=np.array([.40,.385,.35])
    c=lerp(np.tile(grey,(len(v),1)),warm,np.clip(lh*1.1-.25+b1*.9,0,1)*.85); c=lerp(c,dark,np.clip((lh-.62)*2.2,0,1)*.6); c=lerp(c,pale,np.clip(.35*b2+.9*b1+.10,0,1)*.65)
    seam=np.exp(-((lay-li-.98)/.05)**2)+np.exp(-((lay-li)/.05)**2); c*=(1-.42*np.clip(seam,0,1))[:,None]; c*=(1+.55*b3+.35*b4)[:,None]
    # hollows are dark, edges pale (laplacian of the mesh)
    nb=np.zeros_like(v);cnt=np.zeros(len(v))
    for a,b in((0,1),(1,2),(2,0)):
        for q in range(3): nb[:,q]+=np.bincount(f[:,a],v[f[:,b]][:,q],len(v))
        cnt+=np.bincount(f[:,a],minlength=len(v))
    cur=((v-nb/np.maximum(cnt,1)[:,None])*n).sum(1); 
    for _ in range(3):
        t=np.zeros(len(v)); 
        for a,b in((0,1),(1,2),(2,0)): t+=np.bincount(f[:,a],cur[f[:,b]],len(v))
        cur=.5*cur+.5*t/np.maximum(cnt,1)
    c*=(1+np.clip(cur*26,-.55,.55))[:,None]
    # lichen: sage and white high up, a thin orange belt over the splash line
    li1=smooth(.12,.30,b2+.25*b3)*smooth(3.5,7,z); c=lerp(c,np.array([.43,.44,.36]),li1*.55)
    li2=smooth(.10,.28,fbm(v,.8,4,61))*smooth(1.9,2.8,z)*(1-smooth(4.6,7.,z)); c=lerp(c,np.array([.42,.225,.05]),li2*.62)
    gu=smooth(.02,.3,b1+.3*b2)*smooth(8,13,z)*((v[:,0]>29)&(v[:,1]>25)); c=lerp(c,np.array([.66,.65,.60]),gu*.6)
    # turf where it can hold
    ed=smooth(1.0,3.4,d+1.6*b2+1.2*b1*2); ins=smooth(5,8,d); flat=smooth(.60-.34*ins,.80-.30*ins,nz+.12*b2+.05*b3); hi=smooth(2.0,3.1,z+.9*b2); on=(z>p*.62-.4)
    big=(v[:,0]<29)|(v[:,1]<20); g=ed*flat*hi*on*np.where(big,1,smooth(-.05,.2,b1))*np.where(p<3.0,np.where((np.abs(v[:,0]-17)<12)&(np.abs(v[:,1]+15)<12),1,0),1)
    pd=path_dist(v); trod=1-smooth(.55,1.25,pd+.5*b2+.25*b3); g=g*(1-trod)
    from terrain import SITE
    for k,r in(('tower',5.2),('store',2.6)): q=np.hypot(v[:,0]-SITE[k][0],v[:,1]-SITE[k][1]); g=g*smooth(r-.2,r+.8,q+1.0*b2)
    e1=np.array([.072,.200,.058]);e2=np.array([.140,.240,.064]);e3=np.array([.044,.145,.056]);e4=np.array([.27,.250,.105])
    gc=lerp(np.tile(e1,(len(v),1)),e2,np.clip(.5+1.9*b1+.7*b2,0,1)); gc=lerp(gc,e3,np.clip(-1.6*b1+.8*b2,0,1)*.7); gc=lerp(gc,e4,np.clip(smooth(.05,.32,fbm(v,.16,4,71)),0,1)*.55)
    gc*=(1+.5*b3)[:,None]; soil=np.array([.20,.165,.115]); c=lerp(c,soil*(1+.4*b3)[:,None],np.clip(trod,0,1)*smooth(.55,.8,nz)*.9*(z>1.4)); 
    moss=smooth(.05,.25,fbm(v,.6,3,81))*smooth(.35,.7,nz)*smooth(2.2,3.5,z)*(1-g); c=lerp(c,np.array([.085,.115,.030]),moss*.6)
    col=lerp(c,gc,g); return np.clip(col,.008,.9).astype(np.float32),g.astype(np.float32),n,gc.astype(np.float32)
def turf(v,f,g,n,gc,seed=7,count=330000):
    r=np.random.default_rng(seed); tri=v[f]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2; w=ar*(g[f].mean(1)>.5)*np.clip(g[f].mean(1),0,1); cs=np.cumsum(w); 
    k=np.searchsorted(cs,r.random(count)*cs[-1]); a=r.random((count,2)); m=a.sum(1)>1; a[m]=1-a[m]; q=tri[k]; p=q[:,0]+a[:,:1]*(q[:,1]-q[:,0])+a[:,1:]*(q[:,2]-q[:,0]); vi=f[k,0]
    nn=n[vi]; col=gc[vi]; b=fbm(p,.22,3,91); tall=smooth(-.05,.35,b+.5*fbm(p,.9,2,92)); from arch import SITE
    near=np.minimum(np.hypot(p[:,0]-SITE['house'][0],p[:,1]-SITE['house'][1])-6,np.hypot(p[:,0]-SITE['tower'][0],p[:,1]-SITE['tower'][1])-5.5); mown=1-smooth(0,4,near)
    ln=(.20+.42*tall*r.random(count)+.10*r.random(count))*(1-.5*mown)
    ang=r.random(count)*6.283; lean=r.normal(0,.35,(count,2))+np.array([.34,-.40])*(.5+tall)[:,None]   # combed by the south-westerlies
    side=np.stack([np.cos(ang),np.sin(ang),0*ang],1)*(.034+.03*r.random(count))[:,None]; up=nn*.45+np.array([0,0,.75]); up/=np.linalg.norm(up,axis=1)[:,None]
    mid=p+up*ln[:,None]*.55+np.c_[lean*ln[:,None]*.22,0*ang]; tip=p+up*ln[:,None]*.92+np.c_[lean*ln[:,None]*.75,0*ang]; p0=p-up*.05
    V=np.stack([p0-side,p0+side,mid+side*.7,mid-side*.7,tip],1).reshape(-1,3); i=np.arange(count)*5
    F=np.concatenate([np.stack([i,i+1,i+2],1),np.stack([i,i+2,i+3],1),np.stack([i+3,i+2,i+4],1)])
    tint=(1+r.normal(0,.20,count))[:,None]*col*np.array([1.1,1.12,1.0]); straw=(r.random(count)<.13+.2*tall*(b>.1)); tint[straw]=tint[straw]*.45+np.array([.34,.29,.14])*.65
    C=np.stack([tint*.6,tint*.6,tint*1.05,tint*1.05,tint*1.5],1).reshape(-1,3); return V.astype(np.float32),F.astype(np.int32),np.clip(C,.005,.8).astype(np.float32)
def flowers(v,f,g,n,D,GX0,GY0,GH,seed=9):
    # cushions of sea thrift near the edge, white campion, a few yellow vetch. Small domes of 7 points
    r=np.random.default_rng(seed); tri=v[f]; ok=(g[f].mean(1)>.55); d=samp(tri[:,0,:2],D,GX0,GY0,GH); ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2; c0=tri.mean(1)
    P=[];C=[];S=[]
    for cnt,fr,sd,lo,hi,col,sz in((4200,.34,101,.6,6.5,(.60,.26,.38),.095),(2200,.35,102,1.,12,(.78,.77,.72),.085),(1500,.28,103,2.,30,(.72,.50,.06),.075)):
        cl=smooth(.10,.26,fbm(c0,fr,3,sd)); w=ar*ok*cl*((d>lo)&(d<hi)); cs=np.cumsum(w); k=np.searchsorted(cs,r.random(cnt)*cs[-1]); a=r.random((cnt,2)); m=a.sum(1)>1;a[m]=1-a[m]; q=tri[k]
        P.append(q[:,0]+a[:,:1]*(q[:,1]-q[:,0])+a[:,1:]*(q[:,2]-q[:,0])+[0,0,.20]); C.append(np.array(col)*r.uniform(.65,1.25,(cnt,1))*np.r_[1,1,1]); S.append(sz*r.uniform(.7,1.4,cnt))
    P=np.concatenate(P);C=np.concatenate(C);S=np.concatenate(S); N=len(P); a=np.arange(6)*np.pi/3; ringv=np.c_[np.cos(a),np.sin(a),0*a]; dome=np.r_[ringv,ringv*.62+[0,0,.55],[[0,0,.8]]]
    V=(P[:,None]+dome[None]*S[:,None,None]).reshape(-1,3); t=[]
    for j in range(6): k=(j+1)%6; t+=[[j,k,6+k],[j,6+k,6+j],[6+j,6+k,12]]
    F=(np.array(t)[None]+np.arange(N)[:,None,None]*13).reshape(-1,3); return V.astype(np.float32),F.astype(np.int32),np.repeat(np.clip(C,0,.9),13,0).astype(np.float32)
if __name__=='__main__':
    import time; t=time.time(); q=np.load('geo/island_raw.npz'); from terrain import GX0,GY0,GH
    v,f=q['v'],q['f']; keep=(v[f][:,:,2].max(1)>-1.3); f=f[keep]; u,inv=np.unique(f,return_inverse=True); v=v[u]; f=inv.reshape(-1,3).astype(np.int32)
    col,g,n,gc=paint(v,f,q['D'],q['P'],GX0,GY0,GH); T=turf(v,f,g,n,gc); Fl=flowers(v,f,g,n,q['D'],GX0,GY0,GH)
    np.savez('geo/island.npz',v=v,f=f,col=col,g=g,tv=T[0],tf=T[1],tc=T[2],fv=Fl[0],ff=Fl[1],fc=Fl[2]); print(len(v),len(f),len(T[1]),len(Fl[1]),time.time()-t)
