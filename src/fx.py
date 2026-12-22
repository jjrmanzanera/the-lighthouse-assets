# Layers of light and weather with a clear ground: beam, rain, snow, rainbow, aurora, glow in the surf, meteor, fish
import sys,os,numpy as np,cv2
from fl import *
from scene import project,cam_basis
from grade import Sea,LAMP,save,fld
W,H=546,572
def grid(w=W,h=H): return np.meshgrid((np.arange(w)+.5)/w,(np.arange(h)+.5)/h)
def out(name,rgb_,a,dither=True):
    r=np.random.default_rng(3); a=np.clip(a,0,1)*255; a=a+(r.random(a.shape)-.5)*(a>1.2) if dither else a; a=np.clip(np.round(a),0,255); c=np.broadcast_to(np.asarray(rgb_,np.float32),(*a.shape,3)); im=np.dstack([np.clip(c[...,::-1],0,1)*255,a]).round().astype(np.uint8); im[a<1]=0; p='assets/fx/%s.png'%name; cv2.imwrite(p,im,[cv2.IMWRITE_PNG_COMPRESSION,9]); print(name,im.shape,os.path.getsize(p)//1024,'KB')
def masks(npz):
    S=Sea(npz); m=lambda x:cv2.resize(x,(W,H),interpolation=cv2.INTER_AREA); return S,m(S.sea),m(S.foam)
def beam(i,ang,sea):
    X,Y=grid(); A=0; L0=project(np.array([LAMP]))[0]; asp=H/W; n=fld(X*100,Y*105,.05,4,800+i); G=0
    for d,st in((ang,1.),(ang+180,.62)):
        t=np.radians(d); v=np.array([np.cos(t),np.sin(t),0.]); q=project(np.array(LAMP)+v*40)[0]-L0; q=np.array([q[0],q[1]*asp]); l=np.hypot(*q); u=q/l; px=(X-L0[0]); py=(Y-L0[1])*asp; al=(px*u[0]+py*u[1])/l*40; pe=(-px*u[1]+py*u[0])*101; wd=.75+.062*np.maximum(al,0)
        core=np.exp(-(pe/wd)**2)*.70+np.exp(-(pe/(wd*.45))**2)*.55; I=core*np.exp(-al/62.)*np.minimum(1,2.1/np.sqrt(wd))*smooth(.6,3.,al); A=A+st*I*(1+.35*n)
        g=project(np.array([[LAMP[0],LAMP[1],0]])+v*30)[0]; b0=project(np.array([[LAMP[0],LAMP[1],0]]))[0]; gx,gy=X-b0[0],(Y-b0[1])*asp; ga=(gx*u[0]+gy*u[1])/l*40; gp=(-gx*u[1]+gy*u[0])*101; G=G+st*np.exp(-(gp/(3.+.12*np.maximum(ga,0)))**2)*smooth(6,30,ga)*np.exp(-ga/70)*sea*(.08+.42*np.clip(fld(X*160,Y*330,.35,3,31)*2.2,0,1))
    a=np.clip(.62*A,0,.72)*1.; a=1-(1-a)*(1-.30*np.clip(G,0,1)); warm=np.clip(A,0,1)[...,None]; out('beam%d'%i,np.array([1.,.86,.60])*(1-warm)+np.array([1.,.965,.84])*warm,a*.86)
BEAMS=[-52,-36,-20,-5,10,25,40,55]
def rain(name,n,ln,al,ang=.24,w=728,snow=False):
    import cairocffi as ca; h=round(w*H/W); s=ca.ImageSurface(ca.FORMAT_A8,w,h); c=ca.Context(s); r=np.random.default_rng(12 if not snow else 13); c.set_line_cap(1)
    for i in range(n):
        x,y=r.random()*w*1.3-.15*w,r.random()*h*1.1-.05*h; z=r.random()**2.2; a=al*(.25+.75*z); c.set_source_rgba(0,0,0,a)
        if snow: c.arc(x,y,.7+2.3*z,0,6.3); c.fill()
        else: L=ln*(.45+.9*z); g=ang+r.normal(0,.02); q=ca.LinearGradient(x,y,x+L*np.sin(g),y+L*np.cos(g)); q.add_color_stop_rgba(0,0,0,0,0); q.add_color_stop_rgba(.8,0,0,0,a); q.add_color_stop_rgba(1,0,0,0,a*.4); c.set_source(q); c.set_line_width(.55+.65*z); c.move_to(x,y); c.line_to(x+L*np.sin(g),y+L*np.cos(g)); c.stroke()
    A=np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride())[:,:w].astype(np.float32)/255
    if snow: A=cv2.GaussianBlur(A,(0,0),.7)
    out(name,(.90,.94,.97),A,False)
def rainbow(name,double,land):
    X,Y=grid(); r=np.hypot((X-.64),(Y-.86)*H/W); hsv=np.zeros((H,W,3),np.float32)
    def band(r0,w,flip): t=np.clip((r-r0)/w,0,1); t=t if not flip else 1-t; hsv[...,0]=275*(1-t**.62); hsv[...,1]=.62; hsv[...,2]=1.; c=cv2.cvtColor(hsv,cv2.COLOR_HSV2RGB); return c,np.sin(np.pi*np.clip((r-r0)/w,0,1))**1.2
    c,a=band(.615,.060,False); fade=smooth(.94,.55,Y)*(1-.45*smooth(.55,.0,X)); a=a*.38*fade; inner=.055*smooth(.62,.50,r)*0+.07*np.exp(-((r-.57)/.06)**2)*(r<.62)*fade
    if double: c2,a2=band(.745,.075,True); a2=a2*.20*fade; k=(a2>a)[...,None]; c=np.where(k,c2,c); a=np.maximum(a,a2)
    c=np.where((inner>a)[...,None],1.,c); a=np.maximum(a,inner); a*=1-land*.97; a=cv2.GaussianBlur(a.astype(np.float32),(0,0),.8); out(name,c,a)
def aurora(sea):
    X,Y=grid(); q=fld(X*100,Y*6,.045,4,51); r=fld(X*100+40,Y*14,.16,3,52); c=np.exp(-((Y-.13-.30*q)/.16)**2)*(.55+1.5*np.clip(r+.15,0,1)); c2=np.exp(-((Y-.02-.25*q)/.10)**2)*(.4+1.4*np.clip(fld(X*100+9,Y*10,.12,3,53)+.1,0,1)); rip=.72+.75*np.clip(fld(X*110,Y*260,.40,3,54)+.15,0,1); a=cv2.GaussianBlur((np.clip(.34*c+.22*c2,0,.52)*rip).astype(np.float32),(0,0),1.3)*sea; t=(c2/(c+c2+1e-4))[...,None]; out('aurora',np.array([.33,.95,.62])*(1-t)+np.array([.58,.42,.92])*t,a)
def glow(i,foam,sea):
    X,Y=grid(); f=cv2.GaussianBlur(foam,(0,0),1.); b=cv2.GaussianBlur(foam,(0,0),9.); n=np.clip(.55+1.7*fld(X*100,Y*105,.09,3,61),0,1.2); sp=(np.random.default_rng(5).random((H,W))>.9975).astype(np.float32); sp=cv2.GaussianBlur(sp,(0,0),.7)*3.*np.clip(b*5,0,1); a=np.clip(.95*f*n+.75*b*n+sp*sea,0,.85); out('biolum%d'%i,np.array([.28,.86,1.])*np.ones((H,W,1))+np.clip(f,0,1)[...,None]*np.array([.35,.1,0]),a)
def meteor():
    X,Y=grid(); p0=np.array([.80,.045]);p1=np.array([.60,.155]); d=p1-p0;l=np.hypot(*d);u=d/l; t=((X-p0[0])*u[0]+(Y-p0[1])*u[1])/l; e=(-(X-p0[0])*u[1]+(Y-p0[1])*u[0]); e=e+.0003*np.sin(t*40); w=.0011+.0010*np.clip(t,0,1); a=np.exp(-(e/w)**2)*np.clip(t,0,1)**1.6*(t<1)*.95+np.exp(-(e/(w*4))**2)*np.clip(t,0,1)**2*(t<1)*.25; h=np.exp(-(((X-p1[0])**2+((Y-p1[1]))**2)/.0035**2)); out('meteor',(.90,.96,1.),np.maximum(a,h))
def fish():
    import cairocffi as ca; w=W*2;h=H*2; s=ca.ImageSurface(ca.FORMAT_A8,w,h); c=ca.Context(s); b=ca.ImageSurface(ca.FORMAT_A8,w,h); cb=ca.Context(b); r=np.random.default_rng(21)
    for k in range(64):
        x=.79+.050*r.normal();y=.795+.022*r.normal(); a=.45+r.normal(0,.22); L=w*.0085*r.uniform(.7,1.2)
        for q,al in((c,.62),(cb,.8*(r.random()<.2))): q.save(); q.translate(x*w,y*h); q.scale(1,.72); q.rotate(a); q.set_source_rgba(0,0,0,al); q.move_to(L,0); q.curve_to(L*.4,-L*.34,-L*.4,-L*.22,-L*.8,0); q.line_to(-L*1.25,-L*.26); q.line_to(-L*1.12,0); q.line_to(-L*1.25,L*.26); q.line_to(-L*.8,0); q.curve_to(-L*.4,L*.22,L*.4,L*.34,L,0); q.fill(); q.restore()
    g=lambda s:np.frombuffer(s.get_data(),np.uint8).reshape(h,s.get_stride())[:,:w].astype(np.float32)/255
    A=cv2.GaussianBlur(g(s),(0,0),1.6); B=cv2.GaussianBlur(g(b),(0,0),1.0)*.5; A,B=[cv2.resize(q,(W,H),interpolation=cv2.INTER_AREA) for q in(A,B)]; k=(B/(A+B+1e-4))[...,None]; out('fish',np.array([.015,.09,.10])*(1-k)+np.array([.65,.80,.78])*k,np.maximum(A*.80,B))
if __name__=='__main__':
    npz=sys.argv[1]; S,sea,foam=masks(npz); land=1-sea
    for i,a in enumerate(BEAMS): beam(i,a,sea)
    rain('rain',1300,30,.34); rain('rainheavy',2600,44,.40,.40); rain('snow',900,0,.85,snow=True); rainbow('rainbow',False,land); rainbow('rainbow2',True,land); aurora(sea); meteor(); fish()
    for i in range(3):
        q='final/sea%d.npz'%i
        if os.path.exists(q): _,s_,f_=masks(q); glow(i,f_,s_)
