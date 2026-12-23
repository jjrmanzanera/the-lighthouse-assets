import ctypes as C, numpy as np, os
L=C.CDLL(os.path.join(os.path.dirname(os.path.abspath(__file__)),'libfield.so'))
F=np.ctypeslib.ndpointer(np.float32,flags='C')
f,i,u=C.c_float,C.c_int,C.c_uint32
L.v_fbm.argtypes=[i,F,f,i,u,F];L.v_ridg.argtypes=[i,F,f,i,u,F];L.v_wor.argtypes=[i,F,f,u,F,F,F];L.v_samp.argtypes=[i,F,F,i,i,f,f,f,F]
L.volume.argtypes=[i,i,i,f,f,f,f,F,F,F,i,i,f,f,f,F];L.sea.argtypes=[i,F,i,F,F,F,F,F];L.lace.argtypes=[i,F,f,u,F]
L.gather.argtypes=[i,F,F,F,F,i,i,f,f,f,i,f,f,i,F,F];L.fogmarch.argtypes=[i,i,F,F,F,F,F,F,F];L.beammarch.argtypes=[i,i,F,F,F,F,F,F]
a32=lambda v:np.ascontiguousarray(v,np.float32)
def fbm(p,fr,o,s): p=a32(p);r=np.empty(len(p),np.float32);L.v_fbm(len(p),p,fr,o,s,r);return r
def ridg(p,fr,o,s): p=a32(p);r=np.empty(len(p),np.float32);L.v_ridg(len(p),p,fr,o,s,r);return r
def wor(p,fr,s): p=a32(p);a,b,c=(np.empty(len(p),np.float32) for _ in range(3));L.v_wor(len(p),p,fr,s,a,b,c);return a,b,c
def samp(xy,g,x0,y0,h): xy=a32(xy);r=np.empty(len(xy),np.float32);L.v_samp(len(xy),xy,a32(g),g.shape[1],g.shape[0],x0,y0,h,r);return r
def lace(xy,fr,s): xy=a32(xy);r=np.empty(len(xy),np.float32);L.lace(len(xy),xy,fr,s,r);return r
def smooth(a,b,v): t=np.clip((v-a)/(b-a),0,1);return t*t*(3-2*t)
def gather(xy,S,U,V,x0,y0,h,steps,ds,tau,mark):
    xy=a32(xy);c=np.empty(len(xy),np.float32);b=np.empty((len(xy),2),np.float32);L.gather(len(xy),xy,a32(S),a32(U),a32(V),S.shape[1],S.shape[0],x0,y0,h,steps,ds,tau,mark,c,b);return c,b
