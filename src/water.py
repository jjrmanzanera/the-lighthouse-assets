# The sea in six states: wave trains, shelter behind the island, surf round the rocks, foam
import numpy as np
from fl import *
from terrain import D,P,GX0,GY0,GH
from scipy.ndimage import gaussian_filter
TR=np.array([.60,-.80])     # the swell comes from the west-south-west: from the upper left of the picture
# significant height, longest wave, chop, short sea, surf width, surf strength, whitecaps, ripple, wet line
ST=[dict(H=.16,lam=15,ch=.5,sh=.35,surf=1.5,fo=.34,wc=0.,rip=.35,wet=.55),
    dict(H=.42,lam=16,ch=.8,sh=.65,surf=2.2,fo=.50,wc=.0,rip=.6,wet=.8),
    dict(H=.85,lam=19,ch=1.0,sh=.9,surf=3.2,fo=.68,wc=.22,rip=.85,wet=1.2),
    dict(H=1.45,lam=23,ch=.85,sh=1.05,surf=4.6,fo=.84,wc=.55,rip=1.,wet=1.9),
    dict(H=2.2,lam=27,ch=.72,sh=1.15,surf=6.6,fo=1.0,wc=.95,rip=1.1,wet=2.7),
    dict(H=3.0,lam=32,ch=.62,sh=1.2,surf=8.6,fo=1.12,wc=1.25,rip=1.2,wet=3.6)]
def trains(s,seed=5):
    r=np.random.default_rng(seed); w=[]; lp=s['lam']; base=np.arctan2(TR[1],TR[0]); n=96
    lams=np.exp(np.linspace(np.log(lp*1.35),np.log(.62),n)); lams*=np.exp(r.normal(0,.02,n))
    for l in lams:
        k=2*np.pi/l; kp=2*np.pi/lp; e=k**-3.*np.exp(-1.25*(kp/k)**2)   # Phillips/JONSWAP shape in k, 1-D
        sp=.16+.62*(1-np.exp(-max(0,k/kp-1)*.35)); a=base+r.normal(0,sp); w.append([k*np.cos(a),k*np.sin(a),np.sqrt(e*k),r.uniform(0,6.283),s['ch']])
    w=np.array(w); w[:,2]*=s['H']/4/np.sqrt((w[:,2]**2).sum()/2); short=np.linalg.norm(w[:,:2],axis=1)>1.2; w[short,2]*=1.25; w[short,4]*=.75; return w.astype(np.float32)
def fields():
    d=gaussian_filter(D,2.); gy_,gx_=np.gradient(gaussian_filter(D,6.),GH); m=np.hypot(gx_,gy_)+1e-6; E=(gx_*TR[0]+gy_*TR[1])/m     # 1: the swell hits here. -1: lee
    # shelter: march from each place toward the weather; land in the way takes the swell
    from scipy.ndimage import shift
    land=(D>0).astype(np.float32); acc=np.zeros_like(land)
    for t in np.arange(1,46,1.5): acc=np.maximum(acc,shift(land,(TR[1]*t/GH,TR[0]*t/GH),order=1)*np.exp(-t/34))
    lee=gaussian_filter(acc,9); return d,E,lee
def make(i,x0=-64,x1=64,y0=-98,y1=128,h=.105,lod=1.):
    s=ST[i]; h=h*lod; xs=np.arange(x0,x1,h); ys=np.arange(y0,y1,h*1.25); X,Y=np.meshgrid(xs,ys); xy=np.stack([X.ravel(),Y.ravel()],1).astype(np.float32); N=len(xy)
    d,E,lee=fields(); sd=samp(xy,d,GX0,GY0,GH); ex=samp(xy,E,GX0,GY0,GH); le=samp(xy,lee,GX0,GY0,GH); p3=np.c_[xy,np.zeros(N)]; off=-sd
    n1=fbm(p3,.055,3,201); n2=fbm(p3,.21,4,202); n3_=fbm(p3,.9,3,203)
    amp=(1-.72*le)*(.45+.55*smooth(0,9,off))*(1+.75*n1); shrt=(1-.45*le)*(.55+.45*smooth(0,5,off))*(1+1.3*n1)
    warp=1.6*n1*2+1.1*np.exp(-off/9.)*(1+ex)*2
    w=trains(s); out=np.empty((N,4),np.float32); L.sea(N,a32(xy),len(w),w,a32(amp),a32(shrt),a32(warp),out)
    # surf: crests that run in parallel to the shore, stronger where the swell hits
    hit=np.clip(.62+.50*ex*np.exp(-off/40)+.5*n1,.22,1.1)*(1-.30*le); sw=s['surf']*(.55+.9*hit)*(1+1.1*n2)
    lam=2.6+.75*s['H']+.0; ph=off/lam*2*np.pi+5*n1+2.2*n2; env=np.exp(-off/(sw*1.25))*smooth(-.5,1.2,off)
    run=np.clip(np.cos(ph),0,1)**2.2; out[:,2]+=s['H']*.42*hit*env*(run-.25); 
    z=out[:,2]; q=xy.copy(); q[:,0]+=out[:,0]*.9; q[:,1]+=out[:,1]*.9
    # foam: how much of the web shows
    shore=np.exp(-np.maximum(off,0)/(sw*.62)); lines=env*run*(.55+1.0*np.clip(n2*2+.35,0,1)); belt=np.exp(-((off-sw*1.15)/(sw*.75))**2)
    cov=(.35+.75*s['fo'])*(hit**.6)*(1.12*shore+.74*lines+.34*belt*np.clip(.5+2.2*n2,0,1))
    trail=np.exp(-np.maximum(off,0)/(sw*4.2))*np.clip(.18+1.7*n1+.9*n2,0,1)*s['fo']*.62*hit
    cov=np.maximum(cov,trail)
    # whitecaps: where the surface is squeezed, with a tail behind the crest
    J=out[:,3].reshape(X.shape); sig=J.std()+1e-6; cap=smooth(1.05,2.7,J/sig); tail=gaussian_filter(cap,(9/lod,5/lod)); 
    old=.75*smooth(.10,.42,fbm(np.c_[xy@np.array([[TR[0],-TR[1]],[TR[1],TR[0]]])*np.array([.35,1.]),0*off],.17,4,207))
    wc=s['wc']*(1-.85*le)*np.clip((1.15*cap+1.7*tail).ravel()*(.55+1.6*np.clip(n1+.25,0,1))+old*max(0,s['wc']-.25)*.75,0,1.3); cov=np.clip(np.maximum(np.minimum(cov,.98+.30*n2),wc*.80)+.18*np.minimum(cov,wc),0,1.10)
    web=.62*lace(q,.42,301)+.38*lace(q+[31,7],.98,302); web=np.clip(web+.22*n3_,0,1)
    foam=smooth(1.-cov,1.-cov+.34,web*.86+.14)*smooth(0.02,.16,cov); veil=np.clip(cov*.42-.04,0,.42)*smooth(.1,.7,cov)*(1-foam)      # milky water with air in it
    z=z+foam*(.03+.05*web)*(1+.35*s['H']); foam=foam*np.clip(.80+.55*n3_+.35*(web-.5),.45,1)
    # colour of the water by its depth
    bed=np.maximum(off,0)*(.30+.22*n1)+.9*np.clip(n2+.1,0,1)*np.minimum(off,6)*.25+.15; t=np.exp(-bed/1.25)[:,None]; t2=np.exp(-bed/4.2)[:,None]
    deep=np.array([.0075,.0390,.0530]);mid=np.array([.0110,.0700,.0770]);shal=np.array([.085,.165,.135]); c=deep+(mid-deep)*t2; c=c+(shal-c)*t*.80; c*=(1+.55*n2*t2[:,0]+.35*n1)[:,None]
    weed=smooth(.02,.25,fbm(p3,.55,4,205))*np.exp(-((off-2.2)/2.4)**2); c=c*(1-.55*weed[:,None])+np.array([.022,.030,.012])*.55*weed[:,None]     # kelp on the rocks below
    crest=np.clip(z/(s['H']*.75+.05),0,1)[:,None]*np.clip(s['H'],0,1.6); c=c+np.array([.006,.050,.044])*crest*.75
    c=c+(np.array([.20,.36,.34])-c)*veil[:,None]
    V=np.c_[q,z].astype(np.float32); ny,nx=X.shape; idx=np.arange(ny*nx).reshape(ny,nx); land=((samp(xy,D,GX0,GY0,GH)>5.)&(xy[:,0]<24)).reshape(ny,nx); F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1)[~(land[:-1,:-1]&land[1:,1:])]
    # places where a big sea breaks on the rocks, for the spray
    return dict(v=V,f=F.astype(np.int32),c=np.clip(c,.002,.6).astype(np.float32),foam=foam.astype(np.float32),hit=(hit*np.exp(-np.abs(off-.4)/1.2)).astype(np.float32))

def spray(i,seed=33):
    # bursts of white water where a big sea meets rock that faces it: fine drops in a fan
    s=ST[i]; r=np.random.default_rng(seed); 
    if s['H']<1.2: return None
    d,E,lee=fields(); ys,xs=np.where((D>-.9)&(D<.3)&(E>-.15)&(lee<.6)); w=np.clip(E[ys,xs],0,1); V=[];S=[]; n=int(12+14*(s['H']-1.2)); k=r.choice(len(ys),n,p=w/w.sum(),replace=False)
    gy_,gx_=np.gradient(gaussian_filter(D,4.),GH)
    for a in k:
        x=GX0+xs[a]*GH;y=GY0+ys[a]*GH; e=E[ys[a],xs[a]]; h=(1.6+1.7*s['H'])*(.45+.8*r.random())*(.5+.5*e); m=int(5200*(h/4)**1.5)+500; nrm=-np.array([gx_[ys[a],xs[a]],gy_[ys[a],xs[a]]]); nrm/=np.linalg.norm(nrm)+1e-6; tan=np.array([-nrm[1],nrm[0]])
        jets=r.normal(0,1,(9,2)); j=r.integers(0,9,m); t=r.random(m)**.75; u=jets[j,0]*.42*h*(.35+.65*t)+r.normal(0,.10*h,m)*(.3+t); up=h*(t*(1-.42*t)*1.72)*(.62+.38*np.exp(-jets[j,0]**2))+r.normal(0,.05*h,m); out=(.25+.30*t+.10*jets[j,1]*t)*h*.55+r.normal(0,.07*h,m)
        p=np.c_[x+nrm[0]*out+tan[0]*u,y+nrm[1]*out+tan[1]*u,up-.1]; p[:,:2]+=TR*(.35*t*t*h)[:,None]; V.append(p); S.append((.035+.075*r.random(m)**3)*(1.25-.5*t))
    P_=np.concatenate(V);S=np.concatenate(S); T=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])*.75; Vv=(P_[:,None]+T[None]*S[:,None,None]).reshape(-1,3); F=(np.array([[0,1,2],[0,3,1],[0,2,3],[1,3,2]])[None]+np.arange(len(P_))[:,None,None]*4).reshape(-1,3); return Vv.astype(np.float32),F.astype(np.int32)
