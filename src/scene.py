# The stage in Blender (as a Python module): camera, materials, lights in separate groups
import bpy, numpy as np, sys, os, time
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from mathutils import Vector
ELEV=38.; DIST=430.; AIM=np.array([1.5,0.,10.5]); WIDE=101.; ASP=1144/1092
def cam_basis():
    e=np.radians(ELEV); fw=np.array([0,np.cos(e),-np.sin(e)]); return np.array([1.,0,0]),np.array([0,np.sin(e),np.cos(e)]),fw
def project(p):   # to 0..1 of the picture, y down
    r,u,f=cam_basis(); q=np.atleast_2d(p)-(AIM-f*DIST); z=q@f; s=DIST/z/WIDE; return np.c_[.5+(q@r)*s,.5-(q@u)*s/ASP]
def reset(w=546,h=572,spp=32,transparent=False):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=False; c.use_denoising=False
    c.max_bounces=5;c.diffuse_bounces=2;c.glossy_bounces=3;c.transmission_bounces=4;c.transparent_max_bounces=6;c.caustics_reflective=False;c.caustics_refractive=False;c.sample_clamp_indirect=4.;c.sample_clamp_direct=30.;c.use_light_tree=True
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.film_transparent=transparent;s.view_settings.view_transform='Raw';c.pixel_filter_type='BLACKMAN_HARRIS';c.filter_width=1.4;s.render.threads_mode='AUTO';s.render.use_persistent_data=False
    cam=bpy.data.cameras.new('c'); cam.sensor_fit='HORIZONTAL'; cam.sensor_width=36; cam.lens=36*DIST/WIDE; cam.clip_end=2000; o=bpy.data.objects.new('c',cam); s.collection.objects.link(o); r,u,f=cam_basis(); o.location=Vector(AIM-f*DIST); o.rotation_euler=(np.radians(90-ELEV),0,0); s.camera=o; return s
def mesh(name,v,f,mat,attrs={},smooth=True,mats=None):
    m=bpy.data.meshes.new(name); v=np.asarray(v,np.float32)
    if isinstance(f,np.ndarray): k=f.shape[1]; lt=np.full(len(f),k,np.int32); li=f.ravel().astype(np.int32)
    else: lt=np.array([len(q) for q in f],np.int32); li=np.fromiter((i for q in f for i in q),np.int32)
    m.vertices.add(len(v)); m.vertices.foreach_set('co',v.ravel()); m.loops.add(len(li)); m.loops.foreach_set('vertex_index',li); m.polygons.add(len(lt)); m.polygons.foreach_set('loop_start',np.r_[0,np.cumsum(lt)[:-1]].astype(np.int32)); 
    try: m.polygons.foreach_set('loop_total',lt)
    except Exception: pass
    m.polygons.foreach_set('use_smooth',np.broadcast_to(np.asarray(smooth,bool),len(lt)).copy())
    for q in (mat if isinstance(mat,list) else [mat]): m.materials.append(q)
    if mats is not None: m.polygons.foreach_set('material_index',np.asarray(mats,np.int32))
    m.update(calc_edges=True)
    for k,(dom,typ,val) in attrs.items():
        a=m.attributes.new(k,typ,dom); val=np.asarray(val,np.float32)
        if typ=='FLOAT_COLOR': a.data.foreach_set('color',np.c_[val,np.ones(len(val),np.float32)].ravel())
        elif typ=='FLOAT_VECTOR': a.data.foreach_set('vector',val.ravel())
        else: a.data.foreach_set('value',val.ravel())
    o=bpy.data.objects.new(name,m); bpy.context.scene.collection.objects.link(o); return o
class N:
    def __init__(s,name): s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree; s.t.nodes.clear(); s.o=s.new('ShaderNodeOutputMaterial')
    def new(s,t,**k):
        n=s.t.nodes.new(t)
        for a,b in k.items():
            if a.startswith('i_'): n.inputs[int(a[2:]) if a[2:].isdigit() else a[2:].replace('_',' ')].default_value=b
            else: setattr(n,a,b)
        return n
    def l(s,a,b): s.t.links.new(a,b)
    def attr(s,n): return s.new('ShaderNodeAttribute',attribute_name=n)
    def math(s,op,a,b=None,c=None,clamp=False):
        n=s.new('ShaderNodeMath',operation=op,use_clamp=clamp)
        for i,x in enumerate((a,b,c)):
            if x is None: continue
            if hasattr(x,'links'): s.l(x,n.inputs[i])
            else: n.inputs[i].default_value=x
        return n.outputs[0]
    def mix(s,f,a,b):
        n=s.new('ShaderNodeMix',data_type='RGBA')
        for i,x in((0,f),(6,a),(7,b)):
            if hasattr(x,'links'): s.l(x,n.inputs[i])
            else: n.inputs[i].default_value=(*x,1) if isinstance(x,tuple) else x
        return n.outputs[2]
    def aov(s,name,val):
        n=s.new('ShaderNodeOutputAOV'); n.aov_name=name
        if hasattr(val,'links'): s.l(val,n.inputs['Value'])
        else: n.inputs['Value'].default_value=val
    def bsdf(s,col,rough=.8,bump=None,strength=.3,dist=.05,**k):
        b=s.new('ShaderNodeBsdfPrincipled')
        for x,i in((col,'Base Color'),(rough,'Roughness')):
            if hasattr(x,'links'): s.l(x,b.inputs[i])
            else: b.inputs[i].default_value=(*x,1) if isinstance(x,tuple) else x
        for a,v in k.items(): b.inputs[a.replace('_',' ')].default_value=v
        if bump is not None: u=s.new('ShaderNodeBump'); u.inputs['Strength'].default_value=strength; u.inputs['Distance'].default_value=dist; s.l(bump,u.inputs['Height']); s.l(u.outputs[0],b.inputs['Normal'])
        s.l(b.outputs[0],s.o.inputs[0]); return b
def noise(n,scale,detail=4,vec=None,rough=.55): t=n.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=scale; t.inputs['Detail'].default_value=detail; t.inputs['Roughness'].default_value=rough; vec=vec or n.new('ShaderNodeNewGeometry').outputs['Position']; n.l(vec,t.inputs['Vector']); return t.outputs[0]
def materials(wet,rain=False,rough=.075):
    # rain: every surface soaked, darker and shining, with standing water
    out={}
    n=N('ground'); a=n.attr('col'); g=n.attr('g'); wz=n.attr('wetz'); ro=n.attr('runoff'); gp=n.attr('gap'); z=n.new('ShaderNodeSeparateXYZ'); geo=n.new('ShaderNodeNewGeometry'); n.l(geo.outputs['Position'],z.inputs[0]); nz=noise(n,.9,5)
    w=n.math('MULTIPLY',n.math('SUBTRACT',n.math('ADD',wz.outputs[2],n.math('MULTIPLY',nz,.7)),z.outputs[2]),1.25,clamp=True)
    if rain: w=n.math('MAXIMUM',w,n.math('ADD',.52,n.math('MULTIPLY',noise(n,.45,4),.62),clamp=True))
    dk=n.new('ShaderNodeVectorMath',operation='MULTIPLY'); n.l(a.outputs[0],dk.inputs[0]); dk.inputs[1].default_value=(.29,.32,.33); c=n.mix(w,a.outputs[0],dk.outputs[0]); c=n.mix(ro.outputs[2],c,(.78,.82,.82)); r=n.math('ADD',.86,n.math('MULTIPLY',w,-.66)); r=n.math('ADD',r,n.math('MULTIPLY',ro.outputs[2],.45),clamp=True)
    h=n.math('ADD',noise(n,2.6,8,rough=.68),n.math('MULTIPLY',noise(n,11.,4),.22)); n.bsdf(c,r,h,.85,.17); n.aov('grass',g.outputs[2]); n.aov('gap',gp.outputs[2]); out['ground']=n.m
    n=N('heather'); a=n.attr('col'); k=n.attr('kind'); b=n.bsdf(a.outputs[0],.7); b.inputs['Specular IOR Level'].default_value=.2; n.aov('heath',k.outputs[2]); n.aov('shrub',1.); out['heather']=n.m
    n=N('puddle'); b=n.bsdf((.030,.034,.030),.03,noise(n,3.,2),.25,.006); b.inputs['IOR'].default_value=1.333; n.aov('puddle',1.); out['puddle']=n.m
    n=N('turf'); a=n.attr('col'); dkk=n.new('ShaderNodeVectorMath',operation='SCALE'); n.l(a.outputs[0],dkk.inputs[0]); dkk.inputs['Scale'].default_value=.74 if rain else 1.; b=n.bsdf(dkk.outputs[0],.42 if rain else .72); b.inputs['Specular IOR Level'].default_value=.55 if rain else .28; n.aov('grass',1.); out['turf']=n.m
    n=N('flower'); a=n.attr('col'); n.bsdf(a.outputs[0],.8); n.aov('flower',1.); out['flower']=n.m
    n=N('sea'); a=n.attr('col'); f=n.attr('foam'); mp=n.new('ShaderNodeMapping'); geo=n.new('ShaderNodeNewGeometry'); n.l(geo.outputs['Position'],mp.inputs[0]); mp.inputs['Rotation'].default_value=(0,0,.93); mp.inputs['Scale'].default_value=(1.7,.75,1)
    gu=n.attr('gust'); rp=n.math('MULTIPLY',gu.outputs[2],n.math('ADD',noise(n,1.5,4,mp.outputs[0]),n.math('MULTIPLY',noise(n,4.2,3,mp.outputs[0]),.50))); c=n.mix(f.outputs[2],a.outputs[0],(.80,.83,.83)); b=n.bsdf(c,n.math('ADD',rough,n.math('MULTIPLY',f.outputs[2],.65)),rp,1.,.05); b.inputs['IOR'].default_value=1.333; n.aov('sea',1.); n.aov('foam',f.outputs[2]); out['sea']=n.m; out['ripple']=[q for q in n.t.nodes if q.type=='BUMP'][0]
    n=N('spray'); b=n.bsdf((.88,.90,.90),.9); b.inputs['Specular IOR Level'].default_value=0.; n.aov('spray',1.); out['spray']=n.m
    # buildings
    def B(name,rough,bs,st,ds,**k): n=N(name); a=n.attr('col'); v=noise(n,bs*.35,5); mpp=n.new('ShaderNodeMapping'); n.l(n.new('ShaderNodeNewGeometry').outputs['Position'],mpp.inputs[0]); mpp.inputs['Scale'].default_value=(2.6,2.6,.24); sk=noise(n,1.,6,mpp.outputs[0],.62); amt=.62 if name=='plaster' else .38; tone=n.math('ADD',1.-amt*.62,n.math('ADD',n.math('MULTIPLY',v,.36),n.math('MULTIPLY',sk,amt*.62))); cc=n.new('ShaderNodeVectorMath',operation='SCALE'); n.l(a.outputs[0],cc.inputs[0]); n.l(n.math('MULTIPLY',tone,(.60 if name!='plaster' else .78) if rain else 1.06),cc.inputs['Scale']); hh=n.math('ADD',noise(n,bs,6,rough=.62),n.math('MULTIPLY',noise(n,bs*4.5,3),.30)); n.bsdf(cc.outputs[0],rough*(.34 if name!='plaster' else .55) if rain else rough,hh,min(1,st*1.25),ds,**k); return n.m
    pl=B('plaster',.75,3.2,.35,.05); me=B('metal',.42,6,.15,.02); sl=B('slate',.48,5,.4,.03); st=B('stone',.85,3.4,.8,.09); wo=B('wood',.6,6,.4,.03)
    n=N('glass'); m=n.new('ShaderNodeMixShader'); m.inputs[0].default_value=.22; tr=n.new('ShaderNodeBsdfTransparent'); gl=n.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.05; n.l(tr.outputs[0],m.inputs[1]); n.l(gl.outputs[0],m.inputs[2]); n.l(m.outputs[0],n.o.inputs[0]); gla=n.m
    n=N('window'); n.bsdf((.035,.045,.055),.06); n.aov('window',1.); win=n.m
    n=N('lamp'); b=n.bsdf((.72,.70,.62),.12); mx=n.new('ShaderNodeMixShader'); lp=n.new('ShaderNodeLightPath'); tr=n.new('ShaderNodeBsdfTransparent'); n.l(lp.outputs['Is Shadow Ray'],mx.inputs[0]); n.l(b.outputs[0],mx.inputs[1]); n.l(tr.outputs[0],mx.inputs[2]); n.l(mx.outputs[0],n.o.inputs[0]); n.aov('lamp',1.); lam=n.m; n=N('harbour'); n.bsdf((.7,.6,.45),.2); n.aov('window',1.); har=n.m
    n=N('tower'); a=n.attr('col'); uv=n.attr('uvw'); br=n.new('ShaderNodeTexBrick'); n.l(uv.outputs[1],br.inputs['Vector']); br.inputs['Scale'].default_value=1.; br.inputs['Mortar Size'].default_value=.022; br.inputs['Mortar Smooth'].default_value=.6; br.inputs['Brick Width'].default_value=1.02; br.inputs['Row Height'].default_value=.62; br.inputs['Color1'].default_value=(1,1,1,1);br.inputs['Color2'].default_value=(.8,.8,.8,1);br.inputs['Mortar'].default_value=(.0,.0,.0,1)
    v=noise(n,.8,5); mpp=n.new('ShaderNodeMapping'); n.l(geo2:=n.new('ShaderNodeNewGeometry').outputs['Position'],mpp.inputs[0]); mpp.inputs['Scale'].default_value=(1.8,1.8,.16); streak=noise(n,1.,5,mpp.outputs[0]); cs=n.new('ShaderNodeVectorMath',operation='SCALE'); n.l(a.outputs[0],cs.inputs[0]); n.l(n.math('MINIMUM',1.06,n.math('ADD',.60,n.math('ADD',n.math('MULTIPLY',streak,.60),n.math('MULTIPLY',v,.22)))),cs.inputs['Scale'])
    h=n.math('ADD',n.math('MULTIPLY',br.outputs[0],.8),n.math('MULTIPLY',noise(n,5,4),.45)); n.bsdf(cs.outputs[0],.38 if rain else .70,h,.85,.08); tow=n.m
    out['arch']=[pl,me,gla,win,lam,sl,st,wo,tow,har]; return out
AZ={'s1':(112,7,2.4),'s2':(138,24,1.2),'s3':(178,16,1.6),'s4':(192,50,1.0),'s5':(236,28,1.2),'s6':(251,11,2.0),'s7':(264,5.5,6.),'moon':(256,37,3.),'glow':(268,16,62.),'soft':(200,80,110.)}
def sun_dir(az,el): a,e=np.radians(az),np.radians(el); return np.array([np.cos(e)*np.cos(a),-np.cos(e)*np.sin(a),np.sin(e)])
def sun(name,az,el,size,group,energy=np.pi):
    l=bpy.data.lights.new(name,'SUN'); l.energy=energy; l.angle=np.radians(size); o=bpy.data.objects.new(name,l); bpy.context.scene.collection.objects.link(o); d=Vector(-sun_dir(az,el)); o.rotation_euler=d.to_track_quat('-Z','Y').to_euler(); o.lightgroup=group; return o
def world(group='sky'):
    w=bpy.data.worlds.new('w'); bpy.context.scene.world=w; w.use_nodes=True; t=w.node_tree; t.nodes.clear(); o=t.nodes.new('ShaderNodeOutputWorld'); b=t.nodes.new('ShaderNodeBackground'); g=t.nodes.new('ShaderNodeTexCoord'); x=t.nodes.new('ShaderNodeSeparateXYZ'); r=t.nodes.new('ShaderNodeValToRGB')
    t.links.new(g.outputs['Generated'],x.inputs[0]); t.links.new(x.outputs[2],r.inputs[0]); e=r.color_ramp.elements; e[0].position=0.;e[0].color=(1.55,1.55,1.55,1);e[1].position=1.;e[1].color=(.62,.62,.62,1); q=e.new(.28); q.color=(1.05,1.05,1.05,1); q=e.new(.62); q.color=(.70,.70,.70,1)
    t.links.new(r.outputs[0],b.inputs[0]); t.links.new(b.outputs[0],o.inputs[0]); w.lightgroup=group
def groups(names,aovs=()):
    vl=bpy.context.view_layer
    for g in names: vl.lightgroups.add(name=g)
    for a in aovs: q=vl.aovs.add(); q.name=a; q.type='VALUE'
    vl.cycles.denoising_store_passes=True; vl.use_pass_position=True
def render(path):
    s=bpy.context.scene; im=s.render.image_settings
    try: im.media_type='MULTI_LAYER_IMAGE'
    except Exception: pass
    im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'; s.render.filepath=path; bpy.ops.render.render(write_still=True)
