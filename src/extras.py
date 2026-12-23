# 2.0: what grows, lies and wears on the same island. The volume, the plan and the buildings stay as they were
import numpy as np
from fl import *
from terrain import SITE,D,P,GX0,GY0,GH
import arch
from arch import M,cbox,lathe,tube,rot,rx,ry,quad,rock,WHITE,IVORY,DARK,WOOD,TEAL,RED,STONE,SLATE
TRACKS=[[(-10.5,5.5),(-15,-1),(-16.5,-8),(-13,-13.5),(-7,-16.5),(-3.6,-14)],[(4,-1.8),(9,.5),(14.5,1.5),(20,4.5),(27,7)],[(-13.5,7.5),(-20,11),(-25,17)],[(-6,-19.5),(-10,-24),(-18,-27)]]
def lerp(a,b,t): return a+(b-a)*t[:,None]
def ground(v,f,col,g,n,gc):
    from scipy.spatial import cKDTree
    x,y,z=v.T; nz=n[:,2]; b=lambda fr,o,s:fbm(v,fr,o,s); a1,a2,a3,a4=b(.13,4,401),b(.5,4,402),b(1.6,3,403),b(5.5,2,404); d=samp(v[:,:2],D,GX0,GY0,GH)
    tr=np.concatenate([arch.spline(t,.25) for t in TRACKS]); td=cKDTree(tr).query(v[:,:2],distance_upper_bound=4)[0]; track=(1-smooth(.18,.62,td+.55*a2+.25*a3))*np.clip(.55+2.2*a1,.12,1)
    bare=smooth(.17,.30,b(.21,4,405)+.18*a2)*smooth(2,6,d); q=np.hypot(x-SITE['house'][0],y-SITE['house'][1]); yard=(1-smooth(5.6,8.2,q+2.4*a2))*.55*np.clip(.6+2*a2,0,1); gap=np.clip(np.maximum.reduce([track*.95,bare*.90,yard]),0,1)*(g>.02)*(z>2.0)
    soil=np.array([.150,.112,.074])*(1+.5*a3+.35*a4)[:,None]; soil=lerp(soil,np.array([.25,.21,.155]),np.clip(.2+1.8*a2,0,1)*.5); peb=wor(v,2.6,411); soil=lerp(soil,np.array([.33,.32,.29]),smooth(.36,.20,peb[0])*(peb[2]>.45)*.75)
    # turf in several greens: rye, fescue, moss, dry stalks
    lush=np.array([.066,.205,.050]);fesc=np.array([.150,.215,.082]);mossy=np.array([.088,.150,.030]);dry=np.array([.285,.245,.115]); gc2=lerp(gc,np.tile(lush,(len(v),1)),smooth(.02,.30,b(.11,4,421))*.65); gc2=lerp(gc2,np.tile(fesc,(len(v),1)),smooth(.06,.30,b(.17,4,422))*.7); gc2=lerp(gc2,np.tile(mossy,(len(v),1)),smooth(.05,.28,b(.33,4,423))*.6); gc2=lerp(gc2,np.tile(dry,(len(v),1)),smooth(.10,.36,b(.24,4,424))*.55); gc2*=1.34*(1+.45*a3+.25*a4)[:,None]
    c=np.where((g>.02)[:,None],lerp(col,gc2*.80,g),col); c=lerp(c,soil,gap)
    # rock: worn faces, rain stains, dark cracks, green weed at the tide line, moss on the ledges
    r=1-g; st=fbm(np.c_[v[:,:2]*1.1,z*.14],1.,4,431); c*=(1-.34*r*smooth(.02,.26,st)*smooth(1,4,z)*(nz<.7))[:,None]; f1,f2,_=wor(v*[1,1,.55],1.25,432); c*=(1-.42*r*smooth(.07,.0,f2-f1))[:,None]; f1,f2,_=wor(v*[1,1,1.6],3.4,433); c*=(1-.22*r*smooth(.09,.0,f2-f1))[:,None]
    ms=smooth(.0,.22,b(.42,4,434)+.10*a3)*smooth(.30,.62,nz)*smooth(3.0,5.0,z)*r*(1-gap); c=lerp(c,np.array([.105,.140,.030])*np.ones_like(c)*(1+.6*a4)[:,None],ms*.78)
    alg=smooth(.02,.24,b(.7,4,435))*smooth(.2,.5,z)*(1-smooth(.9,1.7,z))*smooth(-.2,.35,nz); c=lerp(c,np.array([.070,.115,.022]),alg*.6); lic=smooth(.20,.34,b(1.9,3,436)+.2*a2)*r*smooth(3.4,6,z); c=lerp(c,np.array([.52,.52,.45]),lic*.6)
    return np.clip(c,.006,.9).astype(np.float32),(g*(1-np.clip(gap*1.25,0,1))).astype(np.float32),gc2.astype(np.float32),gap.astype(np.float32)
def pick(v,f,w,cnt,r):
    tri=v[f]; ar=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2; cs=np.cumsum(ar*np.maximum(w,0)); k=np.searchsorted(cs,r.random(cnt)*cs[-1]); a=r.random((cnt,2)); m=a.sum(1)>1; a[m]=1-a[m]; q=tri[k]; return q[:,0]+a[:,:1]*(q[:,1]-q[:,0])+a[:,1:]*(q[:,2]-q[:,0]),f[k,0]
def tussocks(v,f,g,n,gc,r=None,cnt=5200):
    # long grass in clumps, thicker by the walls and along the edge
    from scipy.spatial import cKDTree
    r=np.random.default_rng(17); c0=v[f].mean(1); wl=np.concatenate([arch.spline(w,.4) for w in arch.WALLS]); wd=cKDTree(wl).query(c0[:,:2],distance_upper_bound=5)[0]; near=np.exp(-(wd/.75)**2)*2.6; patch=smooth(.05,.26,fbm(c0,.19,4,441))*.9; h=np.hypot(c0[:,0]-SITE['house'][0],c0[:,1]-SITE['house'][1]); pd=np.hypot(c0[:,0]-SITE['tower'][0],c0[:,1]-SITE['tower'][1]); w=g[f].mean(1)*(near+patch)*smooth(5.5,7,h)*smooth(5,6.2,pd)
    p,vi=pick(v,f,w,cnt,r); m=30; ang=r.random((cnt,m))*6.283; rad=.16*np.sqrt(r.random((cnt,m))); S=r.uniform(.55,1.25,cnt)[:,None]; L_=S*r.uniform(.45,1.05,(cnt,m)); base=np.stack([p[:,None,0]+rad*np.cos(ang),p[:,None,1]+rad*np.sin(ang),np.repeat(p[:,2:3],m,1)-.03],-1); out=np.stack([np.cos(ang)*.40+.34,np.sin(ang)*.40-.42,0*ang],-1)
    side=np.stack([-np.sin(ang),np.cos(ang),0*ang],-1)*.024; mid=base+out*L_[...,None]*.24+np.array([0,0,1.])*L_[...,None]*.62; tip=base+out*L_[...,None]*.80+np.array([0,0,1.])*L_[...,None]*.80; V=np.stack([base-side,base+side,mid+side*.8,mid-side*.8,tip],2).reshape(-1,3); i=np.arange(cnt*m)*5; F=np.concatenate([np.stack([i,i+1,i+2],1),np.stack([i,i+2,i+3],1),np.stack([i+3,i+2,i+4],1)])
    c=gc[vi][:,None]*r.uniform(.75,1.35,(cnt,m,1)); st=(r.random((cnt,m))<.24)[...,None]; c=np.where(st,np.array([.36,.30,.155])*r.uniform(.7,1.2,(cnt,m,1)),c); C=np.stack([c*.38,c*.38,c,c,c*1.4],2).reshape(-1,3); return V.astype(np.float32),F.astype(np.int32),np.clip(C,.004,.8).astype(np.float32)
def heather(v,f,g,n,cnt=2300):
    # low cushions of heather and gorse: woody leaves with flowering tips
    r=np.random.default_rng(23); c0=v[f].mean(1); d=samp(c0[:,:2],D,GX0,GY0,GH); h=np.hypot(c0[:,0]-SITE['house'][0],c0[:,1]-SITE['house'][1]); t=np.hypot(c0[:,0]-SITE['tower'][0],c0[:,1]-SITE['tower'][1]); w=smooth(.09,.24,fbm(c0,.105,4,451)+.25*fbm(c0,.6,3,452))*(g[f].mean(1)>.35)*smooth(1.2,3,d)*smooth(7,10,h)*smooth(6.2,8.5,t); w=w+.55*smooth(.04,.2,fbm(c0,.4,3,453))*(c0[:,0]<-14)*(c0[:,1]>8)*(g[f].mean(1)>.35)
    p,vi=pick(v,f,w,cnt,r); m=120; S=r.uniform(.24,.62,cnt)[:,None]; u=r.normal(0,1,(cnt,m,3)); u/=np.linalg.norm(u,axis=2)[...,None]; u[...,2]=np.abs(u[...,2]); rr=r.random((cnt,m))**.4; q=p[:,None]+u*rr[...,None]*S[...,None]*[1,1,.66]; a=r.random((cnt,m))*6.283; s1=np.stack([np.cos(a),np.sin(a),.5*np.sin(3*a)],-1)*.040; up=(u*.6+[0,0,.7])*r.uniform(.07,.15,(cnt,m,1)); V=np.stack([q-s1,q+s1,q+up],2).reshape(-1,3); F=np.arange(cnt*m*3).reshape(-1,3)
    kind=(r.random(cnt)<.16)[:,None]; tipf=(rr>.72)&(u[...,2]>.12)&(r.random((cnt,m))<.62); leaf=np.where(kind[...,None],np.array([.070,.135,.036]),np.array([.098,.104,.045]))*r.uniform(.6,1.4,(cnt,m,1)); c=leaf*(.45+.75*rr[...,None]); fl=np.where(kind[...,None],np.array([.70,.46,.03]),np.array([.36,.105,.27]))*r.uniform(.7,1.25,(cnt,m,1)); c=np.where(tipf[...,None],fl,c)
    code=np.where(tipf,np.where(kind,1.,.5),0.); return V.astype(np.float32),F.astype(np.int32),np.repeat(np.clip(c,.004,.85).reshape(-1,3),3,0).astype(np.float32),np.repeat(code.reshape(-1),3).astype(np.float32)
def stones(v,f,g,gr,cnt=230):
    r=np.random.default_rng(29); m=M(); c0=v[f].mean(1); w=(g[f].mean(1)>.1)*(.12+smooth(.05,.25,fbm(c0,.3,3,461))*1.); h=np.hypot(c0[:,0]-SITE['house'][0],c0[:,1]-SITE['house'][1]); p,_=pick(v,f,w*smooth(6,8,h)*smooth(5,7,np.hypot(c0[:,0]-SITE['tower'][0],c0[:,1]-SITE['tower'][1])),cnt,r)
    keep=arch.R; arch.R=np.random.default_rng(31)
    for q in p: s=.10+.42*r.random()**3.2; rock(m,q+[0,0,s*.12],(s*1.25,s,s*.7),np.array((.27,.265,.25)) if r.random()<.7 else np.array((.36,.35,.31)),0)
    arch.R=keep; return m
def puddles(gr):
    # still water where the ground holds it: in the path, in the bare soil and in hollows of the rock
    r=np.random.default_rng(37); S=[(1.9,-6.4,.95,.55),(2.7,-10.4,.8,.5),(-3.7,1.8,1.0,.6),(-8.3,4.4,.8,.5),(6.4,-15.6,1.2,.7),(9.7,-14.6,.9,.6),(-16.2,-7.3,1.,.6),(-13.4,-12.9,1.15,.6),(-9.,-15.6,.9,.55),(12.2,1.2,1.1,.6),(17.,3.,.9,.5),(-18.4,9.9,1.,.6),(1.0,.0,.7,.45),(8.0,-1.2,.85,.5),(-14.6,-30.6,1.1,.6),(-2.5,-31.2,.9,.5),(8.4,-26.5,1.1,.7),(31.5,8.2,.9,.5),(-28.6,16.,1.1,.6),(5.,-18.4,1.3,.7)]; V=[];F=[];n=0
    for x,y,a,b in S:
        t=np.linspace(0,2*np.pi,40,endpoint=False); k=1+.24*np.sin(2*t+r.uniform(0,6))+.16*np.sin(3*t+r.uniform(0,6))+.09*np.sin(5*t+r.uniform(0,6)); th=r.uniform(0,3.1); px=a*k*np.cos(t);py=b*k*np.sin(t); X=x+px*np.cos(th)-py*np.sin(th); Y=y+px*np.sin(th)+py*np.cos(th); z=np.percentile(gr(X*.6+x*.4,Y*.6+y*.4),38)+.055; V.append(np.c_[np.r_[x,X],np.r_[y,Y],np.full(41,z)]); F+= [[n,n+1+i,n+1+(i+1)%40] for i in range(40)]; n+=41
    return np.concatenate(V).astype(np.float32),np.array(F,np.int32)
def person(m,c,a,coat=(.62,.42,.05),trousers=(.05,.06,.08),hat=(.60,.40,.05),s=1.05):
    Rm=rot(a); P=lambda x,y,z:np.array(c)+Rm@(np.array([x,y,z])*s)
    for q in(-1,1): tube(m,[P(.05*q,.10*q,.0),P(.0,.10*q,.45),P(0,.09*q,.88)],.085*s,trousers,0,8); cbox(m,P(.05*q+.05,.10*q,.05),(.30*s,.13*s,.11*s),Rm,(.03,.03,.03),ch=.02)
    lathe(m,P(0,0,.78),[(.0,0),(.21*s,.02),(.22*s,.25*s),(.24*s,.52*s),(.17*s,.68*s),(.07*s,.74*s)],coat,0,14)
    for q in(-1,1): tube(m,[P(0,.22*q,1.38),P(.10,.29*q,1.12),P(.25,.24*q,.98)],.065*s,coat,0,8)
    lathe(m,P(.02,0,1.50),[(0,0),(.09*s,.03),(.115*s,.13*s),(.09*s,.22*s),(0,.25*s)],(.50,.33,.25),0,12); lathe(m,P(.01,0,1.62),[(.135*s,0),(.12*s,.09*s),(.07*s,.15*s),(0,.16*s)],hat,0,12)
def pots(m,c,k,r,col=(.05,.06,.055)):
    for i in range(k): q=np.array(c)+[(i%3)*.86*np.cos(r),(i%3)*.86*np.sin(r),.24+.46*(i//3)]; cbox(m,q,(.74,.52,.42),rot(r+arch.R.normal(0,.10)),col,5,.12); tube(m,[q+[-.3,0,.2],q+[0,0,.30],q+[.3,0,.2]],.03,(.28,.20,.10),7)
def details(m,gr):
    # small things of a place where somebody lives. Added after the old build, so no stone of it moves
    arch.R=np.random.default_rng(2026); R=arch.R; g=lambda x,y:float(gr(x,y)[0]); hx,hy=SITE['house']; hz=g(hx,hy); A=-.30; Rm=rot(A); H=lambda x,y,z:np.array([hx,hy,hz])+Rm@np.array([x,y,z]); L,W=10.2,5.4
    for s in(-1,1): tube(m,[H(-L/2-.2,s*(W/2+.36),2.74),H(0,s*(W/2+.36),2.71),H(L/2+.2,s*(W/2+.36),2.68)],.075,(.045,.05,.055),1,6)
    tube(m,[H(L/2-.05,-W/2-.36,2.66),H(L/2-.1,-W/2-.12,2.3),H(L/2-.1,-W/2-.12,0)],.055,(.045,.05,.055),1,6)
    lathe(m,H(-L/2-1.0,1.6,-.1),[(0,0),(1.05,0),(.95,.5),(.55,1.05),(0,1.3)],(.075,.052,.036),7,18)       # peat stack
    for i in range(26): a=R.uniform(0,6.28);r=R.uniform(.3,1.0); cbox(m,H(-L/2-1.+r*np.cos(a),1.6+r*np.sin(a),1.22-1.0*r+.08),(.42,.20,.14),rot(a)@rx(.2),np.array((.085,.058,.040))*R.uniform(.7,1.4),7,.03)
    p0,p1=H(6.9,-3.4,0),H(11.6,-2.0,0); z0,z1=g(*p0[:2]),g(*p1[:2])                                          # clothes line
    for p,z in((p0,z0),(p1,z1)): tube(m,[(p[0],p[1],z-.1),(p[0],p[1],z+1.),(p[0],p[1],z+2.05)],.05,WOOD,7)
    q0=np.array([p0[0],p0[1],z0+1.95]);q1=np.array([p1[0],p1[1],z1+1.95]); tube(m,[q0+(q1-q0)*t-[0,0,.55*t*(1-t)] for t in np.linspace(0,1,9)],.014,(.5,.5,.48))
    for t,w,h,c in((.16,.62,.80,WHITE),(.33,.80,1.05,(.60,.62,.60)),(.52,.45,.62,(.30,.055,.045)),(.66,.52,.72,(.10,.16,.24)),(.83,.75,.95,IVORY)):
        u=(q1-q0)/np.linalg.norm(q1-q0); c0=q0+(q1-q0)*t-[0,0,.55*t*(1-t)]; n=np.array([.30,-.28,0]); V=[c0-u*w/2,c0+u*w/2,c0+u*w/2+n*.5-[0,0,h*.55],c0-u*w/2+n*.4-[0,0,h*.55],c0+u*w/2+n*1.1-[0,0,h],c0-u*w/2+n*.9-[0,0,h]]; m.add(V,[[0,1,2,3],[3,2,4,5]],c,0,True)
    bx,by=9.3,1.1                                                                                             # vegetable patch in the walled yard
    for k in range(5):
        for j in range(11):
            x=bx-1.7+.86*k*np.cos(.2)+.0;y=by-3.9+.42*j;z=g(x,y); cbox(m,(x,y,z+.03),(.46,.44,.18),rot(R.normal(0,.2)),np.array((.095,.066,.044))*R.uniform(.8,1.25),7,.06)
            if R.random()<.8: s=R.uniform(.12,.20); lathe(m,(x+R.normal(0,.03),y,z+.10),[(0,0),(s,.05),(s*1.15,.14),(s*.6,.22),(0,.2)],np.array(((.09,.20,.06),(.13,.21,.12),(.07,.16,.05))[k%3])*R.uniform(.8,1.25),0,7)
    # the pier: fenders, ropes, weed on the foot, pots and a crane post
    a=np.array([10.6,-17.2]);b=np.array([20.6,-20.6]);d=b-a;u=d/np.linalg.norm(d);n=np.array([-u[1],u[0]]);t=np.arctan2(u[1],u[0]); at=lambda s,o,z:np.array([*(a+d*s+n*o),z])
    for s in(.36,.56,.76,.92):
        for o in(-1.36,): lathe(m,at(s,o,.28),[(.10,-.26),(.30,-.22),(.36,0),(.30,.22),(.10,.26)],(.022,.022,.024),0,14)
    pots(m,at(.12,.55,.98),5,t); pots(m,at(.30,.72,.98),3,t+.1,(.055,.045,.03))
    for s,o in((.44,.55),(.88,-.45)):
        for k in range(4): r=.34-.06*k; tube(m,[at(s,o,1.03+.055*k)+[r*np.cos(q),r*np.sin(q),0] for q in np.linspace(0,6.283,19)],.035,(.38,.31,.19),7,5)
    tube(m,[at(.66,.80,.95),at(.66,.80,2.2),at(.66,.80,3.1)],.09,(.30,.055,.045),1,8); tube(m,[at(.66,.80,3.05),at(.70,-.2,3.5),at(.72,-1.5,3.45)],.06,(.30,.055,.045),1,8); tube(m,[at(.72,-1.5,3.45),at(.72,-1.5,2.4)],.015,DARK)
    for i in range(900):
        s=R.random();o=R.choice([-1.33,1.33])+R.normal(0,.03);z=R.uniform(-.3,.42)*R.random()**.3; q=at(s,o,z); w=R.uniform(.05,.12); e=np.array([u[0],u[1],0])*w; m.add([q-e,q+e,q+e*.4-[0,0,R.uniform(.1,.32)]+np.array([n[0],n[1],0])*np.sign(o)*.05],[[0,1,2]],np.array((.060,.052,.016))*R.uniform(.6,1.5),0)
    # moss and small plants on the walls, gravel along the path
    for w in arch.WALLS:
        p=arch.spline(w,.23); zz=gr(p[:,0],p[:,1])
        for q,z in zip(p,zz):
            if R.random()<.34: rock(m,(q[0]+R.normal(0,.12),q[1]+R.normal(0,.12),z+R.uniform(.35,.88)),(R.uniform(.09,.22),R.uniform(.08,.18),.06),np.array(((.085,.125,.028),(.13,.15,.05),(.42,.42,.36))[R.integers(0,3)]),0,0)
            if R.random()<.30: s=R.uniform(.10,.22); rock(m,(q[0]+R.normal(0,.55),q[1]+R.normal(0,.55),z+.03),(s*1.3,s,s*.7),np.array((.25,.245,.23)),0)
    p=arch.spline(arch.PATH,.10); zz=gr(p[:,0],p[:,1]); dd=np.gradient(p,axis=0); th=np.arctan2(dd[:,1],dd[:,0])
    for q,z,a_ in zip(p,zz,th):
        for _ in range(2): o=R.choice([-1,1])*R.uniform(.62,1.15); s=R.uniform(.035,.10); x,y=q[0]-np.sin(a_)*o,q[1]+np.cos(a_)*o; rock(m,(x,y,g(x,y)+.02),(s*1.3,s,s*.6),np.array((.33,.32,.29)),0)
    # a cart of tools by the store, a round bench by the tower, chimney soot
    sx,sy=SITE['store']; sz=g(sx+3.6,sy-1.2); cbox(m,(sx+3.6,sy-1.2,sz+.42),(1.05,.62,.34),rot(.5),(.13,.20,.19),7,.05); lathe(m,(sx+4.25,sy-.85,sz+.16),[(0,-.05),(.2,-.05),(.2,.05),(0,.05)],DARK,0,12)
    for q in(-.6,-.15,.3): tube(m,[(sx-3.0+q*.5,sy-1.9,g(sx-3.,sy-1.9)),(sx-2.7+q*.5,sy-1.55,g(sx-3.,sy-1.9)+1.9)],.03,WOOD,7)
def build(gr):
    m=arch.build(gr); details(m,gr); return m
if __name__=='__main__':
    import time; t=time.time(); q=np.load('geo/island_raw.npz'); import paint
    v,f=q['v'],q['f']; f=f[v[f][:,:,2].max(1)>-1.3]; w,inv=np.unique(f,return_inverse=True); v=v[w]; f=inv.reshape(-1,3).astype(np.int32); col,g,n,gc=paint.paint(v,f,q['D'],q['P'],GX0,GY0,GH)
    c2,g2,gc2,gap=ground(v,f,col,g,n,gc); T=paint.turf(v,f,g2,n,gc2,count=430000); Fl=paint.flowers(v,f,g2,n,q['D'],GX0,GY0,GH); U=tussocks(v,f,g2,n,gc2); H=heather(v,f,g2,n)
    np.savez('geo/island2.npz',v=v,f=f,col=c2,g=g2,gap=gap,n=n.astype(np.float32),tv=T[0],tf=T[1],tc=T[2],fv=Fl[0],ff=Fl[1],fc=Fl[2],uv=U[0],uf=U[1],uc=U[2],hv=H[0],hf=H[1],hc=H[2],hk=H[3]); print(len(v),len(T[1]),len(U[1]),len(H[1]),round(time.time()-t,1))
