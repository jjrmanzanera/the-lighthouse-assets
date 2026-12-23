# From light passes to pictures: denoise each light, then mix them by the hour and the weather (all in linear light)
import ctypes; ctypes.CDLL('/usr/local/lib/libtbb.so.12',mode=ctypes.RTLD_GLOBAL)
import OpenEXR,oidn,numpy as np,cv2,sys,os
from fl import smooth
def load(path):
    f=OpenEXR.File(path,separate_channels=True); return {k:np.asarray(v.pixels,np.float32) for p in f.parts for k,v in p.channels.items()}
def rgb(c,name):
    pre=[k[:-2] for k in c if k.endswith('.R')]; m=[p for p in pre if p.endswith(name)][0]; return np.stack([c[m+'.R'],c[m+'.G'],c[m+'.B']],-1)
def val(c,name):
    k=[k for k in c if k.split('.')[-2:-1]==[name] ]; return c[k[0]]
DEV=None
def denoise(img,alb,nrm):
    global DEV
    if DEV is None: DEV=oidn.NewDevice(); oidn.CommitDevice(DEV)
    f=oidn.NewFilter(DEV,'RT'); img=np.ascontiguousarray(img,np.float32); out=np.zeros_like(img)
    oidn.SetSharedFilterImage(f,'color',img,oidn.FORMAT_FLOAT3,img.shape[1],img.shape[0]); oidn.SetSharedFilterImage(f,'albedo',alb,oidn.FORMAT_FLOAT3,img.shape[1],img.shape[0]); oidn.SetSharedFilterImage(f,'normal',nrm,oidn.FORMAT_FLOAT3,img.shape[1],img.shape[0])
    oidn.SetSharedFilterImage(f,'output',out,oidn.FORMAT_FLOAT3,img.shape[1],img.shape[0]); 
    try: oidn.capi.oidnSetFilter1b(f,b'hdr',True)
    except Exception:
        fn=ctypes.CDLL(os.path.join(os.path.dirname(oidn.__file__),'lib.linux.x64/libOpenImageDenoise.so.1.4.3')).oidnSetFilter1b; fn.argtypes=[ctypes.c_void_p,ctypes.c_char_p,ctypes.c_bool]; fn(f if isinstance(f,int) else f,b'hdr',True)
    oidn.CommitFilter(f); oidn.ExecuteFilter(f); e=oidn.GetDeviceError(DEV); oidn.ReleaseFilter(f); return np.maximum(out,0)
def prepare(path,out,groups):
    c=load(path); alb=np.ascontiguousarray(np.clip(rgb(c,'Denoising Albedo'),0,1),np.float32); k=[k for k in c if 'Denoising Normal' in k]; pre=k[0].rsplit('.',1)[0]; nrm=np.ascontiguousarray(np.stack([c[pre+'.'+a] for a in 'XYZ'],-1),np.float32)
    d={}
    for g in groups:
        im=rgb(c,'Combined_'+g); d[g]=denoise(im,alb,nrm).astype(np.float16)
    for a in('grass','flower','sea','foam','window','lamp','heath','shrub','spray','puddle','gap'):
        try: d['_'+a]=val(c,a).astype(np.float16)
        except Exception as e: pass
    p=[k for k in c if k.endswith('Position.X')][0][:-2]; d['_pos']=np.stack([c[p+'.'+a] for a in 'XYZ'],-1).astype(np.float32); d['_alb']=alb.astype(np.float16); d['_nrm']=nrm.astype(np.float16); np.savez(out,**d); return d
def tone(x,exposure=1.):
    # a soft film curve, with colours that fade toward white in the highlights
    x=np.maximum(x*exposure,0); l=x@np.array([.2126,.7152,.0722],np.float32); a,b,c_,d,e=2.51,.03,2.43,.59,.14
    f=lambda v:np.clip((v*(a*v+b))/(v*(c_*v+d)+e),0,1); per=f(x*.62); lum=f(l*.62); s=(x/(l[...,None]+1e-6))*lum[...,None]; y=.72*per+.28*np.clip(s,0,1); return np.where(y<=.0031308,12.92*y,1.055*np.maximum(y,1e-8)**(1/2.4)-.055)
C=lambda *a:np.array(a,np.float32)
if __name__=='__main__':
    from scene import AZ
    c=load(sys.argv[1]); G=sorted({k.split('Combined_')[1][:-2] for k in c if 'Combined_' in k and k.endswith('.R')}); del c; d=prepare(sys.argv[1],sys.argv[2],G); print({k:(v.shape,float(np.nanmean(v))) for k,v in d.items()})
