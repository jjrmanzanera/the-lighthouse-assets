# Boats and animals, seen by the same camera under the same lights, on a clear ground
import sys,os,numpy as np
from scene import *
from arch import M,cbox,lathe,tube,rot,rx,ry,quad,WHITE,IVORY,DARK,WOOD,TEAL,RED
from fl import *
R=np.random.default_rng(77)
def loft(m,C_,W_,H_,col,up=None,n=16,mat=0,belly=None,power=1.):
    # a body along the points C_, W_ wide and H_ high at each; belly: colour of the underside
    C_=np.array(C_,float); T=np.gradient(C_,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]; v=[]; a=np.linspace(0,2*np.pi,n,endpoint=False)
    for c,t,w,h in zip(C_,T,W_,H_):
        s=np.cross([0,0,1.],t) if up is None else np.cross(up,t); s/=np.linalg.norm(s)+1e-9; u=np.cross(t,s); v+=[c+s*w*np.cos(b)*abs(np.cos(b))**(power-1)+u*h*np.sin(b)*abs(np.sin(b))**(power-1) for b in a]
    f=[];cc=[]; col=np.array(col)
    for i in range(len(C_)-1):
        for j in range(n): f.append([i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n]); q=np.sin(a[j]+np.pi/n); cc.append(col if belly is None else col+(np.array(belly)-col)*float(smooth(-.05,-.55,q)))
    m.add(v,[q[::-1] for q in f],np.array(cc),mat,True)
def res(p,n=24):
    from scipy.interpolate import PchipInterpolator as I
    p=np.array(p,float); s=np.linspace(0,1,len(p)); return I(s,p,axis=0)(np.linspace(0,1,n))
def fin(m,p,col,th=.03): p=np.array(p,float); n=np.cross(p[1]-p[0],p[2]-p[0]); n/=np.linalg.norm(n); v=np.r_[p+n*th,p-n*th]; k=len(p); m.add(v,[list(range(k)),list(range(k,2*k))[::-1]]+[[i,i+k,(i+1)%k+k,(i+1)%k] for i in range(k)],col,0)
def hull(m,L,B,D,sheer,col,band,deck,stern=.75,bow=2.4,low=(.16,.03,.025)):
    xs=np.linspace(-1,1,27); n=11; V=[]; 
    for x in xs:
        w=B/2*(1-max(0,x)**bow)*(1-(1-stern)*max(0,-x)**2.5)+.02; top=D+sheer*max(0,x)**2+.25*sheer*max(0,-x)**2
        for q in np.linspace(0,1,n): V.append((x*L/2+(.10*L*q if x>.6 else 0)*(x-.6)/.4,w*(.70+.30*q**.6),-.25+(top+.25)*q))
    V=np.array(V); Q=V*[1,-1,1]; f=[];c=[]
    for i in range(26):
        for j in range(n-1): f.append([i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1]); z=V[i*n+j,2]; c.append(low if z<.05 else band if j==n-2 else col)
    m.add(V,[q[::-1] for q in f],np.array(c),0,True); m.add(Q,f,np.array(c),0,True)
    e=[i*n+n-2 for i in range(27)]; m.add(np.r_[V[e]*[.98,.93,1],Q[e]*[.98,.93,1]],[[i,i+1,i+28,i+27] for i in range(26)],deck,7)
    m.add(np.r_[V[:n],Q[:n]],[[j,j+1,j+1+n,j+n] for j in range(n-1)],col,0)
    for S in(V,Q): tube(m,S[n-1::n],.055,band)
def trawler(m):
    hull(m,9.6,3.1,.95,.85,(.028,.085,.16),(.70,.69,.64),(.26,.20,.14))
    cbox(m,(1.9,0,1.75),(2.1,2.0,1.75),col=WHITE,ch=.08); cbox(m,(1.9,0,2.68),(2.45,2.35,.14),col=(.44,.15,.07),ch=.05)
    for y in(-.62,0,.62): quad(m,[(2.96,y-.25,1.85),(2.96,y+.25,1.85),(2.96,y+.25,2.40),(2.96,y-.25,2.40)],(0,0,0),3)
    for s in(-1,1):
        for x in(1.35,2.2): p=[(x-.3,s*1.01,1.85),(x+.3,s*1.01,1.85),(x+.3,s*1.01,2.38),(x-.3,s*1.01,2.38)]; quad(m,p if s<0 else p[::-1],(0,0,0),3)
    tube(m,[(1.5,0,2.7),(1.5,0,4.0),(1.5,0,5.2)],.06,IVORY); tube(m,[(1.5,0,4.6),(-.6,0,3.9),(-2.8,0,3.0)],.05,IVORY)
    for y in(-1.05,1.05): tube(m,[(-3.7,y,.9),(-3.7,y,2.2),(-3.7,y,3.1)],.08,(.50,.34,.08))
    tube(m,[(-3.7,-1.05,3.1),(-3.7,0,3.15),(-3.7,1.05,3.1)],.08,(.50,.34,.08)); lathe(m,(-1.0,0,.95),[(.0,0),(.62,.0),(.62,.55),(.5,.7),(0,.7)],(.05,.22,.19),7,16)
    for k in range(6): cbox(m,(-2.2+.62*(k%3),-.75 if k<3 else .75,1.12),(.52,.44,.36),rot(R.normal(0,.12)),((.48,.20,.08),(.09,.17,.27),(.60,.58,.5))[k%3],ch=.03)
    for x in(-3.2,-1.5,.2): 
        for s in(-1,1): lathe(m,(x,s*1.52,.45),[(0,0),(.2,.06),(.24,.24),(.14,.44),(0,.46)],(.55,.22,.06),0,12)
    lathe(m,(1.5,0,5.15),[(0,0),(.10,.03),(.10,.2),(0,.24)],(1,1,1),4,10)
def yacht(m):
    hull(m,8.6,2.5,.72,.42,(.66,.65,.61),(.035,.075,.13),(.36,.25,.15),.62,2.0,(.03,.10,.12)); cbox(m,(.35,0,1.0),(2.9,1.25,.50),col=(.70,.69,.64),ch=.16)
    for s in(-1,1): p=[(-.6,s*.635,.98),(1.3,s*.635,.98),(1.3,s*.635,1.14),(-.6,s*.635,1.14)]; quad(m,p if s<0 else p[::-1],(0,0,0),3)
    H=10.2; tube(m,[(.95,0,.7),(.95,0,5),(.95,0,H+.7)],.075,(.50,.36,.20)); tube(m,[(.9,0,1.75),(-1.2,-.28,1.72),(-3.3,-.62,1.7)],.07,(.50,.36,.20))
    def sail(A,B,Cc,bulge,n=16):   # A foot front, B foot back, C head
        A,B,Cc=map(np.array,(A,B,Cc)); V=[]
        for i in range(n+1):
            t=i/n
            for j in range(n+1): s=j/n; p=A+(Cc-A)*t+(B+(Cc-B)*t-A-(Cc-A)*t)*s; p=p+np.array([0,-1.,0])*bulge*np.sin(np.pi*s**.8)*np.sin(np.pi*min(1,t*.85+.12))+np.array([-.55*np.sin(np.pi*t)*s,0,0]); V.append(p)
        f=[[i*(n+1)+j,i*(n+1)+j+1,(i+1)*(n+1)+j+1,(i+1)*(n+1)+j] for i in range(n) for j in range(n)]; m.add(V,f,(.74,.715,.64),9,True)
    sail((.85,-.03,1.95),(-3.2,-.62,1.9),(.92,0,H+.45),.62); sail((4.55,0,1.25),(.75,-.95,1.55),(1.05,0,H-.6),.72)
    tube(m,[(4.6,0,1.15),(2.8,0,5.9),(1.0,0,H+.4)],.018,DARK); tube(m,[(-4.2,0,.95),(-1.6,0,5.8),(.95,0,H+.6)],.018,DARK); lathe(m,(.95,0,H+.7),[(0,0),(.09,.03),(.09,.18),(0,.2)],(1,1,1),4,8)
    lathe(m,(-2.6,.3,1.0),[(0,0),(.2,.05),(.22,.5),(.13,.7),(.13,.92),(0,.98)],(.45,.10,.06),0,10)
def tender(m):
    hull(m,9.0,3.4,.9,.5,(.032,.10,.20),(.55,.46,.13),(.17,.20,.19),.95,3.2); cbox(m,(2.0,0,1.8),(2.3,2.3,1.9),col=WHITE,ch=.1); cbox(m,(2.0,0,2.82),(2.6,2.6,.14),col=(.50,.40,.10),ch=.05)
    for y in(-.7,0,.7): quad(m,[(3.16,y-.28,1.95),(3.16,y+.28,1.95),(3.16,y+.28,2.5),(3.16,y-.28,2.5)],(0,0,0),3)
    for s in(-1,1): p=[(1.2,s*1.16,1.95),(2.8,s*1.16,1.95),(2.8,s*1.16,2.48),(1.2,s*1.16,2.48)]; quad(m,p if s<0 else p[::-1],(0,0,0),3)
    tube(m,[(2,0,2.9),(2,0,4.4)],.06,WHITE); tube(m,[(-.4,.6,.9),(-.4,.6,2.6),(-1.6,.3,3.3),(-3.2,0,2.7)],.11,(.50,.34,.08))
    lathe(m,(-2.6,0,.9),[(0,0),(.55,0),(.55,.5),(.18,1.35),(0,1.4)],(.55,.05,.035),0,18)
    for k in range(4): cbox(m,(-1.3,-.9+.6*k,1.15),(.7,.5,.42),col=(.36,.26,.15),mat=7,ch=.03)
    lathe(m,(2,0,4.35),[(0,0),(.1,.03),(.1,.2),(0,.24)],(1,1,1),4,8)
def coaster(m):
    hull(m,24,4.6,1.7,1.0,(.045,.052,.06),(.60,.58,.53),(.20,.075,.05),.9,3.4); 
    for k in range(4): cbox(m,(5.6-3.7*k,0,2.05),(3.3,3.3,.7),col=np.array((.13,.19,.17))*R.uniform(.9,1.15),ch=.08)
    cbox(m,(-9.4,0,2.9),(3.2,3.7,2.6),col=WHITE,ch=.1); cbox(m,(-9.0,0,4.7),(2.0,4.1,1.1),col=WHITE,ch=.08); cbox(m,(-9.0,0,5.32),(2.3,4.4,.14),col=IVORY)
    quad(m,[(-7.98,-1.8,4.55),(-7.98,1.8,4.55),(-7.98,1.8,5.05),(-7.98,-1.8,5.05)],(0,0,0),3); 
    for z in(2.6,3.4):
        for x in(-10.4,-9.7,-9.0,-8.3): quad(m,[(x-.16,-1.86,z),(x+.16,-1.86,z),(x+.16,-1.86,z+.36),(x-.16,-1.86,z+.36)],(0,0,0),3)
    lathe(m,(-10.6,0,4.2),[(.55,0),(.5,1.9),(.42,1.9),(0,1.7)],(.50,.09,.05),0,18); tube(m,[(9.8,0,2.6),(9.8,0,6.)],.08,IVORY); tube(m,[(-1.9,1.5,2.),(-1.9,1.5,4.6),(1.6,1.2,5.4)],.10,(.6,.45,.08)); lathe(m,(9.8,0,5.95),[(0,0),(.13,.04),(.13,.25),(0,.3)],(1,1,1),4,8)
def dolphin(m,o=(0,0,0),a=0.,bend=1.,L=3.6,pitch=0.,cut=False):
    t=np.linspace(0,1,40); x=(.5-t)*L; z=bend*L*.17*(1-(2*t-1)**2)-pitch*(t-.35)*L; c=np.c_[x,0*x,z]; prof=res([[.02,.02],[.055,.050],[.075,.075],[.30,.30],[.41,.42],[.40,.44],[.31,.36],[.19,.25],[.09,.14],[.045,.075],[.03,.03]],40)*L/3.4; Rm=rot(a); c=c@Rm.T+np.array(o); mm=M(); loft(mm,c,prof[:,0]*.95,prof[:,1],(.085,.105,.125),belly=(.42,.44,.43),n=18)
    P=lambda q,dx,dy,dz:c[int(q*39)]+Rm@np.array([dx,dy,dz])*L/3.4
    k=prof[17,1]*.85*3.4/L; fin(mm,[P(.40,.12,0,k*.8),P(.56,-.0,0,k*.7),P(.60,-.12,0,k+.40),P(.55,-.02,0,k+.36),P(.48,.08,0,k+.18)],(.07,.09,.105),.022)
    for s in(-1,1): fin(mm,[P(.30,.1,s*.30,-.12),P(.36,-.12,s*.30,-.16),P(.46,-.22,s*.82,-.40),P(.42,-.04,s*.80,-.36)],(.08,.10,.12),.02); fin(mm,[P(.97,.16,0,0),P(.97,-.05,0,0),P(1.,-.42,s*.62,-.02),P(1.,-.20,s*.50,0)],(.075,.095,.11),.02)
    for v,n in((mm,0),): m.add(np.concatenate(v.v),v.f,np.concatenate(v.c),0,True)
def seal(m,o=(0,0,0),a=0.,L=2.7,col=(.21,.195,.175)):
    p=res([[1.42,0,.62],[1.25,0,.66],[1.0,0,.60],[.70,0,.42],[.2,0,.36],[-.45,0,.30],[-.95,0,.20],[-1.25,0,.17],[-1.42,0,.24]],36)*L/2.8; w=res([[.03,.03],[.13,.12],[.17,.17],[.20,.21],[.36,.34],[.35,.29],[.20,.18],[.10,.09],[.04,.04]],36)*L/2.8; Rm=rot(a); loft(m,p@Rm.T+np.array(o),w[:,0],w[:,1],col,belly=(.40,.37,.32),n=18)
    q=lambda x,y,z:np.array(o)+Rm@np.array([x,y,z])*L/2.8
    for s in(-1,1): fin(m,[q(.60,s*.26,.2),q(.36,s*.28,.16),q(.25,s*.62,.03),q(.46,s*.60,.03)],np.array(col)*.7,.03); fin(m,[q(-1.25,s*.02,.2),q(-1.35,s*.10,.2),q(-1.78,s*.26,.30),q(-1.72,s*.06,.26)],np.array(col)*.7,.025)
    for s in(-1,1): lathe(m,q(1.30,s*.085,.76)-[0,0,.02],[(0,0),(.028,.01),(.028,.04),(0,.05)],(.01,.01,.01),0,8)
def gull(m,o=(0,0,0),a=0.,lift=.35,S=1.7,roll=0.):
    Rm=rot(a)@rx(roll); T=lambda p:np.array(p)*S@Rm.T+np.array(o); loft(m,T(res([[.36,0,.05],[.30,0,.06],[.2,0,.05],[0,0,0],[-.2,0,-.01],[-.36,0,.0]],20)),res([.01,.05,.055,.085,.06,.012],20)*S,res([.01,.05,.055,.08,.05,.01],20)*S,(.74,.74,.72),n=12)
    loft(m,T([[.36,0,.05],[.40,0,.045],[.45,0,.03]]),np.array([.022,.018,.004])*S,np.array([.022,.018,.004])*S,(.70,.42,.05),n=6)
    fin(m,T([[-.28,.03,0],[-.28,-.03,0],[-.48,-.11,.0],[-.48,.11,.0]]),(.76,.76,.75),.008)
    for s in(-1,1):
        P=[(0,.05,.03),(.42*1,.40,.03+.30*lift),(.30,.80,.03+.30*lift-.10*lift)]
        j=[[.13,s*.05,.04],[.20,s*.40,.04+.38*lift],[.02,s*.92,.04+.22*lift]]; b=[[-.12,s*.05,.03],[-.05,s*.42,.03+.38*lift],[-.16,s*.86,.03+.22*lift]]
        fin(m,T([j[0],j[1],b[1],b[0]]),(.40,.43,.46),.008); mid=[(np.array(j[1])*.35+np.array(j[2])*.65).tolist(),(np.array(b[1])*.35+np.array(b[2])*.65).tolist()]; fin(m,T([j[1],mid[0],mid[1],b[1]]),(.42,.45,.48),.008); fin(m,T([mid[0],j[2],b[2],mid[1]]),(.04,.04,.045),.008)
def bird(m,o,a,S,back,belly,bill,kind):
    Rm=rot(a); T=lambda p:np.array(p)*S@Rm.T+np.array(o)
    if kind=='puffin':
        loft(m,T(res([[-.10,0,.06],[-.05,0,.14],[.02,0,.26],[.05,0,.38],[.07,0,.47],[.075,0,.54]],20)),res([.03,.095,.115,.085,.075,.02],20)*S,res([.03,.10,.12,.09,.08,.02],20)*S,back,up=[1,0,0],belly=back,n=14); loft(m,T(res([[.03,0,.08],[.075,0,.20],[.085,0,.30]],10)),res([.02,.082,.03],10)*S,res([.02,.07,.03],10)*S,belly,up=[1,0,0],n=12); loft(m,T([[.10,0,.46],[.15,0,.46]]),np.array([.066,.05])*S,np.array([.058,.045])*S,(.72,.71,.68),n=12); loft(m,T([[.14,0,.465],[.20,0,.455],[.25,0,.435]]),np.array([.022,.018,.004])*S,np.array([.05,.042,.01])*S,bill,n=8)
        for s in(-1,1): tube(m,T([[.02,s*.04,.09],[.03,s*.045,.0]]),.012*S,bill)
    else:
        loft(m,T(res([[-.32,0,.10],[-.15,0,.22],[.02,0,.36],[.10,0,.52],[.09,0,.66],[.14,0,.74],[.21,0,.75]],24)),res([.02,.09,.12,.06,.036,.042,.015],24)*S,res([.015,.08,.12,.06,.036,.04,.015],24)*S,back,n=12); loft(m,T([[.20,0,.75],[.33,0,.74]]),np.array([.016,.005])*S,np.array([.016,.005])*S,bill,n=6)
        for s in(-1,1): fin(m,T([[.06,s*.09,.46],[-.02,s*.40,.62],[-.08,s*.72,.44],[-.12,s*.62,.26],[-.10,s*.34,.26],[-.06,s*.09,.24]]),np.array(back)*1.4,.012); tube(m,T([[0,s*.05,.24],[.02,s*.06,0]]),.014*S,(.03,.03,.03))
def plane(kind,L=9.6,B=3.1,x0=-20,x1=9,w=9,h=.07):
    # the wake, and the darker water under a hull. h: step
    xs=np.arange(x0,x1,h);ys=np.arange(-w,w,h);X,Y=np.meshgrid(xs,ys); xy=np.stack([X.ravel(),Y.ravel()],1).astype(np.float32); x,y=xy.T; web=.6*lace(xy,.75,41)+.4*lace(xy+9,1.9,42); n=fbm(np.c_[xy,0*x],.5,3,43); b=np.maximum(0,L*.42-x); ay=np.abs(y)
    arm=np.exp(-((ay-(B*.30+.30*b+.25*n))/(.16+.045*b))**2)*np.exp(-b/9.)*(x<L*.44); core=np.exp(-(y/(B*.36+.035*np.maximum(0,-x)))**2)*(x<-L*.45)*np.exp(-(-x-L*.45)/7.5); side=np.exp(-((ay-B*.5)/.28)**2)*(np.abs(x)<L*.46)*.75
    if kind=='yacht': arm*=.6;core*=.55;side*=.6
    if kind=='ring': r=np.hypot(x,y*1.); arm=np.exp(-((r-L)/(.35))**2)*.75*(.6+1.3*n)+np.exp(-((r-L*1.8)/.3)**2)*.3; core=np.exp(-(r/(L*.75))**2)*.85; side=0
    cov=np.clip((arm+core+side)*1.18,0,1.08); foam=smooth(1-cov,1-cov+.42,web*.85+.15)*smooth(.03,.25,cov)*.92
    dk=np.clip(1-np.hypot(x/(L*.56),y/(B*.62)),0,1)*.9*(kind!='ring'); a=np.maximum(foam,dk*.7); c=np.where((foam>dk*.6)[:,None],np.array([.80,.83,.83]),np.array([.004,.016,.020])); ny,nx=X.shape; i=np.arange(ny*nx).reshape(ny,nx); F=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1).reshape(-1,4); F=F[(a[F].max(1)>.004)]; return np.c_[xy,np.full(len(x),.03)],F,c,a
SP={ # name: (builder, heading, extent in units (w,h), wake)
 'trawler-r':('trawler',-.22,(27,15),'wake'),'trawler-l':('trawler',np.pi+.30,(27,15),'wake'),'yacht-r':('yacht',-.30,(24,17),'yacht'),'yacht-l':('yacht',np.pi+.18,(24,17),'yacht'),
 'tender-l':('tender',np.pi-.42,(27,16),'wake'),'tender-j':('tender',-.33,(12,9),'still'),'coaster-r':('coaster',-.06,(48,16),'big'),
 'dolphins-a':('dolA',0,(12,8),None),'dolphins-b':('dolB',0,(12,8),None),'dolphins-c':('dolC',0,(12,8),None),'seal-a':('sealA',0,(6,5),None),'seal-b':('sealB',0,(8,6),None),
 'gulls-a':('gullA',0,(11,8),None),'gulls-b':('gullB',0,(11,8),None),'gulls-c':('gullC',0,(7,5),None),'cormorant':('corm',0,(7,6),None),'puffins-a':('pufA',0,(6,4),None),'puffins-b':('pufB',0,(5,4),None)}
def model(kind,ang):
    m=M(); rings=[]
    if kind in('trawler','yacht','tender','coaster'):
        globals()[kind](m); Rm=rot(ang)@ry(-.02)@rx(.13 if kind=='yacht' else .02); m.v=[np.asarray(v)@Rm.T for v in m.v]
    if kind=='dolA': dolphin(m,(1.6,.6,.55),-.35,1.,pitch=.0); dolphin(m,(-2.2,-1.2,-.35),-.30,.75); dolphin(m,(-.6,2.6,-.62),-.38,.8); rings=[(3.2,-.05,.55),(-2.2,-1.2,.8),(-.6,2.6,.75),(.1,1.2,.45)]
    if kind=='dolB': dolphin(m,(2.3,-.6,-.42),-.40,.8); dolphin(m,(-1.0,.9,.75),-.32,1.05,pitch=-.05); dolphin(m,(-2.9,-1.6,-.6),-.35,.8); rings=[(2.3,-.6,.8),(-2.5,1.4,.55),(.6,.3,.45),(-2.9,-1.6,.75)]
    if kind=='dolC': dolphin(m,(1.2,.2,-.55),2.8,.8); dolphin(m,(-1.6,1.3,-.45),2.85,.8); rings=[(1.2,.2,.75),(-1.6,1.3,.8)]
    if kind=='sealA': seal(m,(0,0,0),-2.5,3.6,(.46,.44,.40))
    if kind=='sealB': seal(m,(-.6,.6,.1),-.6,3.5,(.47,.45,.41)); seal(m,(1.4,-.9,0),-2.2,2.7,(.56,.53,.47))
    if kind=='gullA': [gull(m,(x,y,z),a,l,1.7,r) for x,y,z,a,l,r in((-3.4,.6,1.5,.3,.5,.35),(.2,1.8,2.,.5,.1,.2),(2.9,-1.2,.4,.2,.8,.3))]
    if kind=='gullB': [gull(m,(x,y,z),a,l,1.7,r) for x,y,z,a,l,r in((-2.4,-1.6,.6,2.6,.1,-.3),(1.4,.8,1.5,2.9,.7,-.35),(3.6,2.4,1.,2.7,.3,-.2),(-3.8,2.2,1.6,2.8,.6,-.4))]
    if kind=='gullC': [gull(m,(x,y,z),a,l,1.75,r) for x,y,z,a,l,r in((-1.2,.2,.8,-.5,.25,.5),(1.7,.9,.3,-.8,.6,.4))]
    if kind=='corm': bird(m,(-.6,0,0),-1.9,2.9,(.022,.026,.026),0,(.35,.28,.12),'corm'); bird(m,(1.1,.3,0),-1.0,2.7,(.026,.030,.028),0,(.35,.28,.12),'corm')
    P=((.02,.022,.025),(.74,.73,.70),(.78,.20,.03),'puffin')
    if kind=='pufA': [bird(m,(x,y,0),a,3.0,*P) for x,y,a in((-1.7,.3,-1.9),(-.7,-.7,-1.2),(.4,.6,-2.3),(1.6,-.3,-1.5))]
    if kind=='pufB': [bird(m,(x,y,0),a,3.0,*P) for x,y,a in((-.8,.1,-1.0),(.6,-.3,-2.2))]
    return m,rings
def one(name,out,spp=220):
    kind,ang,(w,h),wk=SP[name]; PX=21.6; W_,H_=int(w*PX),int(h*PX); s=reset(W_,H_,spp,True); c=s.camera; c.data.type='ORTHO'; c.data.sensor_fit='HORIZONTAL'; c.data.ortho_scale=w; r,u,f=cam_basis(); lift=dict(yacht=4.2,trawler=1.6,tender=1.4,coaster=1.8).get(kind,.4 if kind[:3]!='gul' else 1.); c.location=Vector(np.array([0,0,lift])-f*120)
    A=materials(.1); m,rings=model(kind,ang)
    q=N('sail'); at=q.attr('col'); b1=q.new('ShaderNodeBsdfDiffuse'); b2=q.new('ShaderNodeBsdfTranslucent'); q.l(at.outputs[0],b1.inputs[0]); q.l(at.outputs[0],b2.inputs[0]); mx=q.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; q.l(b1.outputs[0],mx.inputs[1]); q.l(b2.outputs[0],mx.inputs[2]); q.l(mx.outputs[0],q.o.inputs[0]); mats=A['arch'][:9]+[q.m]
    mesh('life',np.concatenate(m.v),m.f,mats,{'col':('FACE','FLOAT_COLOR',np.concatenate(m.c)),'uvw':('POINT','FLOAT_VECTOR',np.zeros((m.n,3)))},m.sm,m.m)
    q=N('wake'); at=q.attr('col'); al=q.attr('al'); d=q.new('ShaderNodeBsdfDiffuse'); t=q.new('ShaderNodeBsdfTransparent'); mx=q.new('ShaderNodeMixShader'); q.l(at.outputs[0],d.inputs[0]); q.l(al.outputs[2],mx.inputs[0]); q.l(t.outputs[0],mx.inputs[1]); q.l(d.outputs[0],mx.inputs[2]); q.l(mx.outputs[0],q.o.inputs[0])
    def put(v,F,c_,a,nm): mesh(nm,v,F,q.m,{'col':('POINT','FLOAT_COLOR',c_),'al':('POINT','FLOAT',a)})
    if wk:
        L_,B_=dict(trawler=(9.6,3.1),yacht=(8.6,2.4),tender=(9.,3.4),coaster=(24,4.6))[kind]; v,F,c_,a=plane(wk,L_,B_,-26 if wk=='big' else -15,14 if wk=='big' else 7,8,.10 if wk=='big' else .07)
        if wk=='still': a=np.where(c_[:,0]>.5,a*.12,a)
        put(v@rot(ang).T,F,c_,a,'wake')
    for i,(x,y,r_) in enumerate(rings): v,F,c_,a=plane('ring',r_,1,-r_*2.6,r_*2.6,r_*2.6,.05); put(v+[x,y,.01*i],F,c_,a,'ring%d'%i)
    if kind[:3]=='dol':  # the sea hides what is under it
        ho=N('hold'); hh=ho.new('ShaderNodeHoldout'); ho.l(hh.outputs[0],ho.o.inputs[0]); mesh('under',[(-30,-30,-.02),(30,-30,-.02),(30,30,-.02),(-30,30,-.02)],np.array([[0,1,2,3]]),ho.m,smooth=False)
    groups(['sky']+list(AZ),['window','lamp']); world()
    for k,(az,el,sz) in AZ.items(): sun(k,az,el,sz,k)
    render(os.path.abspath(out))
if __name__=='__main__':
    os.makedirs('life',exist_ok=True)
    for n in(sys.argv[1].split(',') if len(sys.argv)>1 and sys.argv[1]!='all' else SP): one(n,'life/%s.exr'%n,int(sys.argv[2]) if len(sys.argv)>2 else 220); print('ok',n,flush=True)
