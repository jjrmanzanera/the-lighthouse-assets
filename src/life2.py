# 2.0. Boats, animals and people IN the sea and light of the island: same water, same shadows, same reflections. python3 life2.py STATE SPP
import sys,os,time,json,re,numpy as np
from scene import *
import scene,stage,water,arch,extras,fl
from life import trawler,yacht,tender,coaster,dolphin,seal,gull,bird,fin
from arch import M,cbox,tube,lathe,rot,rx,ry
from fl import smooth,lace,fbm
from terrain import SITE
A_,B_=.0,.0
def at(u,v,z=0.):
    # the point of the sea that shows at (u,v) of the picture
    p=np.array([0.,0.])
    for _ in range(30):
        q=project(np.array([[p[0],p[1],z]]))[0]; p+=np.array([(u-q[0])*101,(q[1]-v)*150])
    return p
# name: kind, picture place, heading (0 to the right, + away from us), box in units (wide, high), box shift
def spots():
    S={}
    def add(n,kind,u,v,a,box,states,z=None,**k): S[n]=dict(kind=kind,p=at(u,v) if z is None else None,a=a,box=box,states=states,**k)
    for i,(u,v,a) in enumerate([(.15,.915,-.10),(.40,.945,-.04),(.64,.945,.05),(.865,.885,.22)]): add('trawler-r%d'%i,'trawler',u,v,a,(29,15),(0,1,2,3))
    for i,(u,v,a) in enumerate([(.86,.115,np.pi+.10),(.64,.13,np.pi+.04),(.13,.165,np.pi-.10)]): add('trawler-l%d'%i,'trawler',u,v,a,(29,15),(0,1,2,3))
    for i,(u,v,a) in enumerate([(.17,.20,.12),(.60,.175,.0),(.86,.185,-.12)]): add('yacht-r%d'%i,'yacht',u,v,a,(25,20),(0,1,2),up=4)
    for i,(u,v,a) in enumerate([(.86,.955,np.pi-.06),(.53,.955,np.pi),(.17,.945,np.pi+.10)]): add('yacht-l%d'%i,'yacht',u,v,a,(25,20),(0,1,2),up=4)
    for i,(u,v,a) in enumerate([(.17,.055,-.04),(.58,.050,0.),(.84,.060,.03)]): add('coaster-r%d'%i,'coaster',u,v,a,(46,15),(0,1,2,3,4,5),up=1.5)
    add('tender-a','tender',.86,.80,np.pi-.42,(28,15),(0,1))
    for i,(u,v,a) in enumerate([(.115,.885,-.3),(.42,.925,-.25),(.885,.835,2.8),(.80,.20,-.35)]):
        for k in 'ab': add('dolphins-%d%s'%(i,k),'dol'+k,u+(.016 if k=='b' else 0),v,a,(15,10),(0,1,2,3))
    S['tender-j']=dict(kind='moored',p=np.array([15.3,-22.3]),a=-.33,box=(17,14),states=(0,1))
    S['seal-a']=dict(kind='sealA',p=np.array([-42.2,-28.4]),z=1.1,a=0,box=(8,6),states=(0,1,2)); S['seal-b']=dict(kind='sealB',p=np.array([29.2,-23.2]),z=1.4,a=0,box=(9,7),states=(0,1,2))
    S['cormorant-a']=dict(kind='corm',p=np.array([18.7,-19.9]),z=1.,a=0,box=(8,7),states=(0,1,2,3)); S['cormorant-b']=dict(kind='corm',p=np.array([39.6,-15.]),z=.95,a=0,box=(8,7),states=(0,1,2,3))
    S['puffins-a']=dict(kind='pufA',p=np.array([-17,-28.6]),z=10.,a=0,box=(8,6),states=(1,)); S['puffins-b']=dict(kind='pufB',p=np.array([26.6,5.6]),z=8.3,a=0,box=(7,6),states=(1,))
    for i,(x,y,z,k) in enumerate([(-33,-22,20,'gullA'),(21,-27,17,'gullC'),(27,34,22,'gullB'),(-31,38,22,'gullA'),(4,-41,13,'gullB'),(-2,30,24,'gullC')]): S['gulls-%d'%i]=dict(kind=k,p=np.array([x,y]),z=z,a=0,box=(14,11),states=(0,1,2,3,4))
    S['keeper-a']=dict(kind='keeperA',p=np.array([0,0]),a=0,box=(5,6),states=(1,)); S['keeper-b']=dict(kind='keeperB',p=np.array([0,0]),a=0,box=(5,6),states=(1,)); S['keeper-c']=dict(kind='keeperC',p=np.array([0,0]),a=0,box=(5,6),states=(1,))
    return S
DIM=dict(trawler=(9.6,3.1),yacht=(8.6,2.4),tender=(9.,3.4),coaster=(24,4.6))
def wake(kind,p,a,H):
    c,s=np.cos(a),np.sin(a); L,B=DIM.get(kind,(9.,3.4)); pw=dict(trawler=1.,yacht=.55,tender=1.1,coaster=1.25,moored=.12)[kind]; ln=dict(trawler=15.,yacht=12.,tender=15.,coaster=26.,moored=3.)[kind]
    def f(q):
        N_=len(q); F=np.zeros(N_,np.float32); dz=np.zeros(N_,np.float32); fl_=np.zeros(N_,np.float32); X=(q[:,0]-p[0])*c+(q[:,1]-p[1])*s; Y=-(q[:,0]-p[0])*s+(q[:,1]-p[1])*c; i=np.where((X>-ln*1.7-L)&(X<L)&(np.abs(Y)<ln*.72))[0]
        if not len(i): return F,dz,fl_
        x,y=X[i],Y[i]; n=fbm(np.c_[x*.9,y*.9,0*x],.5,3,43); n2=fbm(np.c_[x*.5,y*1.4,0*x],1.1,3,44); b=np.maximum(0,L*.46-x); ay=np.abs(y); 
        arm=np.exp(-((ay-(B*.42*np.minimum(1,b/2.2)+.30*b+.45*n))/(.20+.05*b))**2)*np.exp(-b/(ln*.55))*(b>0); core=np.exp(-(y/(B*.40+.05*np.maximum(0,-x-L*.4)))**2)*smooth(-L*.36,-L*.5,x)*np.exp(-np.maximum(0,-x-L*.45)/(ln*.75)); side=np.exp(-((ay-B*.5)/.42)**2)*(np.abs(x)<L*.48)*(.35+.65*smooth(-.2*L,.45*L,x)); bow=np.exp(-((x-L*.44)/.9)**2-(y/(B*.42))**2)
        F[i]=pw*np.clip((arm*1.0+core*1.05*(.75+.9*n2)+side*.9+bow*.9)*(.9+.9*n),0,1.1); ph=np.cos((b*.94+ay*.40)*2*np.pi/2.9); dz[i]=pw*(.17*arm+.10*ph*np.exp(-((ay-.24*b)/(.22*b+.5))**2)*np.exp(-b/(ln*.6))*(b>0)+.16*side+.30*bow-.10*core); fl_[i]=np.clip(core*pw*.9+np.exp(-(x/(L*.55))**2-(y/(B*.8))**2)*.55,0,.92); return F,dz,fl_
    return f
def splash(p,rings):
    def f(q):
        N_=len(q); F=np.zeros(N_,np.float32); dz=F.copy(); fl_=F.copy()
        for x,y,r in rings:
            X,Y=q[:,0]-p[0]-x,q[:,1]-p[1]-y; i=np.where(np.hypot(X,Y)<r*4)[0]; R=np.hypot(X[i],Y[i]); n=fbm(np.c_[q[i],0*R],.9,3,47); F[i]=np.maximum(F[i],np.clip(np.exp(-(R/(r*.62))**2)*(.75+1.6*n)+.55*np.exp(-((R-r)/.22)**2)*(.6+1.6*n)+.22*np.exp(-((R-r*1.9)/.25)**2)*(.5+2*n),0,1)); dz[i]+=.06*np.cos(R*2*np.pi/(r*.8))*np.exp(-R/(r*1.5)); fl_[i]=np.maximum(fl_[i],np.exp(-(R/r)**2)*.5)
        return F,dz,fl_
    return f
RING=dict(dola=[(3.2,-.05,.6),(-2.2,-1.2,.9),(-.6,2.6,.8),(.1,1.2,.5)],dolb=[(2.3,-.6,.9),(-2.5,1.4,.6),(.6,.3,.5),(-2.9,-1.6,.8)])
def crew(m,gr):
    # work at the jetty: two people, crates on the deck
    J=lambda x,y,z:np.array([x,y,z]); return m
def thing(n,s,Z,gr):
    k=s['kind']; m=M(); a=s['a']; x,y=s['p']
    if k in DIM or k=='moored':
        nm='tender' if k=='moored' else k; {'trawler':trawler,'yacht':yacht,'tender':tender,'coaster':coaster}[nm](m); L,B=DIM[nm]; c,q=np.cos(a),np.sin(a); f=lambda t,u:float(Z(x+c*t-q*u,y+q*t+c*u)); zc=np.mean([f(t*L,u*B) for t in(-.4,-.2,0,.2,.4) for u in(-.4,0,.4)]); g=.8 if L<20 else .45
        pit=np.clip(np.mean([f(.35*L,u*B)-f(-.35*L,u*B) for u in(-.3,0,.3)])/(.7*L)*g,-.16,.16); rol=np.clip((f(0,.5*B)-f(0,-.5*B))/B*.5,-.18,.18)+(.13 if nm=='yacht' else 0)
        if k!='moored': extras.person(m,(-.6,.55,.62) if nm=='trawler' else (-2.3,-.3,.62) if nm=='yacht' else (-3.,.9,.62),.2,(.62,.42,.05)) if nm!='coaster' else None
        R_=rot(a)@ry(-pit)@rx(rol); m.v=[np.asarray(v)@R_.T+np.array([x,y,zc-.10]) for v in m.v]
        if k=='moored':
            jz=2.2; H=lambda t,u:SITE['jetty']  # crates and people along the deck
            for (px,py),an,co in(((17.4,-18.9),-2.0,(.62,.42,.05)),((15.6,-17.9),-.6,(.05,.12,.22))): extras.person(m,(px,py,DECK(px,py)),an,co,s=1.1)
            for i,(px,py) in enumerate(((18.3,-19.2),(18.9,-19.5),(18.5,-19.0))): cbox(m,(px,py,DECK(px,py)+.24+(.44 if i==2 else 0)),(.72,.5,.42),rot(-.4+.3*i),((.36,.26,.15),(.09,.17,.27),(.48,.20,.08))[i],7,.03)
        return m
    if k[:3]=='dol':
        z0=np.mean([float(Z(x+i,y+j)) for i in(-2,0,2) for j in(-1.5,0,1.5)]); w=lambda i,j:.6*(float(Z(x+i,y+j))-z0)
        T=[((1.6,.6,.62),0.,1.),((-2.2,-1.2,-.30),.05,.75),((-.6,2.6,-.52),-.03,.8)] if k=='dola' else [((2.3,-.6,-.36),-.05,.8),((-1.0,.9,.80),.03,1.05),((-2.9,-1.6,-.5),0.,.8)]
        for (i,j,h),b,be in T: dolphin(m,(x+i,y+j,z0+w(i,j)+h),a+b,be,pitch=-.03)
        return m
    if k=='keeperA': hx,hy=SITE['house']; q=np.array([hx,hy])+[np.sin(-.30)*4.1+.6,-np.cos(-.30)*4.1]; s['p']=q; s['z']=G(gr,q)+1; extras.person(m,(*q,G(gr,q)),-1.3); return m
    if k=='keeperB': p=arch.spline(arch.PATH,.62); q=p[int(len(p)*.80)]; s['p']=q[:2]; s['z']=G(gr,q)+1; extras.person(m,(q[0],q[1],G(gr,q)+.12),1.9,(.05,.12,.22)); return m
    if k=='keeperC': q=np.array([17.0,-18.2]); s['p']=q; s['z']=DECK(*q)+1; extras.person(m,(*q,DECK(*q)),-.8); return m
    o=np.array([x,y,s['z']])
    if k=='sealA': seal(m,o,-2.5,3.6,(.46,.44,.40))
    if k=='sealB': seal(m,o+[-.6,.6,.1],-.6,3.5,(.47,.45,.41)); seal(m,o+[1.4,-.9,0],-2.2,2.7,(.56,.53,.47))
    G3=dict(gullA=((-3.4,.6,1.5,.3,.5,.35),(.2,1.8,2.,.5,.1,.2),(2.9,-1.2,.4,.2,.8,.3)),gullB=((-2.4,-1.6,.6,2.6,.1,-.3),(1.4,.8,1.5,2.9,.7,-.35),(3.6,2.4,1.,2.7,.3,-.2),(-3.8,2.2,1.6,2.8,.6,-.4)),gullC=((-1.2,.2,.8,-.5,.25,.5),(1.7,.9,.3,-.8,.6,.4)))
    for X,Y,Z_,b,l,r in G3.get(k,()): gull(m,o+[X,Y,Z_],b,l,1.55,r)
    if k=='corm': bird(m,o+[-.6,0,0],-1.9,2.6,(.022,.026,.026),0,(.35,.28,.12),'corm'); bird(m,o+[1.1,.3,0],-1.0,2.4,(.026,.030,.028),0,(.35,.28,.12),'corm')
    P=((.02,.022,.025),(.74,.73,.70),(.78,.20,.03),'puffin')
    for X,Y,b in dict(pufA=((-1.7,.3,-1.9),(-.7,-.7,-1.2),(.4,.6,-2.3),(1.6,-.3,-1.5)),pufB=((-.8,.1,-1.0),(.6,-.3,-2.2))).get(k,()): bird(m,o+[X,Y,0],b,2.6,*P)
    return m
def G(gr,q): return float(gr(np.array([q[0]]),np.array([q[1]]))[0])
TOPS=None
def DECK(x,y):
    # height of the jetty at a point, from its own stones
    d=(TOPS[:,0]-x)**2+(TOPS[:,1]-y)**2; q=TOPS[d<.55]; return float(np.percentile(q[:,2],60)) if len(q) else 1.9
def box(s,z):
    c=project(np.array([[*s['p'],z+s.get('up',0)]]))[0]; w,h=s['box']; k=1/101*(1+.0*z); w2,h2=w*k/2,h*k/2/ASP; return [max(0.,c[0]-w2),max(0.,c[1]-h2),min(1.,c[0]+w2),min(1.,c[1]+h2)]
def sets(names,B):
    out=[]
    for n in names:
        for g in out:
            if all(B[n][0]>=B[m][2] or B[n][2]<=B[m][0] or B[n][1]>=B[m][3] or B[n][3]<=B[m][1] for m in g): g.append(n); break
        else: out.append([n])
    return out
if __name__=='__main__':
    st,spp=int(sys.argv[1]),int(sys.argv[2]); only=sys.argv[3].split(',') if len(sys.argv)>3 else None; OUT='final2/life'; os.makedirs(OUT,exist_ok=True); S=spots(); N0=[n for n in S if st in S[n]['states'] and (not only or any(n.startswith(o) for o in only))]
    raw=np.load('geo/island_raw.npz'); hm=raw['hm']; hx,hy,hh=float(raw['hx0']),float(raw['hy0']),float(raw['hh']); gr=lambda x,y:fl.samp(np.stack([np.atleast_1d(x),np.atleast_1d(y)],1),hm,hx,hy,hh)
    m=M(); 
    try: arch.jetty(m,gr)
    except Exception as e: print('jetty',e)
    TOPS=np.concatenate([np.asarray(v) for v in m.v]) if m.v else np.zeros((1,3)); TOPS=TOPS[TOPS[:,2]<3.2]
    w=water.make(st,lod=3.); from scipy.spatial import cKDTree; T=cKDTree(w['v'][:,:2]); Z=lambda x,y:w['v'][T.query([x,y],k=4)[1],2].mean()
    X={n:thing(n,S[n],Z,gr) for n in N0}; B={n:box(S[n],S[n].get('z',0)) for n in N0}; G_=sets(N0,B); print(st,[len(g) for g in G_],flush=True)
    for gi,g in enumerate(G_):
        g=[n for n in g if not os.path.exists('%s/%d-%s.npz'%(OUT,st,n))]
        if not g: continue
        t=time.time(); wk=[]
        for n in g:
            s=S[n]; k=s['kind']
            if k in DIM or k=='moored': wk.append(wake(k,s['p'],s['a'],0))
            elif k[:3]=='dol': c,q=np.cos(s['a']+.35),np.sin(s['a']+.35); wk.append(splash(s['p'],RING[k]))
        W=1092; reset(W,round(W*ASP),spp); bpy.context.scene.render.use_persistent_data=True; bpy.context.scene.render.use_crop_to_border=True; _,Mt=stage.build(st,1.,False,wk)
        q=N('sail'); at_=q.attr('col'); b1=q.new('ShaderNodeBsdfDiffuse'); b2=q.new('ShaderNodeBsdfTranslucent'); q.l(at_.outputs[0],b1.inputs[0]); q.l(at_.outputs[0],b2.inputs[0]); mx=q.new('ShaderNodeMixShader'); mx.inputs[0].default_value=.35; q.l(b1.outputs[0],mx.inputs[1]); q.l(b2.outputs[0],mx.inputs[2]); q.l(mx.outputs[0],q.o.inputs[0]); mats=Mt['arch'][:9]+[q.m]
        for n in g: m=X[n]; mesh('life-'+n,np.concatenate(m.v),m.f,mats,{'col':('FACE','FLOAT_COLOR',np.concatenate(m.c)),'uvw':('POINT','FLOAT_VECTOR',np.zeros((m.n,3)))},m.sm,m.m)
        groups(['sky']+list(AZ)+['lamp','win'],stage.AOVS); world(); stage.night_lights(gr)
        for k in AZ: sun(k,*AZ[k],k)
        for n in g:
            b=B[n]; r=bpy.context.scene.render; r.use_border=True; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=b[0],b[2],1-b[3],1-b[1]; f='%s/%d-%s.exr'%(OUT,st,n); render(os.path.abspath(f)); json.dump(b,open(f[:-4]+'.json','w'))
            os.system('python3 src2_f/develop.py %s %s/tmp-%d-%s.npz >/dev/null 2>&1 && mv %s/tmp-%d-%s.npz %s && rm %s'%(f,OUT,st,n,OUT,st,n,f[:-4]+'.npz',f)); print(n,round(time.time()-t),flush=True)
