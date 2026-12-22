# Render one state of the sea with every light in its own group
import sys,time,os,numpy as np
from scene import *
import water,arch
def build(state,lod=1.,turf=True):
    q=np.load('geo/island.npz'); M=materials(water.ST[state]['wet']); M['ripple'].inputs['Distance'].default_value=.055*water.ST[state]['rip']
    mesh('island',q['v'],q['f'],M['ground'],{'col':('POINT','FLOAT_COLOR',q['col']),'g':('POINT','FLOAT',q['g'])})
    if turf: mesh('turf',q['tv'],q['tf'],M['turf'],{'col':('POINT','FLOAT_COLOR',q['tc'])}); mesh('flowers',q['fv'],q['ff'],M['flower'],{'col':('POINT','FLOAT_COLOR',q['fc'])})
    w=water.make(state,lod=lod); mesh('sea',w['v'],w['f'],M['sea'],{'col':('POINT','FLOAT_COLOR',w['c']),'foam':('POINT','FLOAT',w['foam'])})
    sp=water.spray(state)
    if sp: mesh('spray',sp[0],sp[1],M['spray'],smooth=False)
    raw=np.load('geo/island_raw.npz'); hm=raw['hm']; hx,hy,hh=float(raw['hx0']),float(raw['hy0']),float(raw['hh'])
    import fl; gr=lambda x,y:fl.samp(np.stack([np.atleast_1d(x),np.atleast_1d(y)],1),hm,hx,hy,hh); m=arch.build(gr)
    mesh('arch',np.concatenate(m.v),m.f,M['arch'],{'col':('FACE','FLOAT_COLOR',np.concatenate(m.c)),'uvw':('POINT','FLOAT_VECTOR',np.c_[np.concatenate(m.uv),np.zeros(m.n)])},m.sm,m.m); return gr,M
def night_lights(gr):
    from terrain import SITE
    def pt(p,e,col,g,r=.25):
        l=bpy.data.lights.new('p','POINT'); l.energy=e; l.color=col; l.shadow_soft_size=r; o=bpy.data.objects.new('p',l); bpy.context.scene.collection.objects.link(o); o.location=p; o.lightgroup=g; return o
    x,y=SITE['tower']; z=float(gr(x,y)[0])+1.16*(-.6+.6+.6+19+1.3+1.2+1.1); pt((x,y,z),5200,(1,1,1),'lamp',.5)
    a=-.30; hx,hy=SITE['house']; hz=float(gr(hx,hy)[0]); c,s=np.cos(a),np.sin(a)
    for q in(-3.6,-1.75,1.75,3.6): pt((hx+c*q+s*3.35,hy+s*q-c*3.35,hz+1.6),75,(1,1,1),'win',.3)
    pt((hx-c*5.8,hy-s*5.8,hz+1.9),45,(1,1,1),'win',.3); a=.42;c,s=np.cos(a),np.sin(a); sx,sy=SITE['store']; sz=float(gr(sx,sy)[0]); pt((sx+c*1.55+s*2.5,sy+s*1.55-c*2.5,sz+1.3),40,(1,1,1),'win',.25)
    pt((20.15,-20.45,4.0),230,(1,1,1),'win',.15); return z
GROUPS=['sky']+list(AZ)+['lamp','win']; AOVS=['grass','flower','sea','foam','window','lampg']
if __name__=='__main__':
    st=int(sys.argv[1]); w=int(sys.argv[2]); spp=int(sys.argv[3]); out=sys.argv[4]; t=time.time(); reset(w,round(w*ASP),spp); gr,M=build(st,lod=float(sys.argv[5]) if len(sys.argv)>5 else 1.); groups(GROUPS,['grass','flower','sea','foam','window','lamp']); world()
    for k,(az,el,sz) in AZ.items(): sun(k,az,el,sz,k)
    print('lamp z',night_lights(gr),'built',time.time()-t); render(os.path.abspath(out)); print('done',time.time()-t)
