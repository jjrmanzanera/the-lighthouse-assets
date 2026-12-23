# 2.0. Clear layers: the beam in the air and on the sea, smoke, rain, snow, rainbow, aurora, glow in the surf, meteor, fish
import sys,os,numpy as np,cv2
from fl import *
from fl import L as CL
from scene import project
from grade import Sea,LAMP,save,fld,blur,W3
W,H=1092,1144; O='assets2/fx/'
def grid(w=W,h=H): return np.meshgrid((np.arange(w,dtype=np.float32)+.5)/w,(np.arange(h,dtype=np.float32)+.5)/h)
def out(name,c,a,size=1.,cut=.004):
    r=np.random.default_rng(3); c=np.broadcast_to(np.asarray(c,np.float32),(*a.shape,3)); a=np.ascontiguousarray(a,np.float32)
    if size!=1: A=cv2.resize(a,None,fx=size,fy=size,interpolation=cv2.INTER_AREA); c=cv2.resize(c*a[...,None],None,fx=size,fy=size,interpolation=cv2.INTER_AREA)/np.maximum(A,1e-4)[...,None]; a=A
    a=np.clip(a,0,1)*255; a=a+(r.random(a.shape)-.5)*(a>1.2); a=np.clip(np.round(a),0,255); im=np.dstack([np.round(np.clip(c[...,::-1],0,1)*63)/63*255,a]).round().astype(np.uint8); im[a<1]=0; p=O+name+'.png'; cv2.imwrite(p,im,[cv2.IMWRITE_PNG_COMPRESSION,9]); print(name,im.shape[:2],os.path.getsize(p)//1024,'KB',flush=True)
BEAMS=[-52,-36,-20,-5,10,25,40,55]
# haze, patchiness, reach, width at the lens, spread; strength in the air, on the sea
AIR={'clear':(1.,.18,95.,.55,.050,.46,1.0),'mist':(1.,.60,42.,.95,.105,1.30,.22),'rain':(1.,.42,66.,.70,.070,.92,.62)}
def beams(S,B,rough,names):
    d={k:np.nan_to_num(B[k].astype(np.float32),posinf=20) for k in B.files if k[0]=='b'}; P=S.pos; dith=np.random.default_rng(8).random((H,W))
    for i,a in enumerate(BEAMS):
        g=np.minimum(d['b%d'%i],3.)@W3; g=cv2.GaussianBlur(g,(0,0),.7)
        for nm in names:
            hz,pt,rc,w0,sp,ka,ks=AIR[nm]; q=np.empty((H,W),np.float32); CL.beammarch(W,H,P,S.cam,np.array(LAMP,np.float32),np.array([np.radians(a),.55],np.float32),np.array([hz,pt,rc,820+i,w0,sp,0],np.float32),q); q=cv2.GaussianBlur(q,(0,0),1.3)
            v=1-np.exp(-q*ka); s=.62*(1-np.exp(-(g/.06)*ks*.62)); r2=(((np.arange(W)[None]-S.lx)**2+(np.arange(H)[:,None]-S.ly)**2)).astype(np.float32); src=.55*np.exp(-r2/(2*7.**2))+.20*np.exp(-r2/(2*(26 if nm!='mist' else 46)**2))
            t=1-(1-v)*(1-.80*s)*(1-src); t=np.clip(t,0,.93); hot=np.clip(v*.9+src*1.2,0,1)[...,None]; col=np.array([1.,.86,.60])*(1-hot)+np.array([1.,.965,.86])*hot; out('beam%d-%s'%(i,nm+('' if nm=='mist' else '-'+rough)),col.astype(np.float32),t.astype(np.float32),.72)
def smoke():
    X,Y=grid(); c0=np.array([.4748,.4145]); asp=H/W; r=np.random.default_rng(4)
    for nm,(dx,dy,ln,bend,w1) in {'calm':(.10,-1.,.20,.5,.017),'near-r':(1.,-.10,.24,.8,.020),'near-l':(-1.,-.10,.24,.8,.020),'far-r':(.80,-.62,.24,.8,.020),'far-l':(-.80,-.62,.24,.8,.020)}.items():
        A=np.zeros((H,W),np.float32); n=1500; t=np.sort(r.random(n))**.85; d=np.array([dx,dy])/np.hypot(dx,dy); up=np.array([0,-1.]); path=np.cumsum((up[None]*np.exp(-t*7)[:,None]*1.2+d[None]*(1-np.exp(-t*5))[:,None])*np.diff(t,prepend=0)[:,None],0)*ln*1.25; side=np.array([-d[1],d[0]]); wob=(np.sin(t*15+1)*.006+np.sin(t*37)*.003)*t**.7*1.6; wd=.0016+w1*t**.9; e=r.normal(0,1,n); j=r.normal(0,1,n)
        for k in range(n):
            c=c0+path[k]*[1,1/asp]+(side*(wob[k]+e[k]*wd[k]*.55))*[1,1/asp]+d*j[k]*wd[k]*.3*[1,1/asp]; rr=(wd[k]*.42+.0011)*(1+.5*r.random()); x0,x1,y0,y1=int((c[0]-3*rr)*W),int((c[0]+3*rr)*W)+2,int((c[1]-3*rr/asp)*H),int((c[1]+3*rr/asp)*H)+2
            if x0<0 or y0<0 or x1>W or y1>H: continue
            A[y0:y1,x0:x1]+=np.exp(-(((X[y0:y1,x0:x1]-c[0])**2+((Y[y0:y1,x0:x1]-c[1])*asp)**2)/rr**2))*.000028/(rr**1.55+.00001)*(1-t[k])**1.1*(.4+1.2*r.random())
        A=A*(.72+1.1*np.clip(fld(X*100,Y*105,.55,4,91)+.25,0,1)); A=1-np.exp(-A*1.0)
        for tm,col,al in(('day',(.93,.94,.95),.58),('dusk',(.60,.60,.64),.55),('night',(.24,.27,.34),.50)): out('smoke-%s-%s'%(nm,tm),col,A*al)
def rain(name,n,ln,al,ang=.24,w=900,snow=False):
    import cairocffi as ca; h=round(w*H/W); s=ca.ImageSurface(ca.FORMAT_A8,w,h); c=ca.Context(s); r=np.random.default_rng(12 if not snow else 13); c.set_line_cap(1)
    for i in range(n):
        x,y=r.random()*w*1.3-.15*w,r.random()*h*1.1-.05*h; z=r.random()**3.; a=al*(.22+.78*z)*(.6+.4*np.sin(x*.011+y*.006)**2)
        if snow: c.set_source_rgba(0,0,0,a); c.arc(x,y,.6+3.0*z,0,6.3); c.fill()
        else: L=ln*(.35+1.2*z); g=ang+r.normal(0,.016); q=ca.LinearGradient(x,y,x+L*np.sin(g),y+L*np.cos(g)); q.add_color_stop_rgba(0,0,0,0,0); q.add_color_stop_rgba(.8,0,0,0,a); q.add_color_stop_rgba(1,0,0,0,a*.4); c.set_source(q); c.set_line_width(.45+1.0*z); c.move_to(x,y); c.line_to(x+L*np.sin(g),y+L*np.cos(g)); c.stroke()
    A=np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride())[:,:w].astype(np.float32)/255
    if snow: A=cv2.GaussianBlur(A,(0,0),.7)
    out(name,(.90,.94,.97),A)
def rainbow(name,double,land):
    X,Y=grid(); r=np.hypot((X-.64),(Y-.86)*H/W); hsv=np.zeros((H,W,3),np.float32)
    def band(r0,w,flip): t=np.clip((r-r0)/w,0,1); t=t if not flip else 1-t; hsv[...,0]=275*(1-t**.62); hsv[...,1]=.62; hsv[...,2]=1.; c=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB); return c,np.sin(np.pi*np.clip((r-r0)/w,0,1))**1.2
    c,a=band(.615,.060,False); fade=smooth(.94,.55,Y)*(1-.45*smooth(.55,.0,X)); a=a*.36*fade; inner=.07*np.exp(-((r-.57)/.06)**2)*(r<.62)*fade
    if double: c2,a2=band(.745,.075,True); a2=a2*.20*fade; k=(a2>a)[...,None]; c=np.where(k,c2,c); a=np.maximum(a,a2)
    c=np.where((inner>a)[...,None],1.,c); a=np.maximum(a,inner); a*=1-land*.97; a=cv2.GaussianBlur(a.astype(np.float32),(0,0),1.2); out(name,c,a,.6)
def aurora(sea):
    X,Y=grid(); q=fld(X*100,Y*6,.045,4,51); r=fld(X*100+40,Y*14,.16,3,52); c=np.exp(-((Y-.13-.30*q)/.16)**2)*(.55+1.5*np.clip(r+.15,0,1)); c2=np.exp(-((Y-.02-.25*q)/.10)**2)*(.4+1.4*np.clip(fld(X*100+9,Y*10,.12,3,53)+.1,0,1)); rip=.72+.75*np.clip(fld(X*110,Y*260,.40,3,54)+.15,0,1); a=cv2.GaussianBlur((np.clip(.34*c+.22*c2,0,.52)*rip).astype(np.float32),(0,0),2.)*sea; t=(c2/(c+c2+1e-4))[...,None]; out('aurora',(np.array([.22,.95,.62])*(1-t)+np.array([.62,.36,.95])*t).astype(np.float32),a,.6)
def glow(i,S):
    X,Y=grid(); f=cv2.GaussianBlur(S.foam*S.sea,(0,0),1.4); b=blur(S.foam*S.sea,18); n=np.clip(.55+1.7*fld(X*100,Y*105,.09,3,61),0,1.2); sp=(np.random.default_rng(5).random((H,W))>.9985).astype(np.float32); sp=cv2.GaussianBlur(sp,(0,0),.9)*5.*np.clip(b*5,0,1); a=np.clip(.80*f*n+.62*b*n+sp*S.sea,0,.85); out('biolum%d'%i,(np.array([.20,.80,1.])*np.ones((H,W,1))+np.clip(f,0,1)[...,None]*np.array([.30,.12,0])).astype(np.float32),a,.8)
def meteor():
    X,Y=grid(); p0=np.array([.80,.045]);p1=np.array([.60,.155]); d=p1-p0;l=np.hypot(*d);u=d/l; t=((X-p0[0])*u[0]+(Y-p0[1])*u[1])/l; e=(-(X-p0[0])*u[1]+(Y-p0[1])*u[0]); e=e+.0003*np.sin(t*40); w=.0011+.0010*np.clip(t,0,1); a=np.exp(-(e/w)**2)*np.clip(t,0,1)**1.6*(t<1)*.95+np.exp(-(e/(w*4))**2)*np.clip(t,0,1)**2*(t<1)*.25; h=np.exp(-(((X-p1[0])**2+((Y-p1[1]))**2)/.0035**2)); out('meteor',(.90,.96,1.),np.maximum(a,h))
def fish():
    import cairocffi as ca; w=W;h=H; s=ca.ImageSurface(ca.FORMAT_A8,w,h); c=ca.Context(s); b=ca.ImageSurface(ca.FORMAT_A8,w,h); cb=ca.Context(b); r=np.random.default_rng(21)
    for k in range(64):
        x=.79+.050*r.normal();y=.795+.022*r.normal(); a=.45+r.normal(0,.22); L=w*.0085*r.uniform(.7,1.2)
        for q,al in((c,.62),(cb,.8*(r.random()<.2))): q.save(); q.translate(x*w,y*h); q.scale(1,.72); q.rotate(a); q.set_source_rgba(0,0,0,al); q.move_to(L,0); q.curve_to(L*.4,-L*.34,-L*.4,-L*.22,-L*.8,0); q.line_to(-L*1.25,-L*.26); q.line_to(-L*1.12,0); q.line_to(-L*1.25,L*.26); q.line_to(-L*.8,0); q.curve_to(-L*.4,L*.22,L*.4,L*.34,L,0); q.fill(); q.restore()
    g=lambda s:np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride())[:,:w].astype(np.float32)/255
    A=cv2.GaussianBlur(g(s),(0,0),.9); B=cv2.GaussianBlur(g(b),(0,0),.6)*.5; k=(B/(A+B+1e-4))[...,None]; out('fish',np.array([.015,.09,.10])*(1-k)+np.array([.65,.80,.78])*k,np.maximum(A*.70,B))
if __name__=='__main__':
    todo=sys.argv[1].split(',')
    if 'smoke' in todo: smoke()
    if 'rain' in todo: rain('rain',1500,30,.30); rain('rainheavy',3000,46,.36,.40); rain('snow',1100,0,.85,snow=True); meteor(); fish()
    if 'sky' in todo: S=Sea('final2/dry1.npz'); rainbow('rainbow',False,1-S.sea); rainbow('rainbow2',True,1-S.sea); aurora(S.sea)
    if 'glow' in todo: [glow(i,Sea('final2/dry%d.npz'%i)) for i in range(3)]
    if 'beamc' in todo: beams(Sea('final2/dry1.npz'),np.load('final2/beam1.npz'),'c',('clear','mist','rain'))
    if 'beamr' in todo: beams(Sea('final2/dry4.npz'),np.load('final2/beam4.npz'),'r',('clear','rain'))
