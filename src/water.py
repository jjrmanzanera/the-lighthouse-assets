# The sea in six states: wave trains, shelter behind the island, surf round the rocks, foam
import numpy as np
from fl import *
from terrain import D,P,GX0,GY0,GH
from scipy.ndimage import gaussian_filter
TR=np.array([.60,-.80])     # the swell comes from the west-south-west: from the upper left of the picture
# significant height, longest wave, chop, short sea, surf width, surf strength, whitecaps, ripple, wet line, how far foam drifts
ST=[dict(H=.09,lam=13,ch=.45,sh=.22,surf=1.1,fo=.26,wc=0.,rip=.20,wet=.45,far=5),
    dict(H=.36,lam=15,ch=.8,sh=.62,surf=2.0,fo=.46,wc=.0,rip=.55,wet=.75,far=10),
    dict(H=.85,lam=19,ch=1.0,sh=.95,surf=3.2,fo=.70,wc=.24,rip=.85,wet=1.25,far=17),
    dict(H=1.55,lam=24,ch=.86,sh=1.1,surf=4.8,fo=.90,wc=.60,rip=1.05,wet=2.2,far=25),
    dict(H=2.55,lam=29,ch=.72,sh=1.2,surf=7.0,fo=1.08,wc=1.05,rip=1.2,wet=3.4,far=34),
    dict(H=3.7,lam=35,ch=.62,sh=1.3,surf=9.4,fo=1.22,wc=1.45,rip=1.35,wet=4.8,far=44)]
def trains(s,seed=5):
    r=np.random.default_rng(seed); w=[]; lp=s['lam']; base=np.arctan2(TR[1],TR[0]); n=150
    lams=np.exp(np.linspace(np.log(lp*1.35),np.log(.40),n)); lams*=np.exp(r.normal(0,.02,n))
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
def flow(s,seed=61):
    # the drift of the surface: turned aside by the land, with eddies in the lee of every rock
    d,E,lee=fields(); g=gaussian_filter(D,3.); gy_,gx_=np.gradient(g,GH); m=np.hypot(gx_,gy_)+1e-6; nx,ny=gx_/m,gy_/m; w=np.exp(np.minimum(D,0)/6.); k=np.maximum(0,TR[0]*nx+TR[1]*ny)*w; U=TR[0]-nx*k*1.05; V=TR[1]-ny*k*1.05
    near=np.exp(np.minimum(D,0)/11.); p=np.stack([_X.ravel(),_Y.ravel(),0*_X.ravel()],1); psi=(fbm(p,.085,3,seed)*7.5+fbm(p,.21,3,seed+1)*2.4).reshape(D.shape)*(.45+1.5*near+1.2*lee); py,px=np.gradient(psi,GH); U=U*(1-.55*lee)+py; V=V*(1-.55*lee)-px; q=np.maximum(np.hypot(U,V),.25); f=np.minimum(1,1.6/q); return (U*f).astype(np.float32),(V*f).astype(np.float32),d,E,lee
from terrain import X as _X,Y as _Y
def make(i,x0=-68,x1=68,y0=-102,y1=140,h=.105,lod=1.,wakes=()):
    s=ST[i]; h=h*lod; xs=np.arange(x0,x1,h); ys=np.arange(y0,y1,h*1.25); X,Y=np.meshgrid(xs,ys); xy=np.stack([X.ravel(),Y.ravel()],1).astype(np.float32); N=len(xy); sm=lambda g:samp(xy,g,GX0,GY0,GH)
    U,V,d,E,lee=flow(s); sd=sm(d); ex=sm(E); le=sm(lee); p3=np.c_[xy,np.zeros(N)]; off=-sd; n1=fbm(p3,.055,3,201); n2=fbm(p3,.21,4,202); n3_=fbm(p3,.9,3,203); gust=smooth(-.16,.22,fbm(p3*[.7,1.,1],.040,4,211)+.12*n2)
    amp=(1-.74*le)*(.42+.58*smooth(0,9,off))*(1+.9*n1); shrt=(1-.48*le)*(.5+.5*smooth(0,5,off))*(.62+.76*gust)
    warp=1.6*n1*2+1.1*np.exp(-off/9.)*(1+ex)*2; w=trains(s); out=np.empty((N,4),np.float32); L.sea(N,a32(xy),len(w),w,a32(amp),a32(shrt),a32(warp),out)
    # surf in bands, and the wave that climbs the rock
    hit=np.clip(.60+.55*ex*np.exp(-off/40)+.5*n1,.20,1.15)*(1-.34*le); sw=s['surf']*(.55+.9*hit)*(1+1.1*n2); lam=2.6+.75*s['H']; ph=off/lam*2*np.pi+5*n1+2.2*n2; env=np.exp(-off/(sw*1.25))*smooth(-.5,1.2,off); run=np.clip(np.cos(ph),0,1)**2.2
    out[:,2]+=s['H']*.44*hit*env*(run-.25)+s['H']*.30*hit*np.exp(-np.maximum(off,0)/.9)*np.clip(.4+2*n2,0,1.2); z=out[:,2]; q=xy.copy(); q[:,0]+=out[:,0]*.9; q[:,1]+=out[:,1]*.9
    # foam is born at the rocks and on the crests, then the current carries it, tears it and lets it fade
    shore=np.exp(-np.maximum(off,0)/(sw*.62)); lines=env*run*(.5+1.0*np.clip(n2*2+.35,0,1)); born=(.32+.80*s['fo'])*(hit**.6)*(1.10*shore+.70*lines)
    ex2=np.clip(E,0,1); g2=np.exp(np.minimum(D,0)/(s['surf']*.42+.4))*(D<.9)*(.55+.70*ex2)*s['fo']; pn=np.stack([_X.ravel(),_Y.ravel(),0*_X.ravel()],1); g2=g2*np.clip(.62+2.3*fbm(pn,.16,4,221).reshape(D.shape),.05,1.3)
    drift,back=gather(q,g2.astype(np.float32),U,V,GX0,GY0,GH,int(s['far']*2.6),.55,s['far']*.62,14); tear=np.clip(.58+2.3*fbm(np.c_[back,0*off],.13,4,223)+.9*n2,0,1.15)
    trail=(1.62 if i>1 else 1.25)*np.maximum(drift,0)**.62*tear
    J=out[:,3].reshape(X.shape); sig=J.std()+1e-6; cap=smooth(1.0,2.5,J/sig); tail=gaussian_filter(cap,(10/lod,5/lod)); al=xy@np.array([[TR[0],-TR[1]],[TR[1],TR[0]]]); mw=fbm(p3,.10,3,209)*7; row=fbm(np.c_[al[:,0]*.050+.03*mw,al[:,1]*.30+.10*mw,0*off],1.,5,207); old=smooth(-.02,.38,row)*max(0,s['wc']-.40)*.60
    wc=s['wc']*(1-.88*le)*np.clip((1.2*cap+1.9*tail).ravel()*(.45+1.8*np.clip(n1+.25,0,1)*(.4+.9*gust)),0,1.35)+old*(1-.7*le)
    cov=np.maximum(np.minimum(born,1.02+.30*n2),np.maximum(trail,wc*.84)); cov=np.clip(cov+.20*np.minimum(born,trail)+.15*np.minimum(trail,wc),0,1.12)
    bl=.55*back+.45*q; web=np.clip(.44*lace(bl,.40,301)+.34*lace(back+[31,7],.92,302)+.22*lace(q+[3,17],1.9,303)+.24*n3_,0,1)
    for wk in wakes: # a boat or an animal belongs to the same water
        f,dz,flat=wk(q); cov=np.clip(np.maximum(cov*(1-.5*flat),f),0,1.12); z=z*(1-.75*flat)+dz
    foam=smooth(1.-cov,1.-cov+.32,web*.86+.14)*smooth(.02,.16,cov); veil=np.clip(cov*.48-.03,0,.50)*smooth(.08,.7,cov)*(1-foam); z=z+foam*(.02+.05*web)*(1+.30*s['H']); foam=foam*np.clip(.80+.55*n3_+.35*(web-.5),.42,1)
    # colour by depth: sand in the cove, kelp and pale rock under the clear water, blue-green in the deep
    cove=np.exp(-((q[:,0]-19)/9)**2-((q[:,1]+16)/9)**2); bed=np.maximum(off,0)*(.30+.24*n1)*(1-.45*cove)+.9*np.clip(n2+.1,0,1)*np.minimum(off,6)*.25+.12; t=np.exp(-bed/1.35)[:,None]; t2=np.exp(-bed/4.8)[:,None]
    deep=np.array([.0065,.0360,.0500]);mid=np.array([.0100,.0700,.0760]);rockb=np.array([.070,.130,.105]);sand=np.array([.150,.215,.165]); shal=rockb+(sand-rockb)*(np.clip(cove*1.3+1.6*n2*cove,0,1))[:,None]
    c=deep+(mid-deep)*t2; c=c+(shal-c)*t*.86; c*=(1+.50*n2*t2[:,0]+.42*n1)[:,None]; weed=smooth(.0,.22,fbm(p3,.55,4,205))*np.exp(-((off-2.4)/2.6)**2)*(1-.8*cove); c=c*(1-.62*weed[:,None])+np.array([.020,.030,.010])*.6*weed[:,None]
    crest=np.clip(z/(s['H']*.75+.05),0,1)[:,None]*np.clip(s['H'],0,1.7); c=c+np.array([.006,.052,.045])*crest*.85; mud=(max(0,s['H']-1.2)*.16)*np.exp(-off/12)[:,None]; c=c*(1-mud)+np.array([.060,.105,.090])*mud; c=c+(np.array([.17,.33,.31])-c)*veil[:,None]
    Vv=np.c_[q,z].astype(np.float32); ny,nx=X.shape; idx=np.arange(ny*nx).reshape(ny,nx); land=((sm(D)>5.)&(xy[:,0]<24)).reshape(ny,nx); F=np.stack([idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]],-1)[~(land[:-1,:-1]&land[1:,1:])]
    return dict(v=Vv,f=F.astype(np.int32),c=np.clip(c,.002,.6).astype(np.float32),foam=foam.astype(np.float32),gust=(.45+.95*gust).astype(np.float32),grid=(x0,y0,h,h*1.25,nx,ny))
def runup(i,v):
    # how high the sea throws itself up each rock, and the white water that runs back down
    s=ST[i]; d,E,lee=fields(); xy=v[:,:2]; e=samp(xy,E,GX0,GY0,GH); le=samp(xy,lee,GX0,GY0,GH); sdv=samp(xy,D,GX0,GY0,GH); p=np.c_[xy,v[:,2]]; n=fbm(p,.16,4,231); open_=np.clip(.35+.75*e,.12,1.05)*(1-.55*le); top=(s['wet']*(.55+.95*open_)*(1+1.5*n)).astype(np.float32)
    st=fbm(np.c_[xy*.95,v[:,2]*.16],1.,4,233)+.5*fbm(np.c_[xy*2.6,v[:,2]*.42],1.,3,234); h=s['wet']*.92*open_*(.6+1.9*np.clip(n+.12,0,1)); a=smooth(1.,.10,v[:,2]/np.maximum(h,.05))*smooth(-.02,.26,st)*np.clip((s['H']-.55)*.62,0,1)*(sdv<6)
    return top,np.clip(a,0,.95).astype(np.float32)
def spray(i,seed=33):
    # bursts of white water where a big sea meets rock that faces it: fine drops in a fan
    s=ST[i]; r=np.random.default_rng(seed); 
    if s['H']<.8: return None
    d,E,lee=fields(); ys,xs=np.where((D>-.9)&(D<.3)&(E>-.10)&(lee<.62)&(np.abs(_X-17)+np.abs(_Y+17)>11)); w=np.clip(E[ys,xs],0,1); V=[];S=[]; n=int(9+17*(s['H']-.8)); k=r.choice(len(ys),n,p=w/w.sum(),replace=False)
    gy_,gx_=np.gradient(gaussian_filter(D,4.),GH)
    for a in k:
        x=GX0+xs[a]*GH;y=GY0+ys[a]*GH; e=E[ys[a],xs[a]]; h=(1.0+1.95*s['H'])*(.38+.95*r.random()**1.6)*(.5+.5*e); m=int(6200*(h/4)**1.35)+500; nrm=-np.array([gx_[ys[a],xs[a]],gy_[ys[a],xs[a]]]); nrm/=np.linalg.norm(nrm)+1e-6; tan=np.array([-nrm[1],nrm[0]])
        jets=r.normal(0,1,(26,2)); j=r.integers(0,26,m); t=r.random(m)**.75; u=jets[j,0]*.62*h*(.45+.65*t)+r.normal(0,.13*h,m)*(.25+1.2*t); up=h*(t*(1-.42*t)*1.72)*(.30+.62*np.exp(-jets[j,0]**2*.8)+.22*np.abs(jets[j,1]))+r.normal(0,.09*h,m)*(.3+t); out=(.25+.30*t+.10*jets[j,1]*t)*h*.55+r.normal(0,.07*h,m)
        p=np.c_[x+nrm[0]*out+tan[0]*u,y+nrm[1]*out+tan[1]*u,up-.1]; p[:,:2]+=TR*(.35*t*t*h)[:,None]; V.append(p); S.append((.022+.070*r.random(m)**4)*(1.3-.6*t))
    P_=np.concatenate(V);S=np.concatenate(S); T=np.array([[1,1,1],[1,-1,-1],[-1,1,-1],[-1,-1,1]])*.75; Vv=(P_[:,None]+T[None]*S[:,None,None]).reshape(-1,3); F=(np.array([[0,1,2],[0,3,1],[0,2,3],[1,3,2]])[None]+np.arange(len(P_))[:,None,None]*4).reshape(-1,3); return Vv.astype(np.float32),F.astype(np.int32)
