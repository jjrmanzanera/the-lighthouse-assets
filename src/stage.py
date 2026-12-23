# Render one state of the sea with every light in its own group
import sys,time,os,numpy as np
from scene import *
import water,arch
def build(state,lod=1.,rain=False,wakes=(),light=False):
    q=np.load('geo/island2.npz'); st=water.ST[state]; M=materials(st['wet'],rain,(.035,.05,.065,.075,.085,.09)[state]); M['ripple'].inputs['Distance'].default_value=.060*st['rip']; top,ro=water.runup(state,q['v'])
    P=lambda k:('POINT','FLOAT',k); C=lambda k:('POINT','FLOAT_COLOR',k)
    mesh('island',q['v'],q['f'],M['ground'],{'col':C(q['col']),'g':P(q['g']),'gap':P(q['gap']),'wetz':P(top),'runoff':P(ro)})
    mesh('turf',q['tv'],q['tf'],M['turf'],{'col':C(q['tc'])}); mesh('tussocks',q['uv'],q['uf'],M['turf'],{'col':C(q['uc'])}); mesh('flowers',q['fv'],q['ff'],M['flower'],{'col':C(q['fc'])}); mesh('heather',q['hv'],q['hf'],M['heather'],{'col':C(q['hc']),'kind':P(q['hk'])})
    w=water.make(state,lod=lod,wakes=wakes); sea=mesh('sea',w['v'],w['f'],M['sea'],{'col':C(w['c']),'foam':P(w['foam']),'gust':P(w['gust'])})
    sp=water.spray(state)
    if sp: mesh('spray',sp[0],sp[1],M['spray'],smooth=False)
    raw=np.load('geo/island_raw.npz'); hm=raw['hm']; hx,hy,hh=float(raw['hx0']),float(raw['hy0']),float(raw['hh'])
    import fl,extras; gr=lambda x,y:fl.samp(np.stack([np.atleast_1d(x),np.atleast_1d(y)],1),hm,hx,hy,hh); m=extras.build(gr); s=extras.stones(q['v'],q['f'],q['g'],gr); pv,pf=extras.puddles(gr); 
    if rain: mesh('puddles',pv,pf,M['puddle'],smooth=False)
    for m,nm in((m,'arch'),(s,'stones')): mesh(nm,np.concatenate(m.v),m.f,M['arch'] if nm=='arch' else [M['arch'][6]],{'col':('FACE','FLOAT_COLOR',np.concatenate(m.c)),'uvw':('POINT','FLOAT_VECTOR',np.c_[np.concatenate(m.uv),np.zeros(m.n)])},m.sm,m.m if nm=='arch' else None)
    return gr,M
def night_lights(gr):
    from terrain import SITE
    def pt(p,e,col,g,r=.25):
        l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('p',l); bpy.context.scene.collection.objects.link(o); o.location=p; o.lightgroup=g; return o
    x,y=SITE['tower']; z=float(gr(x,y)[0])+1.16*(-.6+.6+.6+19+1.3+1.2+1.1); pt((x,y,z),5200,(1,1,1),'lamp',.5)
    a=-.30; hx,hy=SITE['house']; hz=float(gr(hx,hy)[0]); c,s=np.cos(a),np.sin(a)
    for q in(-3.6,-1.75,1.75,3.6): pt((hx+c*q+s*3.35,hy+s*q-c*3.35,hz+1.6),75,(1,1,1),'win',.3)
    pt((hx-c*5.8,hy-s*5.8,hz+1.9),45,(1,1,1),'win',.3); a=.42;c,s=np.cos(a),np.sin(a); sx,sy=SITE['store']; sz=float(gr(sx,sy)[0]); pt((sx+c*1.55+s*2.5,sy+s*1.55-c*2.5,sz+1.3),40,(1,1,1),'win',.25)
    pt((20.15,-20.45,4.0),230,(1,1,1),'win',.15); return z
AOVS=['grass','flower','sea','foam','window','lamp','heath','shrub','spray','puddle','gap']
def border(x0,y0,x1,y1):
    r=bpy.context.scene.render; r.use_border=True; r.use_crop_to_border=False; r.border_min_x,r.border_max_x,r.border_min_y,r.border_max_y=x0,x1,1-y1,1-y0
BEAMS=[-52,-36,-20,-5,10,25,40,55]
def beams():
    # the light that the lens throws on sea and rock: a tall sheet of light, for eight directions
    from grade import LAMP
    for i,a in enumerate(BEAMS):
        for back in(0,1):
            for dip in range(-12,-64,-4):
                e=6e5*np.exp(-45/np.tan(np.radians(-dip))/85)/np.sin(np.radians(-dip))**2.4*.12
                l=bpy.data.lights.new('b','SPOT'); l.energy=e*(1 if not back else .62); l.spot_size=np.radians(15); l.spot_blend=1.; l.shadow_soft_size=.5; o=bpy.data.objects.new('b',l); bpy.context.scene.collection.objects.link(o); t=np.radians(a+180*back); d=np.radians(dip); v=np.array([np.cos(t)*np.cos(d),np.sin(t)*np.cos(d),np.sin(d)]); o.location=Vector(np.array(LAMP)+v*[1,1,0]/np.cos(d)*2.6); o.rotation_euler=Vector(v).to_track_quat('-Z','Y').to_euler(); o.lightgroup='b%d'%i
if __name__=='__main__':
    mode,st,w,spp,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]; lod=float(sys.argv[6]) if len(sys.argv)>6 else 1.; t=time.time(); reset(w,round(w*ASP),spp); gr,M=build(st,lod,mode=='wet')
    if mode=='beam': groups(['b%d'%i for i in range(8)],['sea','foam']); beams()
    else:
        S=['s4','moon','soft'] if mode=='wet' else list(AZ); groups(['sky']+S+['lamp','win'],AOVS); world(); night_lights(gr)
        for k in S: sun(k,*AZ[k],k)
        if mode=='wet': border(.10,.09,.90,.84)
    print('built',time.time()-t,flush=True); render(os.path.abspath(out)); print('done',time.time()-t,flush=True)
