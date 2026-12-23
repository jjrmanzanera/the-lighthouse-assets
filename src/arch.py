# Buildings, walls, path and jetty, built from code. Every part carries its own colour
import numpy as np
from terrain import SITE
R=np.random.default_rng(1921)
class M:
    def __init__(s): s.v=[];s.f=[];s.c=[];s.m=[];s.uv=[];s.sm=[];s.n=0
    def add(s,v,f,col,mat=0,smooth=False,uv=None):
        v=np.asarray(v,float); s.v.append(v)
        for q in f: s.f.append([i+s.n for i in q])
        k=len(f); col=np.asarray(col,float); s.c.append(np.tile(col,(k,1)) if col.ndim==1 else col); s.m+= [mat]*k; s.sm+=[smooth]*k
        s.uv.append(np.zeros((len(v),2)) if uv is None else np.asarray(uv,float)); s.n+=len(v)
def rot(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def rx(a): c,s=np.cos(a),np.sin(a); return np.array([[1.,0,0],[0,c,-s],[0,s,c]])
def ry(a): c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1.,0],[-s,0,c]])
CORN=[(x,y,z) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
def cbox(m,c,sz,Rm=np.eye(3),col=(.5,.5,.5),mat=0,ch=.04,jit=0):
    # a box with chamfered edges: 24 points
    h=np.array(sz)/2.; ch=min(ch,h.min()*.45); v=[];idx={}
    for q,(x,y,z) in enumerate(CORN):
        p=np.array([x,y,z])*h
        for a in range(3):
            e=p.copy()
            for b in range(3):
                if b!=a: e[b]-=ch*[x,y,z][b]
            idx[(q,a)]=len(v); v.append(e)
    v=np.array(v)
    if jit: v+=np.repeat(R.normal(0,jit,(8,3)),3,0)
    f=[]
    def corner(x,y,z): return CORN.index((x,y,z))
    for a in range(3):
        b,d=(a+1)%3,(a+2)%3
        for s in(-1,1):
            q=[]
            for (i,j) in((-1,-1),(1,-1),(1,1),(-1,1)):
                p=[0,0,0];p[a]=s;p[b]=i;p[d]=j;q.append(idx[(corner(*p),a)])
            f.append(q if s>0 else q[::-1])
    for a in range(3): # edges along axis a
        b,d=(a+1)%3,(a+2)%3
        for i in(-1,1):
            for j in(-1,1):
                p=[0,0,0];p[b]=i;p[d]=j;p[a]=-1;A=corner(*p);p[a]=1;B=corner(*p)
                q=[idx[(A,b)],idx[(B,b)],idx[(B,d)],idx[(A,d)]]; f.append(q if i*j<0 else q[::-1])
    for q,(x,y,z) in enumerate(CORN):
        t=[idx[(q,0)],idx[(q,1)],idx[(q,2)]]; f.append(t if x*y*z>0 else t[::-1])
    m.add(v@np.asarray(Rm).T+np.array(c),f,col,mat)
def lathe(m,c,prof,col,mat=0,n=64,smooth=True,a0=0,uvs=1.):
    prof=np.array(prof,float); a=np.linspace(0,2*np.pi,n,endpoint=False)+a0; v=[];uv=[]
    for r,z in prof:
        v+= [(c[0]+r*np.cos(t),c[1]+r*np.sin(t),c[2]+z) for t in a]; uv+=[(t*2.6*uvs,z*uvs) for t in a]
    f=[[i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j] for i in range(len(prof)-1) for j in range(n)]
    m.add(v,f,col,mat,smooth,uv)
def tube(m,pts,r,col,mat=1,n=6):
    pts=np.array(pts,float); T=np.gradient(pts,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-9; v=[]
    for p,t in zip(pts,T):
        u=np.cross(t,[0,0,1.]); u=u if np.linalg.norm(u)>1e-3 else np.array([1.,0,0]); u/=np.linalg.norm(u); w=np.cross(t,u)
        v+=[p+r*(np.cos(a)*u+np.sin(a)*w) for a in np.linspace(0,2*np.pi,n,endpoint=False)]
    f=[[i*n+j,(i+1)*n+j,(i+1)*n+(j+1)%n,i*n+(j+1)%n] for i in range(len(pts)-1) for j in range(n)]; m.add(v,f,col,mat,True)
def quad(m,p,col,mat): m.add(p,[[0,1,2,3]],col,mat)
WHITE=(.80,.785,.745);IVORY=(.72,.69,.62);SLATE=(.105,.120,.140);STONE=(.30,.285,.265);RED=(.255,.050,.036);DARK=(.03,.034,.038);WOOD=(.23,.16,.10);TEAL=(.035,.115,.125)
# materials: 0 plaster 1 metal 2 lantern glass 3 lit window 4 lamp 5 slate 6 rough stone 7 wood 8 cut stone tower
def slates(m,o,ux,uy,L,Wd,base=SLATE,moss=.0,ex=.40,sw=.46):
    # o: lower corner; ux along the eaves, uy up the slope
    ux=np.array(ux);uy=np.array(uy);nn=np.cross(ux,uy); Rm=np.stack([ux,uy,nn],1); rows=int(Wd/ex)+1
    for r in range(rows):
        n=int(L/sw)+1; off=(r%2)*.5*sw
        for i in range(-1,n+1):
            a=max(0,i*sw+off); b=min(L,(i+1)*sw+off-.02)
            if b-a<.08: continue
            y0=r*ex-.05; y1=min(Wd+.02,r*ex+ex*1.5); c=np.array(base)*R.uniform(.72,1.35)*np.array([1,1,1.])+R.normal(0,.006,3)
            if R.random()<moss: c=np.array([.10,.13,.055])*R.uniform(.7,1.3)
            Q=Rm@rx(-.05+R.normal(0,.014))@rot(R.normal(0,.012)); cbox(m,o+ux*(a+b)/2+uy*(y0+y1)/2+nn*(.055+R.normal(0,.006)),(b-a,y1-y0,.05),Q,np.clip(c,.01,1),5,.012)
def window(m,c,Rm,w,h,lit=3,frame=WHITE,bars=(1,1),sill=True):
    # c on the wall's face, local -y looks out
    P=lambda x,y,z:np.array(c)+Rm@np.array([x,y,z])
    quad(m,[P(-w/2,-.03,-h/2),P(w/2,-.03,-h/2),P(w/2,-.03,h/2),P(-w/2,-.03,h/2)],(.05,.06,.07),lit)
    t=.085
    for x in(-w/2,w/2): cbox(m,P(x,-.05,0),(t,.12,h+t),Rm,frame,0,.01)
    for z in(-h/2,h/2): cbox(m,P(0,-.05,z),(w+t,.12,t),Rm,frame,0,.01)
    for i in range(bars[0]): cbox(m,P(-w/2+w*(i+1)/(bars[0]+1),-.045,0),(.05,.07,h),Rm,frame,0,.008)
    for i in range(bars[1]): cbox(m,P(0,-.045,-h/2+h*(i+1)/(bars[1]+1)),(w,.07,.05),Rm,frame,0,.008)
    if sill: cbox(m,P(0,-.12,-h/2-.12),(w+.35,.30,.12),Rm,STONE,6,.02)
def tower(m,g):
    x,y=SITE['tower']; c=(x,y,g-.6); Z=.6
    lathe(m,c,[(4.35,-1),(4.35,Z+.55),(4.22,Z+.68),(3.62,Z+.72)],STONE,6,72)
    H=19.; zz=np.linspace(0,H,26); prof=[(2.12+1.30*(1-t/H)**1.35,Z+.6+t) for t in zz]
    lathe(m,c,prof,WHITE,8,96)
    T=Z+.6+H
    lathe(m,c,[(2.12,T),(2.30,T+.18),(2.30,T+.32),(2.62,T+.62),(3.05,T+.95),(3.28,T+1.0),(3.28,T+1.24),(3.2,T+1.3),(1.6,T+1.3)],IVORY,0,96)
    for a in np.linspace(0,2*np.pi,20,endpoint=False): cbox(m,(x+2.62*np.cos(a),y+2.62*np.sin(a),c[2]+T+.62),(.75,.20,.55),rot(a),IVORY,0,.03)
    G=T+1.3; ring=lambda r,z:[(x+r*np.cos(a),y+r*np.sin(a),c[2]+z) for a in np.linspace(0,2*np.pi,73)]
    for z,r in((G+.40,.028),(G+.75,.028),(G+1.12,.045)): tube(m,ring(3.12,z),r,DARK)
    for a in np.linspace(0,2*np.pi,28,endpoint=False): p=np.array([x+3.12*np.cos(a),y+3.12*np.sin(a),c[2]+G]); tube(m,[p,p+[0,0,.55],p+[0,0,1.12]],.032,DARK)
    lathe(m,c,[(1.86,G),(1.86,G+1.0),(1.98,G+1.06),(1.98,G+1.18),(1.80,G+1.2)],WHITE,0,64)
    B=G+1.2; Hh=2.35
    lathe(m,c,[(1.66,B),(1.66,B+Hh)],(.6,.75,.8),2,48)
    n=12
    for k in range(n):   # crossed glazing bars, as on old lanterns
        for d in(-1,1):
            tube(m,[(x+1.70*np.cos(a),y+1.70*np.sin(a),c[2]+z) for a,z in zip(np.linspace(0,d*2*np.pi/n*2,9)+k*2*np.pi/n,np.linspace(B,B+Hh,9))],.030,DARK,1,5)
    for z in(B+.02,B+Hh/2,B+Hh): tube(m,[(x+1.70*np.cos(a),y+1.70*np.sin(a),c[2]+z) for a in np.linspace(0,2*np.pi,49)],.042,DARK,1,5)
    lathe(m,c,[(.10,B-.1),(.34,B+.25),(.62,B+.7),(.70,B+1.15),(.62,B+1.6),(.34,B+2.05),(.10,B+2.2)],(1,.8,.5),4,24)
    D=B+Hh; lathe(m,c,[(1.62,D),(2.10,D-.02),(2.14,D+.12),(1.98,D+.22),(1.78,D+.62),(1.38,D+1.08),(.86,D+1.42),(.42,D+1.58),(.36,D+1.72),(.40,D+1.86),(.28,D+2.05),(.0,D+2.12)],RED,1,64)
    for k in range(16): a=k*2*np.pi/16; tube(m,[(x+r*np.cos(a),y+r*np.sin(a),c[2]+z+.015) for r,z in((1.98,D+.22),(1.78,D+.62),(1.38,D+1.08),(.86,D+1.42),(.42,D+1.58))],.030,(.20,.036,.028),1,5)
    top=c[2]+D+2.1; tube(m,[(x,y,top),(x,y,top+.8),(x,y,top+1.7)],.035,DARK); cbox(m,(x+.25,y,top+1.25),(.75,.03,.22),rot(.6),DARK,1,.01)
    rad=lambda z:2.12+1.30*(1-(z-Z-.6)/H)**1.35
    for ang,z in((-1.35,6.),(-1.95,11.),(-1.30,16.),(-2.55,8.3),(-2.6,14.2)):
        r=rad(z); Rm=rot(ang+np.pi/2); window(m,(x+(r+.0)*np.cos(ang),y+(r)*np.sin(ang),c[2]+z),Rm,.72,1.15,3,IVORY,(1,1))
        cbox(m,(x+(r+.02)*np.cos(ang),y+(r+.02)*np.sin(ang),c[2]+z+.78),(1.15,.22,.16),Rm,IVORY,0,.03)
    a=-1.62;r=rad(2.2);Rm=rot(a+np.pi/2);p=lambda q,dz:(x+(r+q)*np.cos(a),y+(r+q)*np.sin(a),c[2]+dz)
    cbox(m,p(.30,2.25),(1.95,1.0,2.9),Rm,WHITE,0,.05); cbox(m,p(.30,3.82),(2.3,1.3,.22),Rm,SLATE,5,.05)
    cbox(m,p(.80,2.05),(1.05,.10,2.1),Rm,TEAL,7,.03); 
    for i in range(4): cbox(m,p(1.25+.42*i,.95-.24*i),(2.0+.3*i,.55,.5),Rm,STONE,6,.05,.015)
def house(m,c,ang,L,Wd,h,pitch,front,roofbase=SLATE,walls=WHITE,wm=0,chim=(1,1),moss=.03):
    Rm=rot(ang); P=lambda x,y,z:np.array(c)+Rm@np.array([x,y,z]); rise=Wd/2*np.tan(pitch)
    v=[P(x,y,z) for x in(-L/2,L/2) for y,z in((-Wd/2,-1.2),(Wd/2,-1.2),(Wd/2,h),(0,h+rise),(-Wd/2,h))]
    m.add(v,[[0,1,2,3,4][::-1],[5,6,7,8,9],[0,5,9,4],[1,2,7,6],[0,1,6,5]],walls,wm)
    cbox(m,P(0,0,-.2),(L+.24,Wd+.24,.75),Rm,STONE,6,.05)
    sl=Wd/2/np.cos(pitch)+.32
    for s in(-1,1):
        ux=Rm@np.array([-s*1.,0,0]) if s>0 else Rm@np.array([1.,0,0]); uy=Rm@np.array([0,-s*np.cos(pitch),np.sin(pitch)])
        o=P(s*(L/2+.18) if s>0 else -(L/2+.18),s*(Wd/2+.24),h-.24*np.tan(pitch)+.02)
        slates(m,o,ux,uy,L+.36,sl,roofbase,moss)
    for i in range(int((L+.3)/.5)): cbox(m,P(-L/2-.05+.5*i+.2,0,h+rise+.12),(.48,.34,.16),Rm@ry(R.normal(0,.02)),np.array((.16,.165,.17))*R.uniform(.8,1.2),5,.05)
    for s,on in zip((-1,1),chim):
        if on:
            q=s*(L/2-.42); cbox(m,P(q,0,h+rise+.35),(.78,1.05,1.9),Rm,walls,wm,.04); cbox(m,P(q,0,h+rise+1.32),(.98,1.25,.18),Rm,STONE,6,.04)
            for d in(-.25,.25): lathe(m,P(q,d,h+rise+1.40),[(.15,0),(.13,.42),(.16,.46),(.10,.46),(.10,.1)],(.40,.17,.10),0,12)
    front(P,Rm)
def cottage(m,g):
    x,y=SITE['house']; L,Wd,h=10.2,5.4,3.0; ang=-.30
    def front(P,Rm):
        for q in(-3.6,-1.75,1.75,3.6): window(m,P(q,-Wd/2,1.72),Rm,1.0,1.35,3,WHITE,(1,1))
        cbox(m,P(0,-Wd/2-.03,1.18),(1.12,.12,2.2),Rm,(.20,.040,.034),7,.03); cbox(m,P(0,-Wd/2-.05,2.42),(1.5,.24,.20),Rm,IVORY,0,.03)
        cbox(m,P(0,-Wd/2-.6,.05),(1.9,1.1,.28),Rm,STONE,6,.05)
        Rl=Rm@rot(-np.pi/2); window(m,P(-L/2,0,3.75),Rl,.7,.95,3,WHITE,(1,1)); window(m,P(-L/2,-1.1,1.72),Rl,.8,1.2,3,WHITE,(1,1))
        # water butt, bench and logs
        lathe(m,P(-L/2+.1,-Wd/2-.5,-.05),[(.34,0),(.40,.45),(.34,.95),(.28,.95),(.28,.85),(0,.85)],WOOD,7,16)
        cbox(m,P(2.7,-Wd/2-.55,.52),(1.5,.42,.08),Rm,WOOD,7,.02)
        for d in(-.6,.6): cbox(m,P(2.7+d,-Wd/2-.55,.25),(.1,.36,.5),Rm,WOOD,7,.02)
    house(m,(x,y,g),ang,L,Wd,h,.76,front)
    Rm=rot(ang); q=np.array([x,y,g])+Rm@np.array([L/2+1.45,.35,0])   # lean-to
    def fr(P,Rq): window(m,P(0,-1.7,1.35),Rq,.8,.95,3,WHITE,(1,1))
    house(m,q,ang,3.0,3.4,2.0,.62,fr,SLATE,WHITE,0,(0,0),.08)
def store(m,g):
    x,y=SITE['store']; ang=.42
    def front(P,Rm):
        cbox(m,P(-.5,-1.93,1.02),(1.35,.12,1.95),Rm,TEAL,7,.03)
        for i in range(4): cbox(m,P(-1.0+.34*i,-2.0,1.02),(.03,.04,1.9),Rm,DARK,7,.005)
        cbox(m,P(-.5,-1.95,2.12),(1.9,.3,.24),Rm,STONE,6,.05); window(m,P(1.55,-1.9,1.35),Rm,.65,.65,3,(.35,.38,.36),(1,1))
        for i in range(3): lathe(m,P(-2.2+.05*i,-2.35-.5*i,-.1),[(.30,0),(.36,.35),(.30,.75),(0,.72)],np.array(WOOD)*(.8+.2*i),7,14)
        for i in range(5): cbox(m,P(2.9,-1.2+.1*i,.25+.02*i),(.75,.75,.40),Rm@rot(.3*i),(.15,.12,.08),7,.03) if i in(0,3) else None
    house(m,(x,y,g),ang,5.8,3.8,2.25,.70,front,np.array(SLATE)*1.05+np.array([.02,.015,0]),(.33,.315,.29),6,(0,0),.16)
def spline(pts,step):
    from scipy.interpolate import splprep,splev
    p=np.array(pts,float); t,_=splprep(p.T,s=0,k=min(3,len(p)-1)); q=np.array(splev(np.linspace(0,1,800),t)).T; d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
    s=np.arange(0,d[-1],step); return np.stack([np.interp(s,d,q[:,0]),np.interp(s,d,q[:,1])],1)
PATH=[(12.2,-16.8),(7.8,-15.2),(4.,-13.),(2.5,-8.5),(2.2,-3.),(-1.5,.6),(-6,3.5),(-10.2,5.6)]
WALLS=[[(-15.5,6.5),(-20.5,2.5),(-23,-5),(-21.5,-13)],[(-21.5,-13),(-17,-17.5),(-10,-19.),(-5.5,-18)],[(-4.2,-9.5),(-9,-7.6),(-15.5,-8.6),(-21.8,-9.4)],[(10.5,3.),(13.5,-1.5),(10.5,-5.5),(4.6,-4.6)],[(-3.8,-4.8),(-3.5,-1.4),(-6.8,.6)],[(12.5,8.5),(17,13),(16,19.5)]]
def rock(m,c,r,col,seed,mat=6,flat=1.):
    import math
    q=R.normal(0,1,(14,3)); 
    from scipy.spatial import ConvexHull
    q=q/np.linalg.norm(q,axis=1)[:,None]*R.uniform(.8,1.05,(14,1)); h=ConvexHull(q); v=q*np.array(r)*[1,1,flat]; f=[]
    for s,e in zip(h.simplices,h.equations): a,b,d=q[s]; f.append(list(s) if np.dot(np.cross(b-a,d-a),e[:3])>0 else list(s[::-1]))
    m.add(v@rot(R.uniform(0,6.28)).T+np.array(c),f,np.clip(np.array(col)*R.uniform(.7,1.3)+R.normal(0,.008,3),.02,1),mat)
def walls(m,gr):
    for w in WALLS:
        p=spline(w,.40); g=gr(p[:,0],p[:,1]); d=np.gradient(p,axis=0); a=np.arctan2(d[:,1],d[:,0]); gone=R.integers(3,len(p)-3) if len(p)>14 else -9
        for i,(q,z,t) in enumerate(zip(p,g,a)):
            top=1 if abs(i-gone)<2 else 3 if abs(i-gone)>3 else 2
            for k in range(top):
                n=2 if k<top-1 else 1
                for s in range(n):
                    o=(s-.5)*.34 if n==2 else 0; c=(q[0]-np.sin(t)*o+R.normal(0,.04),q[1]+np.cos(t)*o+R.normal(0,.04),z+.10+.27*k)
                    cbox(m,c,(R.uniform(.34,.56),R.uniform(.26,.4) if n==2 else .5,R.uniform(.24,.34)),rot(t+R.normal(0,.12))@rx(R.normal(0,.08)),np.clip(np.array([.255,.25,.235])*R.uniform(.65,1.35)+R.normal(0,.01,3),.03,1),6,.05,.025)
def path(m,gr):
    p=spline(PATH,.62); g=gr(p[:,0],p[:,1]); d=np.gradient(p,axis=0); a=np.arctan2(d[:,1],d[:,0]); slope=np.gradient(g)/.62
    for q,z,t,s in zip(p,g,a,slope):
        if s>.20:
            for k in range(2): cbox(m,(q[0]+k*.31*np.cos(t),q[1]+k*.31*np.sin(t),z+.05+k*.15),(.42,1.75+R.normal(0,.08),.42),rot(t+R.normal(0,.03)),np.array([.34,.325,.30])*R.uniform(.8,1.15),6,.045,.012)
        else:
            for o in(-.42,.38):
                o+=R.normal(0,.08); c=(q[0]-np.sin(t)*o+R.normal(0,.08),q[1]+np.cos(t)*o+R.normal(0,.08)); zz=gr(np.array([c[0]]),np.array([c[1]]))[0]
                cbox(m,(c[0],c[1],zz+.02),(R.uniform(.42,.62),R.uniform(.5,.78),.16),rot(t+R.normal(0,.25)),np.array([.36,.345,.315])*R.uniform(.75,1.15),6,.06,.04)
def jetty(m,gr):
    a=np.array([10.6,-17.2]);b=np.array([20.6,-20.6]);d=b-a;Ln=np.linalg.norm(d);u=d/Ln;t=np.arctan2(u[1],u[0]);n=np.array([-u[1],u[0]]); Rm=rot(t)
    for i in range(int(Ln/.95)):
        for k in range(3):
            for s in(-1,0,1):
                c=a+u*(i+.5+.25*(k%2))*.95+n*s*.86; cbox(m,(c[0],c[1],-.75+k*.62),(.92,.84,.60),Rm,np.array([.27,.262,.245])*R.uniform(.72,1.25)*(1 if k==2 else .55 if k==1 else .4),6,.05,.015)
    for i in range(int(Ln/1.55)):
        for s in(-.62,.62): c=a+u*(i+.5)*1.55+n*s; cbox(m,(c[0],c[1],.90),(1.50,1.20,.22),Rm,np.array([.42,.405,.37])*R.uniform(.82,1.1),6,.03,.006)
    for q in(.42,.70,.95):
        for s in(-1.02,1.02): c=a+d*q+n*s; lathe(m,(c[0],c[1],.98),[(.13,0),(.13,.32),(.21,.36),(.21,.46),(0,.5)],DARK,1,14)
    e=a+d*.955; tube(m,[(e[0],e[1],1.),(e[0],e[1],2.4),(e[0],e[1],3.7)],.06,DARK); lathe(m,(e[0],e[1],3.7),[(.20,0),(.22,.36)],(1,.8,.5),9,10); lathe(m,(e[0],e[1],4.05),[(.30,0),(.16,.16),(0,.24)],DARK,1,10)
    for s in(.1,.5): c=a+d*.8+n*1.30+u*s; tube(m,[(c[0],c[1],-.6),(c[0],c[1],.3),(c[0],c[1],1.05)],.035,DARK)
    for z in np.arange(-.4,1.0,.3): c=a+d*.8+n*1.30; tube(m,[(c[0]+u[0]*.1,c[1]+u[1]*.1,z),(c[0]+u[0]*.3,c[1]+u[1]*.3,z),(c[0]+u[0]*.5,c[1]+u[1]*.5,z)],.028,DARK)
def rowboat(m,c,ang,L=3.3,keel=False,col=(.62,.60,.54),inner=(.30,.21,.13),trim=TEAL,tilt=0.):
    Rm=rot(ang)@rx(tilt); xs=np.linspace(-1,1,17); v=[];n=9
    for x in xs:
        w=.62*(1-max(0,x)**2.6)*(1-.28*max(0,-x)**3); dz=.50+.20*x*x
        for q in np.linspace(-1,1,n): v.append((x*L/2,np.sign(q)*w*abs(q)**.75,(abs(q)**2.6)*dz))
    v=np.array(v); f=[[i*n+j,(i+1)*n+j,(i+1)*n+j+1,i*n+j+1] for i in range(16) for j in range(n-1)]; put=lambda p:p@Rm.T+np.array(c)
    m.add(put(v),[q[::-1] for q in f],col,7,True); vi=v*[.97,.93,1]+[0,0,.05]; m.add(put(vi),f,inner,7,True)
    m.add(put(v[:n]),[list(range(n))],trim,7)
    for s in(0,n-1): tube(m,put(v[s::n]+[0,0,.02]),.045,trim,7)
    for x in(-.55,.02,.55): cbox(m,put(np.array([[x*L/2,0,.40]]))[0],(.26,1.08 if x<.5 else .75,.05),Rm,(.36,.26,.16),7,.01)
    for s in(-1,1): tube(m,put(np.array([[-1.1,.25*s,.46],[0,.32*s,.48],[1.0,.22*s,.50]])),.03,(.45,.33,.2),7)
def build(gr):
    m=M(); g=lambda k:float(gr(np.array([SITE[k][0]]),np.array([SITE[k][1]]))[0])
    m2=M(); tower(m2,0.); T_=1.16; V=np.concatenate(m2.v); q=np.array([*SITE['tower'],0]); V=(V-q)*T_+q+[0,0,g('tower')]; m.v.append(V); m.f+=m2.f; m.c+=m2.c; m.m+=m2.m; m.sm+=m2.sm; m.uv+=m2.uv; m.n=m2.n; cottage(m,g('house')); store(m,g('store')); walls(m,gr); path(m,gr); jetty(m,gr)
    z=gr(np.array([7.2]),np.array([-19.]))[0]; rowboat(m,(7.2,-19.,z+.12),.5,tilt=.16)
    # clothes line, a small lamp by the path, creels
    for k,(x,y) in enumerate(((9.2,-12.8),(9.9,-13.3),(9.4,-13.6),(10.3,-12.7))): zz=gr(np.array([x]),np.array([y]))[0]; cbox(m,(x,y,zz+.22+.4*(k==3)*0),(.72,.5,.42),rot(k*.7),(.13,.10,.065),7,.05)
    return m
