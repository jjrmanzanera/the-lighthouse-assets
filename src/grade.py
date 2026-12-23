# 2.0. The hour, the sky, the air and the season. The sea mirrors a sky of its own for each mood; fog and beams are marched through space
import ctypes; ctypes.CDLL('/usr/local/lib/libtbb.so.12',mode=ctypes.RTLD_GLOBAL)
import numpy as np,cv2,sys,os
from fl import *
from fl import L as CL
from scene import project,AZ,sun_dir,cam_basis,ELEV,AIM,DIST
from develop import tone
W3=np.array([.2126,.7152,.0722],np.float32); LAMP=(-11.,11.,45.36); K=lambda r,g,b:np.array([r,g,b],np.float32); LC=K(1.34,.86,.40)
def fld(x,y,f,o,s): return fbm(np.stack([x.ravel(),y.ravel(),np.zeros(x.size)],1),f,o,s).reshape(x.shape)
def blur(a,s):
    k=max(1,int(s/5)); a=np.ascontiguousarray(a,np.float32)
    if k==1: return cv2.GaussianBlur(a,(0,0),s)
    q=cv2.resize(a,None,fx=1/k,fy=1/k,interpolation=cv2.INTER_AREA); return cv2.resize(cv2.GaussianBlur(q,(0,0),s/k),(a.shape[1],a.shape[0]),interpolation=cv2.INTER_LINEAR)
# sky: zenith, horizon away from the sun, horizon under the sun; glow (colour, tightness); clouds (cover, light colour, dark colour)
def M(z,h,hs,az=264,el=6,glow=None,cl=None,amb=None,sun={},ex=1.,lamp=0.,win=0.,hz=None,h_=.3,sat=1.,con=1.,refl=1.,**k): return dict(z=z,h=h,hs=hs,az=az,el=el,glow=glow,cl=cl,amb=z*.62+h*.38 if amb is None else amb,sun=sun,ex=ex,lamp=lamp,win=win,hz=h if hz is None else hz,hk=h_,sat=sat,con=con,refl=refl,**k)
MOODS={
 'dawn':M(K(.15,.32,.62),K(.46,.50,.70),K(.86,.60,.62),az=265,glow=[(K(.34,.15,.17),5.)],cl=(.10,K(1.15,.80,.72),K(.36,.42,.60)),amb=K(.27,.40,.60),sun=dict(s1=K(4.0,1.85,.86)),ex=1.20,sea=K(1.05,1.45,1.6),lamp=.12,win=.16,hz=K(.46,.50,.64),h_=.40,con=1.05),
 'morning':M(K(.16,.34,.70),K(.52,.68,.86),K(.52,.68,.86),amb=K(.30,.44,.64),cl=(.0,K(1.1,1.1,1.1),K(.6,.66,.74)),sun=dict(s2=K(3.3,2.72,2.0)),ex=1.10,hz=K(.50,.62,.75),h_=.16,con=1.08,sat=1.06),
 'noonlow':M(K(.17,.34,.68),K(.56,.68,.82),K(.70,.74,.80),az=178,el=16,amb=K(.30,.42,.60),sun=dict(s3=K(3.4,2.62,1.82)),ex=1.20,hz=K(.54,.62,.72),h_=.20,con=1.06),
 'noonhigh':M(K(.14,.33,.72),K(.46,.66,.90),K(.46,.66,.90),amb=K(.29,.44,.66),sun=dict(s4=K(2.95,2.74,2.42)),ex=1.04,hz=K(.48,.64,.80),h_=.12,con=1.08,sat=1.05),
 'afternoon':M(K(.17,.33,.64),K(.58,.68,.80),K(.95,.86,.72),az=236,el=26,glow=[(K(.7,.5,.3),5.)],amb=K(.30,.41,.60),sun=dict(s5=K(3.5,2.75,1.86)),ex=1.12,hz=K(.62,.64,.66),h_=.22,con=1.06),
 'golden':M(K(.13,.31,.64),K(.44,.54,.68),K(1.55,.98,.52),az=252,el=11,glow=[(K(1.5,.80,.30),6.),(K(3.2,1.9,.8),40.)],cl=(.14,K(1.9,1.25,.70),K(.52,.46,.52)),amb=K(.27,.38,.57),sun=dict(s6=K(5.0,2.65,1.08),glow=K(.36,.20,.09)),ex=1.26,sea=K(1.05,1.55,1.75),base=.05,lamp=.12,win=.30,hz=K(.56,.56,.56),h_=.26,con=1.08,sat=1.06,lift=1.25),
 'sunset':M(K(.10,.20,.50),K(.34,.34,.60),K(2.1,.86,.38),az=265,el=4,glow=[(K(1.6,.56,.22),3.2),(K(4.2,1.7,.55),26.)],cl=(.30,K(2.3,.86,.50),K(.34,.26,.42)),amb=K(.23,.28,.50),sun=dict(s7=K(5.6,1.95,.62),glow=K(.62,.25,.13)),ex=1.32,sea=K(1.1,1.35,1.75),base=.06,lamp=.70,win=.75,hz=K(.50,.38,.50),h_=.34,con=1.10,sat=1.08,lift=1.35),
 'overcast':M(K(.74,.80,.86),K(.92,.95,.97),K(.95,.97,.98),cl=(.55,K(1.02,1.05,1.08),K(.50,.56,.62)),amb=K(.40,.44,.47),soft=K(.62,.67,.70),ex=1.18,win=.12,hz=K(.70,.75,.78),h_=.26,sat=.94,con=1.10),
 'rain':M(K(.44,.50,.56),K(.62,.67,.71),K(.64,.69,.72),cl=(.62,K(.80,.84,.88),K(.26,.31,.36)),amb=K(.30,.345,.38),soft=K(.34,.38,.41),ex=1.50,lamp=.45,win=.55,hz=K(.42,.47,.505),h_=.50,sat=.90,con=1.16,wet=1,drops=.5,lift=1.4),
 'storm':M(K(.23,.28,.33),K(.46,.51,.54),K(.60,.62,.60),cl=(.80,K(.72,.76,.78),K(.10,.125,.15)),amb=K(.20,.24,.275),soft=K(.20,.235,.26),ex=1.74,lamp=1.0,win=.70,hz=K(.27,.31,.335),h_=.62,sat=.86,con=1.24,wet=1,drops=1.,band=.62,lift=1.75),
 'dim':M(K(.16,.23,.34),K(.30,.36,.45),K(.36,.38,.44),cl=(.55,K(.44,.50,.60),K(.12,.16,.23)),amb=K(.17,.225,.31),soft=K(.11,.15,.20),ex=1.95,lamp=.95,win=.95,hz=K(.21,.26,.335),h_=.70,sat=.96,con=1.04),
 'dimrain':M(K(.12,.17,.25),K(.23,.28,.35),K(.25,.29,.36),cl=(.65,K(.34,.40,.48),K(.07,.10,.15)),amb=K(.135,.18,.245),soft=K(.07,.095,.13),ex=2.25,lamp=1.0,win=1.0,hz=K(.145,.18,.235),h_=.60,sat=.92,con=1.14,wet=1,drops=.6,lift=1.5),
 'fog':M(K(.80,.85,.88),K(.90,.93,.94),K(.92,.94,.94),amb=K(.42,.45,.47),soft=K(.50,.53,.55),ex=1.08,lamp=.60,win=.40,hz=K(.74,.785,.81),h_=0,sat=.92,wet=.6,fog=(.037,13.,1.3,.16),con=1.10),
 'fogdim':M(K(.24,.31,.42),K(.33,.39,.48),K(.36,.40,.47),amb=K(.17,.215,.29),soft=K(.12,.155,.205),ex=1.80,lamp=1.15,win=1.0,hz=K(.255,.315,.405),h_=0,sat=.95,wet=.6,fog=(.037,13.,1.3,.16),con=1.10),
 'blue':M(K(.055,.13,.34),K(.22,.27,.46),K(.66,.40,.40),az=275,el=1,glow=[(K(.40,.17,.12),3.)],cl=(.12,K(.40,.32,.42),K(.08,.12,.24)),amb=K(.095,.17,.33),ex=2.15,lamp=1.0,win=1.0,hz=K(.15,.20,.34),h_=.45,sat=1.05,con=1.06),
 'night0':M(K(.012,.030,.078),K(.034,.064,.130),K(.040,.068,.130),amb=K(.030,.060,.128),sea=K(1.3,1.6,1.7),ex=3.7,lamp=.66,win=.62,hz=K(.020,.040,.090),h_=.30,con=1.08,stars=1),
 'night1':M(K(.016,.036,.090),K(.042,.076,.150),K(.050,.082,.150),az=256,el=37,amb=K(.030,.060,.128),sun=dict(moon=K(.13,.185,.29)),sea=K(1.2,1.4,1.5),ex=3.1,lamp=.62,win=.62,hz=K(.026,.050,.108),h_=.30,con=1.08,glit=.55,lift=1.5),
 'night2':M(K(.022,.050,.120),K(.055,.098,.185),K(.075,.115,.20),az=256,el=37,glow=[(K(.16,.22,.32),10.)],cl=(.10,K(.26,.32,.44),K(.03,.055,.11)),amb=K(.032,.066,.140),sun=dict(moon=K(.40,.52,.76)),ex=1.95,lamp=.70,win=.66,hz=K(.042,.074,.145),h_=.34,con=1.10,glit=1.,lift=1.65),
 'nightcloud':M(K(.026,.040,.066),K(.050,.072,.105),K(.052,.074,.106),cl=(.60,K(.080,.105,.145),K(.012,.020,.036)),amb=K(.036,.060,.100),sea=K(1.2,1.4,1.5),ex=3.4,lamp=.68,win=.64,hz=K(.030,.044,.070),h_=.60,con=1.05),
 'nightrain':M(K(.018,.029,.050),K(.036,.053,.080),K(.038,.055,.082),cl=(.65,K(.055,.074,.105),K(.008,.014,.026)),amb=K(.031,.051,.086),sea=K(1.2,1.4,1.5),ex=3.5,lamp=.80,win=.72,hz=K(.027,.040,.063),h_=.70,con=1.08,wet=1,drops=.5,lift=1.6),
 'nightstorm':M(K(.016,.026,.045),K(.040,.056,.080),K(.044,.060,.082),cl=(.85,K(.075,.095,.125),K(.005,.010,.020)),amb=K(.030,.049,.080),soft=K(.016,.024,.036),sea=K(1.15,1.35,1.45),ex=4.,lamp=1.15,win=.66,hz=K(.027,.039,.058),h_=.70,sat=.92,con=1.18,wet=1,drops=1.,lift=1.75),
 'flash':M(K(.10,.14,.22),K(.30,.36,.48),K(.45,.52,.66),cl=(.85,K(1.1,1.25,1.6),K(.04,.06,.11)),amb=K(.10,.13,.19),sun=dict(s4=K(.80,.96,1.28)),ex=1.28,lamp=.75,win=.62,hz=K(.12,.155,.225),h_=1.2,sat=.90,con=1.20,wet=1,drops=1.,bolt=1,lift=1.35),
 'nightfog':M(K(.040,.056,.082),K(.050,.068,.096),K(.050,.068,.096),amb=K(.032,.048,.076),ex=2.9,lamp=1.0,win=.80,hz=K(.044,.060,.088),h_=0,wet=.6,fog=(.036,14.,1.3,.18)),
}
SEASONS=dict( # turf dull side, bright side, share of flowers, heather tips, gorse tips
 spring=(K(1.00,1.12,.95),K(1.12,1.10,.74),1.,K(.11,.115,.050),K(.74,.50,.03)),summer=(K(1.08,1.04,.88),K(1.55,1.16,.72),.50,K(.42,.115,.34),K(.15,.17,.05)),autumn=(K(1.22,.92,.72),K(2.05,1.12,.60),.10,K(.27,.10,.10),K(.13,.13,.04)),winter=(K(1.02,.80,.78),K(1.72,.98,.76),0.,K(.135,.080,.050),K(.10,.11,.04)),frost=(K(1.02,.82,.84),K(1.6,1.0,.86),0.,K(.135,.080,.050),K(.10,.11,.04)))
def rainbowless(x): return x
class Sea:
    def __init__(s,dry,wet=None):
        d=np.load(dry); s.d={k:np.nan_to_num(d[k].astype(np.float32),posinf=30,neginf=0) for k in d.files}; p=s.d['_pos']; s.h,s.w=p.shape[:2]; s.X,s.Y,s.Z=p[...,0],p[...,1],p[...,2]; g=lambda k,dd=s.d:np.clip(dd[k],0,1) if k in dd else np.zeros((s.h,s.w),np.float32)
        for k in('sea','grass','flower','foam','window','lamp','heath','shrub','spray','gap'): setattr(s,k,g('_'+k))
        s.wd=None
        if wet: w=np.load(wet); s.wd={k:np.nan_to_num(w[k].astype(np.float32),posinf=30,neginf=0) for k in w.files}; s.pud=g('_puddle',s.wd); m=np.zeros((s.h,s.w),np.float32); m[int(.10*s.h):int(.83*s.h),int(.11*s.w):int(.89*s.w)]=1; s.wm=cv2.GaussianBlur(m,(0,0),6*s.w/1092)*(1-s.sea)*(1-s.spray)*(g('_sea',s.wd)<.98)
        s.land=1-s.sea; s.v=np.linspace(0,1,s.h,dtype=np.float32)[:,None]*np.ones((1,s.w),np.float32); s.u=np.linspace(0,1,s.w,dtype=np.float32)[None]*np.ones((s.h,1),np.float32); s.k=s.w/1092
        s.alb=np.clip(s.d['_alb'],.004,1); s.n1=fld(s.X,s.Y,.11,4,501); s.n2=fld(s.X,s.Y,.45,4,502); s.rnd=np.modf(np.abs(np.sin(np.floor(s.X*2.2)*12.9898+np.floor(s.Y*2.2)*78.233)*43758.5453))[0]
        r,u,f=cam_basis(); n=s.d['_nrm']; N=n[...,:1]*r+n[...,1:2]*u+n[...,2:]*f; N=N/(np.linalg.norm(N,axis=2)[...,None]+1e-6); s.N=N.astype(np.float32); s.up=np.maximum(N[...,2],.86*np.maximum(s.grass,s.shrub)); eye=AIM-f*DIST; s.cam=np.r_[r,u,f,eye].astype(np.float32); V=p-eye.astype(np.float32); V/=np.linalg.norm(V,axis=2)[...,None]; s.V=V.astype(np.float32)
        c=np.clip(-(N*V).sum(2),.02,1); R=V+2*c[...,None]*N; R[...,2]=np.abs(R[...,2])+.02; s.R=(R/np.linalg.norm(R,axis=2)[...,None]).astype(np.float32); s.F=(.02+.98*(1-c)**5).astype(np.float32); s.F=np.minimum(s.F,.55)*(1-s.foam)
        e=np.interp(s.R[...,2],[0,.28,.62,1],[1.55,1.05,.70,.62]).astype(np.float32); s.body=np.maximum(s.d['sky']-(s.F*e)[...,None],0); s.body=np.where(s.sea[...,None]>.5,np.maximum(s.body,s.d['sky']*.18),s.d['sky']); s.air={}; s.lx,s.ly=project(np.array([LAMP]))[0]*[s.w,s.h]; s.pos=np.ascontiguousarray(np.dstack([s.X,s.Y,s.Z]),np.float32)
    def sky(s,m,seed):
        # what each facet of the water sees: gradient, glow round the light, clouds
        R=s.R; e=np.clip(R[...,2],0,1); S=np.array(sun_dir(m['az'],m['el']),np.float32); hd=np.hypot(R[...,0],R[...,1])+1e-5; az=np.clip((R[...,0]*S[0]+R[...,1]*S[1])/hd/np.hypot(S[0],S[1]),-1,1); side=(.5+.5*az)**m.get('nar',4.); hor=m['h']+(m['hs']-m['h'])*side[...,None]; t=(1-e)**2.6; C=m['z']+(hor-m['z'])*t[...,None]
        q=np.clip(R@S,-1,1)
        for c,k in(m['glow'] or []): C=C+c*np.exp(k*(q-1))[...,None]
        if m['cl'] and m['cl'][0]>0:
            cv,cl,cd=m['cl']; px,py=R[...,0]/(e+.18)*9+s.X*.05,R[...,1]/(e+.18)*9+s.Y*.05; f=fld(px,py,.22,5,900+seed); a=smooth(.16-cv*.62,.42-cv*.42,f+.06); sh=np.clip(.5+1.9*fld(px+1.4,py+.8,.22,4,900+seed)-f*.5,0,1); C=C*(1-a[...,None])+(cd+(cl-cd)*sh[...,None])*a[...,None]
        return C
    def march(s,key,par,shade=1.):
        # fog: transmittance, sky light and lantern light in it. key: cached, as it does not depend on the season
        if key not in s.air: T,A,G=(np.empty((s.h,s.w),np.float32) for _ in range(3)); CL.fogmarch(s.w,s.h,s.pos,s.cam,np.array(par,np.float32),np.array(LAMP,np.float32),T,A,G); s.air[key]=(T,A,G)
        return s.air[key]
    def season(s,L,name,wet):
        t=SEASONS[name]; q=np.clip(.42+1.8*s.n1+1.1*s.n2,0,1)[...,None]*(.55 if name in('spring','summer') else .85); f=t[0]*(1-q)+t[1]*q; f=f*(.88 if name=='winter' else 1); g=np.clip(s.grass+s.shrub*(s.heath<.2),0,1)[...,None]; ef=1-g+g*f; L=L*ef
        lean=np.clip((s.alb[...,0]-s.alb[...,1]*.62)*9,0,1); gone=np.clip(cv2.GaussianBlur(s.flower,(0,0),.8)*2.6,0,1)*(s.rnd>t[2])*lean if t[2]<1 else 0*s.flower; tg=np.array([.090,.185,.058],np.float32)*f; L=L*(1+gone[...,None]*(tg/np.maximum(s.alb,.05)-1))
        he=np.clip(s.heath*2,0,1)*(s.heath<.75)*(s.heath>.08); go=smooth(.75,1.,s.heath); 
        for a,c in((he,t[3]),(go,t[4])): L=L*(1+a[...,None]*(c/np.maximum(s.alb,.03)-1))
        if name=='frost': a=smooth(.45,.9,s.up)*np.clip(.62+1.9*s.n2+1.3*s.n1,.10,1)*(s.Z>2.2)*s.land*(.90-.22*s.grass); r=K(.68,.74,.80)/np.maximum(s.alb*ef,.07); L=L*(1+a[...,None]*(np.minimum(r,9)-1))
        return L
    def lights(s,m,seed,broken):
        wet=m.get('wet',0) if s.wd is not None else 0; wm=(s.wm*wet)[...,None] if wet else None; d=s.d
        def P(k):
            a=d[k] if k!='sky' else s.body
            if wet and k in s.wd: a=a*(1-wm)+s.wd[k]*wm
            return a
        L=P('sky')*m['amb']*1.22; so=m.get('soft')
        if so is not None: L=L+P('soft')*so
        sea=s.sea[...,None]; mir=s.sky(m,seed); L=L+sea*s.F[...,None]*mir*m['refl']
        if wet: q=cv2.GaussianBlur(((s.wm*wet*(s.pud*.24+(1-s.pud)*(1-np.clip(s.grass+s.flower+s.shrub,0,1))*(.04+.55*s.F)*np.clip(.55+1.6*s.n2,.15,1.4)+.022*s.grass))[...,None])*np.minimum(mir,2.),(0,0),1.5*s.k); L=L+q
        if m.get('sea') is not None: L=L*(1+s.sea[...,None]*(1-s.foam)[...,None]*(m['sea']-1))
        if m.get('lift'): L=L*(1+(s.land*(1-s.spray)*(m['lift']-1)*(1-.45*np.clip(s.grass+s.shrub,0,1)))[...,None])
        sun=np.zeros_like(L)
        for k,c in m['sun'].items():
            A=P(k)
            if k in('s7','s6','moon'):
                cx=dict(s7=.44,s6=.26,moon=.64)[k]; wd=dict(s7=.30,s6=.36,moon=.20)[k]; path=np.exp(-((s.u-cx-(s.v-.2)*(.20 if k!='moon' else .02))/(wd*(1.2-.30*s.v)))**2); g=np.minimum(A@W3,60.); body=np.minimum(A,.12 if k!='moon' else .05); spk=A-body; q=(s.sea*(1-s.foam))[...,None]; gl=(m.get('base',.14)+1.05*path)*(1-.50*s.v)*m.get('glit',1.)*(1. if k!='moon' else 1.9); A=body+spk*(1-q)+np.minimum(spk,9.)*q*gl[...,None]
            sun+=A*c
        if broken:
            sd=sun_dir(*AZ[[k for k in m['sun'] if k!='glow'][0]][:2]); t=(40-s.Z)/max(sd[2],.25); cx,cy=s.X+sd[0]*t,s.Y+sd[1]*t; c=fld(cx,cy,.018,5,700+seed)+.40*fld(cx,cy,.05,4,710+seed); a=smooth(-.04,.17,c); a=a*(1-.62*np.exp(-((s.u-.42)/.20)**2-((s.v-.38)/.22)**2)); sun*=(1-.90*a)[...,None]; L=L*1.12+d['sky']*K(.06,.06,.055)
        if 'glow' in m['sun']: L=L-sea*(1-s.foam)[...,None]*np.minimum(P('glow')*m['sun']['glow']*.72,sun)
        L=L+sun
        if m.get('band'):  # a break in the storm: one pale band of light crosses the water
            b=np.exp(-(((s.v-.16-.10*s.u)+.10*s.n1)/.075)**2)*m['band']; L=L*(1+1.15*b*s.sea)[...,None]
        if m['cl'] and m['cl'][0]>.4: c=fld(s.X,s.Y,.020,4,730+seed); L=L*(1+(.58 if m['con']>1.1 else .30)*np.clip(c*2.2,-1,1))[...,None]
        return L,P
    def render(s,mood,season='summer',broken=False,seed=0,passes=False):
        m=MOODS[mood]; m=dict(m,wet=0) if season=='frost' else m; ex=m['ex']; mm=dict(m)
        if broken: mm['cl']=(.34,K(1.25,1.25,1.25),K(.42,.48,.56))
        L,P=s.lights(mm,seed,broken); L=s.season(L,season,m.get('wet',0))
        L=L+(np.minimum(P('win'),2.4)*m['win']*1.12+np.minimum(P('lamp'),4)*m['lamp']*1.35)*LC/ex*1.7
        w=s.window[...,None]; L=L*(1-w*min(1,m['win']*1.2))+w*LC*m['win']*np.clip(1.25+.7*s.n2[...,None],.6,2)/ex*2.7; l=s.lamp[...,None]; L=L*(1-l*min(1,m['lamp']*1.2))+l*K(1.6,1.24,.76)*m['lamp']*6/ex
        # spray hangs over the rocks as mist
        sp=blur(s.spray,5*s.k)*.40+blur(s.spray,24*s.k)*.50; mist=np.clip(sp*1.1,0,.34)*(.55+.45*smooth(-.2,.2,s.n1)); al=m['amb']*1.25+(m.get('soft') if m.get('soft') is not None else 0)*.7+sum((c*(.42 if k!='moon' else .5)) for k,c in m['sun'].items() if k!='glow'); L=L*(1-mist[...,None])+al*.88*mist[...,None]
        # the air in depth
        halo=0
        if m.get('fog'):
            b,H,pt,cv=m['fog']; T,A,G=s.march(('fog',seed%4),(b,H,pt,cv,740+seed%4,.6,-.8,1.,9.5,1.,.0011)); L=L*T[...,None]+m['hz']*A[...,None]*1.06; halo=G*1.55
        else:
            T,A,G=s.march('haze',(.0052,20.,.55,.35,755,.6,-.8,1.,8.,1.,.0009)); k=m['hk']; Tk=T**k; q=(1-Tk)/np.maximum(1-T,1e-4); L=L*Tk[...,None]+m['hz']*(A*q)[...,None]; halo=(G*q)*1.5
        if m['lamp']>0:
            r2=((np.arange(s.w)[None]-s.lx)**2+(np.arange(s.h)[:,None]-s.ly)**2)/s.k**2; g=(1.05*np.exp(-r2/(2*9.5**2))+.30*np.exp(-r2/(2*24**2))+.085*np.exp(-r2/(2*62**2))+.020*np.exp(-r2/(2*135**2)))*m['lamp']/ex; L=L+(g+halo*m['lamp']/ex*1.35)[...,None].astype(np.float32)*K(1.55,1.02,.50)
        if m.get('drops'): # rain that strikes the sea
            r=np.random.default_rng(seed+5); dr=(r.random((s.h,s.w))>.9925).astype(np.float32)*r.random((s.h,s.w)).astype(np.float32)**1.5*s.sea*(1-s.foam); dr=cv2.GaussianBlur(dr,(0,0),1.0*s.k,sigmaY=.45*s.k)*2.0; L=L+(dr*m['drops']*.42)[...,None]*(m['amb']*1.2+.35*(m.get('soft') if m.get('soft') is not None else 0))
        if m.get('bolt'):
            r=np.random.default_rng(4+seed); pts=[np.array([.695,-.02]),np.array([.735,.135])]
            for q in range(7): pts=[p for a,b in zip(pts[:-1],pts[1:]) for p in(a,(a+b)/2+np.array([1.,.25])*r.normal(0,.060*.54**q))]+[pts[-1]]
            br=[np.array(pts)]
            for k in(26,52,80):
                e=[br[0][k]]; dd=np.array([r.choice([-1,1])*.006,.0065])
                for _ in range(11): e.append(e[-1]+dd*r.uniform(.4,1.3)+r.normal(0,.0024,2))
                br.append(np.array(e))
            c=np.zeros((s.h,s.w),np.float32)
            for q,b_ in enumerate(br): cv2.polylines(c,[np.round(b_*[s.w,s.h]*16).astype(np.int32)],False,1. if q==0 else .35,2 if q==0 else 1,cv2.LINE_AA,4)
            e=pts[-1]*[s.w,s.h]; r2=((np.arange(s.w)[None]-e[0])**2+((np.arange(s.h)[:,None]-e[1])*1.6)**2)/s.k**2; q=cv2.GaussianBlur(c,(0,0),1.6*s.k)*3+blur(c,7*s.k)*2.6+blur(c,38*s.k)*7; L=L+((c*7+q)*s.sea+np.exp(-r2/(2*70**2))*.62*s.sea*(.5+1.5*np.clip(s.n2+.2,0,1)))[...,None].astype(np.float32)*K(.80,.90,1.18)/ex
        return s.film(L,m)
    def film(s,L,m):
        ex=m['ex']; b=np.maximum(L*ex-1.0,0).astype(np.float32); b=np.minimum(b,14); q=cv2.resize(b,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); q=.55*cv2.GaussianBlur(q,(0,0),1.8*s.k)+.30*cv2.GaussianBlur(q,(0,0),6*s.k)+.15*cv2.GaussianBlur(q,(0,0),20*s.k); L=L+cv2.resize(q,(s.w,s.h))*.17/ex
        im=tone(L.astype(np.float32),ex).astype(np.float32); y=(im@W3); lo=blur(y,22*s.k); y2=y+(y-lo)*.20; fi=y-cv2.GaussianBlur(y,(0,0),1.15*s.k); y2=y2+fi*.32; c=m['con']; y2=np.clip(y2,0,1); y3=y2+(c-1)*2.2*(y2-.38)*y2*(1-y2)*4*.55; im=im*(np.clip(y3,.0,1)/np.maximum(y,.004))[...,None]
        g=(im@W3)[...,None]; im=g+(im-g)*m['sat']; vg=1-.20*np.clip(((s.u-.5)/.72)**2+((s.v-.5)/.72)**2,0,1)**1.4; im=(im*vg[...,None]).astype(np.float32)
        bl=cv2.GaussianBlur(im,(0,0),1.9*s.k); a=np.clip(smooth(.10,.0,s.v)+smooth(.91,1.,s.v),0,1)[...,None]; return np.clip(im*(1-a)+bl*a,0,1)
def save(p,im,q=86): cv2.imwrite(p,(im[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q])
