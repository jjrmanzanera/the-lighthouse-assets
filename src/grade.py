# The hour, the sky, the season: mixes the light passes of one sea state into finished pictures
import ctypes; ctypes.CDLL('/usr/local/lib/libtbb.so.12',mode=ctypes.RTLD_GLOBAL)
import numpy as np,cv2,sys,os
from fl import *
from scene import project,AZ,sun_dir,cam_basis,ELEV
from develop import tone
W3=np.array([.2126,.7152,.0722],np.float32)
def fld(x,y,f,o,s): return fbm(np.stack([x.ravel(),y.ravel(),np.zeros(x.size)],1),f,o,s).reshape(x.shape)
LAMP=(-11.,11.,45.36)
# name: sky colour (zenith side, horizon side), suns {pass: colour}, exposure, lamp, windows, haze colour, haze amount
K=lambda r,g,b:np.array([r,g,b],np.float32)
MOODS={
 'dawn':dict(sky=(K(.29,.40,.58),K(.66,.54,.66)),sun=dict(s1=K(3.2,1.68,.90)),ex=1.22,lamp=.10,win=.10,hz=K(.58,.50,.58),h=.05),
 'morning':dict(sky=(K(.33,.46,.64),K(.46,.55,.66)),sun=dict(s2=K(2.55,2.12,1.58)),ex=1.10,lamp=0,win=0,hz=K(.50,.60,.70),h=.045),
 'noonlow':dict(sky=(K(.33,.45,.62),K(.46,.55,.66)),sun=dict(s3=K(2.75,2.22,1.62)),ex=1.24,lamp=0,win=0,hz=K(.52,.60,.68),h=.05),
 'noonhigh':dict(sky=(K(.33,.47,.66),K(.44,.56,.70)),sun=dict(s4=K(2.35,2.22,1.98)),ex=1.10,lamp=0,win=0,hz=K(.50,.62,.74),h=.04),
 'afternoon':dict(sky=(K(.33,.44,.62),K(.50,.55,.62)),sun=dict(s5=K(2.7,2.25,1.62)),ex=1.20,lamp=0,win=0,hz=K(.58,.60,.62),h=.05),
 'golden':dict(sky=(K(.31,.42,.60),K(.78,.62,.52)),sun=dict(s6=K(3.9,2.20,1.02)),ex=1.42,lamp=.10,win=.22,hz=K(.80,.58,.38),h=.045),
 'sunset':dict(sky=(K(.26,.36,.62),K(1.00,.58,.66)),sun=dict(s7=K(3.6,1.38,.52)),ex=1.62,lamp=.55,win=.60,hz=K(.84,.48,.50),h=.055),
 'overcast':dict(sky=(K(.78,.86,.92),K(.88,.92,.95)),sun={},ex=1.34,lamp=0,win=0,hz=K(.62,.68,.71),h=.06),
 'dim':dict(sky=(K(.25,.33,.44),K(.33,.39,.47)),sun={},ex=1.70,lamp=.85,win=.80,hz=K(.26,.32,.39),h=.12),
 'storm':dict(sky=(K(.43,.50,.55),K(.50,.56,.58)),sun={},ex=1.50,lamp=.75,win=.55,hz=K(.34,.39,.41),h=.11),
 'fog':dict(sky=(K(.80,.86,.90),K(.92,.95,.96)),sun={},ex=1.16,lamp=.35,win=.25,hz=K(.66,.71,.735),h=.10,fog=1.),
 'fogdim':dict(sky=(K(.27,.34,.45),K(.33,.39,.48)),sun={},ex=1.50,lamp=1.0,win=.80,hz=K(.25,.30,.38),h=.10,fog=1.),
 'blue':dict(sky=(K(.095,.195,.38),K(.25,.26,.40)),sun={},ex=1.95,lamp=1.0,win=.95,hz=K(.17,.21,.35),h=.07),
 'night0':dict(sky=(K(.040,.086,.178),K(.050,.096,.190)),sun={},ex=2.75,lamp=.62,win=.62,hz=K(.020,.036,.075),h=.06),
 'night1':dict(sky=(K(.038,.080,.168),K(.048,.090,.180)),sun=dict(moon=K(.085,.115,.175)),ex=2.55,lamp=.62,win=.62,hz=K(.024,.042,.088),h=.06,glit=.55),
 'night2':dict(sky=(K(.034,.068,.142),K(.044,.080,.156)),sun=dict(moon=K(.20,.255,.36)),ex=2.30,lamp=.62,win=.62,hz=K(.032,.054,.105),h=.07,glit=1.),
 'flash':dict(sky=(K(.30,.38,.52),K(.36,.44,.58)),sun=dict(s4=K(1.0,1.18,1.45)),ex=.92,lamp=.7,win=.6,hz=K(.20,.25,.34),h=.14),
 'nightcloud':dict(sky=(K(.042,.066,.104),K(.048,.072,.110)),sun={},ex=2.6,lamp=.62,win=.62,hz=K(.026,.036,.056),h=.12),
 'nightfog':dict(sky=(K(.036,.052,.080),K(.040,.056,.084)),sun={},ex=2.3,lamp=.72,win=.62,hz=K(.050,.064,.090),h=.10,fog=1.),
}
LC=K(1.30,.86,.42)      # the warm lamps
class Sea:
    def __init__(s,path):
        d=np.load(path); s.d={k:d[k].astype(np.float32) for k in d.files}; p=s.d['_pos']; s.h,s.w=p.shape[:2]; s.X,s.Y,s.Z=p[...,0],p[...,1],p[...,2]; g=lambda k:np.clip(np.nan_to_num(s.d[k]),0,1)
        s.sea=g('_sea');s.grass=g('_grass');s.flower=g('_flower');s.foam=g('_foam');s.win=g('_window');s.lens=g('_lamp'); s.land=1-s.sea
        s.v=np.linspace(0,1,s.h,dtype=np.float32)[:,None]*np.ones((1,s.w),np.float32); s.u=np.linspace(0,1,s.w,dtype=np.float32)[None]*np.ones((s.h,1),np.float32)
        s.alb=np.clip(s.d['_alb'],.004,1); s.n1=fld(s.X,s.Y,.11,4,501); s.n2=fld(s.X,s.Y,.45,4,502); s.k=s.w/1092
        r,u,f=cam_basis(); n=s.d.get('_nrm'); s.up=None if n is None else np.clip(n[...,1]*np.cos(np.radians(ELEV))-n[...,2]*np.sin(np.radians(ELEV)),-1,1)
        if s.up is not None: s.up=np.maximum(s.up,.86*s.grass)
        s.lx,s.ly=project(np.array([LAMP]))[0]; s.lx*=s.w; s.ly*=s.h
        s.rnd=np.modf(np.abs(np.sin(np.floor(s.X*2.2)*12.9898+np.floor(s.Y*2.2)*78.233)*43758.5453))[0]
    def season(s,L,name):
        t=dict(spring=(K(.96,1.10,.95),K(1.15,1.05,.70),1.),summer=(K(1.10,1.02,.88),K(1.75,1.12,.70),.55),autumn=(K(1.28,.90,.72),K(2.35,1.12,.62),.10),winter=(K(1.05,.80,.80),K(1.85,.98,.78),0.),frost=(K(1.02,.80,.84),K(1.7,.98,.85),0.))[name]
        q=np.clip(.42+1.8*s.n1+1.1*s.n2,0,1)[...,None]; q=q*(.55 if name in('spring','summer') else .85); m=s.grass[...,None]; f=t[0]*(1-q)+t[1]*q; f=f*(.86 if name=='winter' else 1); ef=1-m+m*f; L=L*ef
        gone=np.clip(cv2.GaussianBlur(s.flower,(0,0),.8)*2.6,0,1)*(s.rnd>t[2])*np.clip((s.alb[...,0]-s.alb[...,1]*.62)*9,0,1) if t[2]<1 else 0*s.flower; tgt=np.array([.080,.170,.052],np.float32)*f; r=tgt/np.maximum(s.alb,.05); L=L*(1+gone[...,None]*(r-1))
        if name=='frost' and s.up is not None:
            a=smooth(.45,.9,s.up)*np.clip(.58+1.9*s.n2+1.3*s.n1,.10,1)*(s.Z>2.2)*s.land*(.86-.24*s.grass); r=K(.64,.70,.76)/np.maximum(s.alb*ef,.08); L=L*(1+a[...,None]*(np.minimum(r,9)-1))
        return L
    def render(s,mood,season='summer',broken=False,seed=0):
        m=MOODS[mood]; d=s.d; far=(1-s.v)[...,None]; z,hor=m['sky']; tint=z+(hor-z)*np.clip(far*1.12-.08,0,1)**1.9; L=d['sky']*tint; ex=m['ex']
        sun=np.zeros_like(L)
        for k,c in m['sun'].items():
            P=d[k]
            if k in('s7','s6','moon'):   # the glitter lies in a path toward the light, not all over the sea
                cx=dict(s7=.40,s6=.24,moon=.66)[k]; wd=dict(s7=.30,s6=.34,moon=.17)[k]; path=np.exp(-((s.u-cx-(s.v-.2)*(.22 if k!='moon' else .02))/(wd*(1.15-.35*s.v)))**2); g=np.minimum(P@W3,40.); body=np.minimum(P,.12 if k!='moon' else .06); spk=P-body; q=(s.sea*(1-s.foam))[...,None]
                gl=(.16+1.0*path)*(1-.55*s.v); gl*=m.get('glit',1.)*(1. if k!='moon' else 1.5); P=np.where(q>.02,body+spk*(1-q)+spk*q*gl[...,None],P)
            sun+=P*c
        if broken:
            sd=sun_dir(*AZ[[k for k in m['sun']][0]][:2]); t=(40-s.Z)/max(sd[2],.25); cx,cy=s.X+sd[0]*t,s.Y+sd[1]*t; c=fld(cx,cy,.018,4,700+seed)+.35*fld(cx,cy,.05,3,710+seed); a=smooth(-.02,.20,c); a=a*(1-.55*np.exp(-((s.u-.42)/.20)**2-((s.v-.38)/.22)**2)); sun*=(1-.86*a)[...,None]; L=L*1.10+d['sky']*K(.07,.065,.055)
        L=L+sun; L=s.season(L,season)
        if mood=='storm' or mood=='overcast': 
            c=fld(s.X,s.Y,.022,3,730+seed); L*=(1+(.42 if mood=='storm' else .22)*np.clip(c*2.2,-1,1))[...,None]
        # lamps
        L=L+(np.minimum(d['win'],2.2)*m['win']*1.0+np.minimum(d['lamp'],4)*m['lamp']*1.3)*LC/ex*1.7
        w=s.win[...,None]; L=L*(1-w*min(1,m['win']*1.2))+w*LC*m['win']*np.clip(1.25+.5*s.n2[...,None],.7,2)/ex*2.6
        l=s.lens[...,None]; L=L*(1-l*min(1,m['lamp']*1.2))+l*K(1.5,1.2,.78)*m['lamp']*5/ex
        # air: haze with distance, banks of fog low on the sea
        hz=m['hz']/1.; a=(m['h']*(.35+1.5*(1-s.v)**1.6))[...,None]
        if m.get('fog'):
            t=np.exp(-np.maximum(s.Z,0)/15.); b=fld(s.X*.8+s.Y*.2,s.Y*1.0,.028,4,740+seed); b2=fld(s.X,s.Y,.10,4,750+seed); den=np.clip(.52+1.35*b+.45*b2+.42*(1-s.v)-.10,.06,1.0)*(.30+.70*t); isl=np.exp(-((s.u-.46)/.30)**2-((s.v-.52)/.24)**2); den=np.clip(den*(1-.34*isl),0,.95); a=np.maximum(a,den[...,None])
        if mood=='dawn':
            b=fld(s.X*.7,s.Y,.034,4,760); t=np.exp(-np.maximum(s.Z,0)/3.5)*smooth(-.12,.42,b)*.0; a=np.maximum(a,t[...,None])
        L=L*(1-a)+hz*a
        # the glow of the lantern in the air
        if m['lamp']>0:
            r2=((np.arange(s.w)[None]-s.lx)**2+(np.arange(s.h)[:,None]-s.ly)**2)/s.k**2; A=2.2 if m.get('fog') else 1.; g=.85*np.exp(-r2/(2*13**2))+.20*A*np.exp(-r2/(2*42**2))+(.055*A if m.get('fog') else .020)*np.exp(-r2/(2*125**2)); L=L+(g*m['lamp']/ex)[...,None].astype(np.float32)*K(1.5,1.02,.52)
        if mood=='flash':   # one stroke of lightning, on the open water behind the island
            r=np.random.default_rng(4+seed); pts=[np.array([.695,-.02]),np.array([.735,.150])]
            for q in range(6): pts=[p for a,b in zip(pts[:-1],pts[1:]) for p in(a,(a+b)/2+np.array([1.,.25])*r.normal(0,.055*.55**q))]+[pts[-1]]
            br=[np.array(pts)]; 
            for k in(18,33): a=br[0][k]; e=[a]; [e.append(e[-1]+np.array([r.choice([-1,1],p=[.3,.7])*.008+.004,.0085])*r.uniform(.5,1.2)) for _ in range(7)]; br.append(np.array(e))
            c=np.zeros((s.h,s.w),np.float32)
            for q,b_ in enumerate(br): cv2.polylines(c,[np.round(b_*[s.w,s.h]*16).astype(np.int32)],False,1. if q==0 else .45,2 if q==0 else 1,cv2.LINE_AA,4)
            e=pts[-1]*[s.w,s.h]; r2=((np.arange(s.w)[None]-e[0])**2+((np.arange(s.h)[:,None]-e[1])*1.6)**2)/s.k**2; q=cv2.GaussianBlur(c,(0,0),5*s.k)*2.2+cv2.GaussianBlur(c,(0,0),26*s.k)*5; vis=(1-s.land)*1.; L=L+((c*6+q)*vis+(np.exp(-r2/(2*60**2))*.55*s.sea*(.6+1.2*np.clip(s.n2+.2,0,1))))[...,None].astype(np.float32)*K(.80,.90,1.15)/ex
        # bloom, lens, film
        b=np.maximum(L*ex-1.0,0); q=cv2.resize(b.astype(np.float32),None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA); q=.6*cv2.GaussianBlur(q,(0,0),2.2*s.k)+.4*cv2.GaussianBlur(q,(0,0),8*s.k); L=L+cv2.resize(q,(s.w,s.h))*.16/ex
        im=tone(L.astype(np.float32),ex); vg=1-.17*np.clip(((s.u-.5)/.72)**2+((s.v-.5)/.72)**2,0,1)**1.4; im=im*vg[...,None]; g=(im@W3)[...,None]; im=g+(im-g)*(.94 if mood in('storm','overcast','fog') else 1.0)
        # a shallow depth of field, as when a camera looks at a scale model
        im=im.astype(np.float32); bl=cv2.GaussianBlur(im,(0,0),2.1*s.k); a=np.clip(smooth(.13,.0,s.v)+smooth(.88,1.,s.v),0,1)[...,None]; return np.clip(im*(1-a)+bl*a,0,1)
def save(p,im,q=86): cv2.imwrite(p,(im[...,::-1]*255+.5).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,q])
if __name__=='__main__':
    S=Sea(sys.argv[1]); out=sys.argv[2]; os.makedirs(os.path.dirname(out) or '.',exist_ok=True); jobs=[j.split(':') for j in sys.argv[3].split(',')]; r=[]
    for j in jobs: r.append(cv2.resize(S.render(j[0],j[1] if len(j)>1 else 'summer',len(j)>2),None,fx=.72 if S.w<900 else .54,fy=.72 if S.w<900 else .54,interpolation=cv2.INTER_AREA))
    n=int(sys.argv[4]) if len(sys.argv)>4 else 3
    while len(r)%n: r.append(np.zeros_like(r[0]))
    save(out,np.vstack([np.hstack(r[i:i+n]) for i in range(0,len(r),n)]),90)
