// Procedural fields for The Lighthouse: gradient noise, cellular noise, island volume, sea. gcc -O3 -march=native -ffast-math -fopenmp
#include <math.h>
#include <stdint.h>
#include <stdlib.h>
static inline uint32_t H(int x,int y,int z,uint32_t s){uint32_t h=s^((uint32_t)x*0x8da6b343u)^((uint32_t)y*0xd8163841u)^((uint32_t)z*0xcb1ab31fu);h^=h>>15;h*=0x2c1b3c6du;h^=h>>12;h*=0x297a2d39u;return h^(h>>15);}
static inline float U(uint32_t h){return (h>>8)*(1.f/16777216.f);}
static inline float fade(float t){return t*t*t*(t*(t*6-15)+10);}
static inline float lerp(float a,float b,float t){return a+(b-a)*t;}
static inline float grad(uint32_t h,float x,float y,float z){h&=15;float u=h<8?x:y,v=h<4?y:(h==12||h==14?x:z);return ((h&1)?-u:u)+((h&2)?-v:v);}
float n3(float x,float y,float z,uint32_t s){int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);x-=X;y-=Y;z-=Z;float u=fade(x),v=fade(y),w=fade(z);
 #define G(i,j,k) grad(H(X+i,Y+j,Z+k,s),x-i,y-j,z-k)
 return lerp(lerp(lerp(G(0,0,0),G(1,0,0),u),lerp(G(0,1,0),G(1,1,0),u),v),lerp(lerp(G(0,0,1),G(1,0,1),u),lerp(G(0,1,1),G(1,1,1),u),v),w);}
float fbm(float x,float y,float z,int o,uint32_t s){float a=.5f,r=0;for(int i=0;i<o;i++){r+=a*n3(x,y,z,s+i*17);x=x*2.03f+3.1f;y=y*2.03f+1.7f;z=z*2.03f+5.3f;a*=.5f;}return r;}
float ridg(float x,float y,float z,int o,uint32_t s){float a=.5f,r=0;for(int i=0;i<o;i++){float n=1-fabsf(n3(x,y,z,s+i*17));r+=a*n*n;x=x*2.07f+3.1f;y=y*2.07f+1.7f;z=z*2.07f+5.3f;a*=.5f;}return r;}
void wor(float x,float y,float z,uint32_t s,float*f1,float*f2,uint32_t*id){int X=(int)floorf(x),Y=(int)floorf(y),Z=(int)floorf(z);float a=1e9,b=1e9;uint32_t q=0;
 for(int k=-1;k<=1;k++)for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){uint32_t h=H(X+i,Y+j,Z+k,s);float px=X+i+U(h)-x,py=Y+j+U(h*0x9e3779b1u)-y,pz=Z+k+U(h*0x85ebca6bu)-z;float d=px*px+py*py+pz*pz;if(d<a){b=a;a=d;q=h;}else if(d<b)b=d;}*f1=sqrtf(a);*f2=sqrtf(b);*id=q;}
void wor2(float x,float y,uint32_t s,float*f1,float*f2){int X=(int)floorf(x),Y=(int)floorf(y);float a=1e9,b=1e9;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){uint32_t h=H(X+i,Y+j,7,s);float px=X+i+U(h)-x,py=Y+j+U(h*0x9e3779b1u)-y;float d=px*px+py*py;if(d<a){b=a;a=d;}else if(d<b)b=d;}*f1=sqrtf(a);*f2=sqrtf(b);}
static inline float ss(float a,float b,float v){float t=(v-a)/(b-a);t=t<0?0:t>1?1:t;return t*t*(3-2*t);}
// arrays of points
void v_fbm(int n,const float*p,float f,int o,uint32_t s,float*out){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++)out[i]=fbm(p[3*i]*f,p[3*i+1]*f,p[3*i+2]*f,o,s);}
void v_ridg(int n,const float*p,float f,int o,uint32_t s,float*out){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++)out[i]=ridg(p[3*i]*f,p[3*i+1]*f,p[3*i+2]*f,o,s);}
void v_wor(int n,const float*p,float f,uint32_t s,float*o1,float*o2,float*oid){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++){uint32_t q;wor(p[3*i]*f,p[3*i+1]*f,p[3*i+2]*f,s,o1+i,o2+i,&q);oid[i]=U(q*0x9e3779b1u);}}
float samp(const float*g,int nx,int ny,float x0,float y0,float h,float x,float y){float u=(x-x0)/h,v=(y-y0)/h;u=u<0?0:u>nx-1.001f?nx-1.001f:u;v=v<0?0:v>ny-1.001f?ny-1.001f:v;int i=(int)u,j=(int)v;u-=i;v-=j;const float*q=g+j*nx+i;return lerp(lerp(q[0],q[1],u),lerp(q[nx],q[nx+1],u),v);}
void v_samp(int n,const float*xy,const float*g,int nx,int ny,float x0,float y0,float h,float*o){
#pragma omp parallel for
 for(int i=0;i<n;i++)o[i]=samp(g,nx,ny,x0,y0,h,xy[2*i],xy[2*i+1]);}
float bed(float x,float y,float z){return z*.95f+.24f*x-.10f*y+.55f*n3(x*.06f,y*.06f,z*.1f,91);}
// ledges of tilted beds: each layer has its own stand-out
float ledge(float s){float t=s/1.05f;t+=.35f*sinf(t*1.7f);int i=(int)floorf(t);float f=t-i,a=U(H(i,3,1,77)),b=U(H(i+1,3,1,77));return lerp(a,b,ss(.72f,1.f,f))-.5f;}
// D: signed distance to the coast (inside > 0), P: top height, W: width of the slope, R: extra height of paths, pads. Volume > 0 inside
void volume(int nx,int ny,int nz,float x0,float y0,float z0,float h,const float*D,const float*P,const float*W,int gx,int gy,float gx0,float gy0,float gh,float*vol){
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<ny;j++)for(int i=0;i<nx;i++){float x=x0+i*h,y=y0+j*h;float d0=samp(D,gx,gy,gx0,gy0,gh,x,y);
  float p=samp(P,gx,gy,gx0,gy0,gh,x,y),w=samp(W,gx,gy,gx0,gy0,gh,x,y),steep=ss(7,3,w);
  for(int k=0;k<nz;k++){float z=z0+k*h;float*o=vol+((size_t)k*ny+j)*nx+i;
   if(d0<-9){*o=-3-z;if(*o<-2)*o=-2;continue;}
   float s=bed(x,y,z),cl=.35f+.65f*steep,top=ss(p*.98f+.2f,p*.70f,z);
   float f1,f2;uint32_t id;wor(x*.27f+.12f*z*.2f,y*.27f,z*.10f,5,&f1,&f2,&id);float crack=ss(.07f,.0f,f2-f1),blk=U(id)-.5f;float f3,f4;uint32_t i2;wor(x*.62f,y*.62f,z*.16f+s*.25f,6,&f3,&f4,&i2);float blk2=U(i2)-.5f,crk2=ss(.08f,.0f,f4-f3);
   float d=d0+cl*top*(2.3f*ledge(s)+.75f*ledge(s*3.1f+7)+2.3f*blk+.85f*blk2-1.2f*crack-.5f*crk2)+cl*3.0f*fbm(x*.13f,y*.13f,z*.13f,4,21)+.45f*fbm(x*.8f,y*.8f,z*1.1f,4,33);
   float t=d/w;float hgt;
   if(d<0)hgt=d*.75f; else {t=t>1?1:t;float toe=1.5f*ss(0,.45f,t);float up=lerp(powf(ss(.0f,1.f,t),.62f),powf(ss(.10f,.80f,t),.72f),steep);hgt=toe*(1-up)+p*up;}
   float g=hgt+.30f*fbm(x*.35f,y*.35f,0,3,8)*ss(0,3,d);
   float v=g-z; if(steep>.2f&&z>.3f&&z<p-.6f){float q=(d-w*.30f)*.9f; v=lerp(v,fminf(v,q),.0f);} 
   // the arch
   float ax=(x-30.6f)/3.2f,az=(z+.2f)/(6.3f+.5f*n3(x*.5f,y*.4f,z*.5f,4));float hole=1-sqrtf(ax*ax+az*az);if(y>-6&&y<26&&hole>-.5f){float c=-hole*2.6f+.5f*n3(x*.6f,y*.5f,z*.6f,14);if(c<v)v=c;}
   *o=v>2?2:v<-2?-2:v;}}
}
// the sea: n points (x,y), m trains (kx,ky,amp,phase,chop); local factors; out: dx,dy,dz and the squeeze (for whitecaps)
void sea(int n,const float*xy,int m,const float*w,const float*amp,const float*short_,const float*warp,float*out){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++){float x=xy[2*i],y=xy[2*i+1],dx=0,dy=0,dz=0,jxx=0,jyy=0,jxy=0;for(int q=0;q<m;q++){const float*c=w+5*q;float kx=c[0],ky=c[1],k=sqrtf(kx*kx+ky*ky)+1e-6f;float a=c[2]*(k<1.2f?amp[i]:short_[i]);float t=kx*x+ky*y+c[3]+warp[i]*k;float s=sinf(t),co=cosf(t);float ch=c[4];dz+=a*co;dx-=ch*a*kx/k*s;dy-=ch*a*ky/k*s;jxx-=ch*a*kx*kx/k*co;jyy-=ch*a*ky*ky/k*co;jxy-=ch*a*kx*ky/k*co;}
  out[4*i]=dx;out[4*i+1]=dy;out[4*i+2]=dz;out[4*i+3]=1-((1+jxx)*(1+jyy)-jxy*jxy);}}
// web of foam: 1 where the web is thickest
void lace(int n,const float*xy,float f,uint32_t s,float*out){
#pragma omp parallel for schedule(static)
 for(int i=0;i<n;i++){float x=xy[2*i]*f,y=xy[2*i+1]*f;float wx=fbm(x*.8f,y*.8f,1,3,s+3)*1.1f,wy=fbm(x*.8f,y*.8f,9,3,s+5)*1.1f;float a,b,c,d,e,g;wor2(x+wx,y+wy,s,&a,&b);wor2((x+wx)*2.3f+4,(y+wy)*2.3f,s+1,&c,&d);wor2((x+wx*.7f)*5.1f,(y+wy*.7f)*5.1f+8,s+2,&e,&g);
  float l1=1-ss(0,.42f,b-a),l2=1-ss(0,.45f,d-c),l3=1-ss(0,.5f,g-e);out[i]=.50f*l1+.31f*l2+.19f*l3;}}
// ---- 2.0 ----
// foam carried by the current: walk back along the flow and gather what left the rocks. bx,by: where the water was some seconds ago
void gather(int n,const float*xy,const float*S,const float*Ug,const float*Vg,int nx,int ny,float x0,float y0,float h,int steps,float ds,float tau,int mark,float*cov,float*bxy){
#pragma omp parallel for schedule(dynamic,4096)
 for(int i=0;i<n;i++){float x=xy[2*i],y=xy[2*i+1],c=0;bxy[2*i]=x;bxy[2*i+1]=y;for(int k=0;k<steps;k++){float s=samp(S,nx,ny,x0,y0,h,x,y)*expf(-k*ds/tau);if(s>c)c=s;float u=samp(Ug,nx,ny,x0,y0,h,x,y),v=samp(Vg,nx,ny,x0,y0,h,x,y);x-=u*ds;y-=v*ds;if(k+1==mark){bxy[2*i]=x;bxy[2*i+1]=y;}}cov[i]=c;}}
// AIR, marched along each line of sight from the top of the fog to what is seen. cam: right,up,forward,eye(12). par: base density, scale height, patchiness, cover, seed, wind x,y, lamp strength, lamp reach, light from above, floor
// out: transmittance, light of the sky gathered in the fog, light of the lantern gathered in the fog
void fogmarch(int w,int h,const float*P,const float*cam,const float*par,const float*lamp,float*T,float*A,float*G){
 float b=par[0],Hs=par[1],pt=par[2],cv=par[3];uint32_t sd=(uint32_t)par[4];
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int q=j*w+i;float dx=P[3*q]-cam[9],dy=P[3*q+1]-cam[10],dz=P[3*q+2]-cam[11];float L=sqrtf(dx*dx+dy*dy+dz*dz);dx/=L;dy/=L;dz/=L;float ztop=62.f,z1=P[3*q+2]<0?0:P[3*q+2];if(z1>ztop)z1=ztop;const int N=44;float tr=1,a=0,g=0;float st=(ztop-z1)/N/(-dz);float jit=U(H(i,j,3,9));
  for(int k=0;k<N;k++){float s=(k+jit)*st;float z=ztop+dz*s,back=(P[3*q+2]-z)/dz;float x=P[3*q]-dx*back,y=P[3*q+1]-dy*back;
   float f=fbm((x+par[5]*z*.12f)*.026f,(y+par[6]*z*.12f)*.030f,z*.045f,4,sd)+.35f*fbm(x*.085f,y*.085f,z*.10f,3,sd+7);float hh=Hs*(1.f+.9f*f*pt);if(hh<1)hh=1;float den=b*expf(-z/hh)*ss(-cv-.22f,-cv+.30f,f*pt+(1-pt)*.3f);
   den+=par[10]; float e=expf(-den*st);float ab=par[9]*(.45f+.55f*ss(-2,34,z));a+=tr*(1-e)*ab;float lx=x-lamp[0],ly=y-lamp[1],lz=z-lamp[2];float r2=lx*lx+ly*ly+lz*lz;g+=tr*(1-e)*par[7]/(1.f+r2/(par[8]*par[8]))*(.10f+1.f/(1.f+r2*.02f));tr*=e;}
  T[q]=tr;A[q]=a;G[q]=g;}}
// THE BEAM in the air: a flat sheet of light with a bright core that widens, drawn by the haze, mist or rain in its way. dir: angle, back beam strength. par: haze, patchiness, reach, seed, width0, spread, streak
void beammarch(int w,int h,const float*P,const float*cam,const float*lamp,const float*dir,const float*par,float*O){
 float c=cosf(dir[0]),s=sinf(dir[0]);uint32_t sd=(uint32_t)par[3];
#pragma omp parallel for schedule(dynamic,4)
 for(int j=0;j<h;j++)for(int i=0;i<w;i++){int q=j*w+i;float dx=P[3*q]-cam[9],dy=P[3*q+1]-cam[10],dz=P[3*q+2]-cam[11];float L=sqrtf(dx*dx+dy*dy+dz*dz);dx/=L;dy/=L;dz/=L;float o=0;const int N=72;float zt=lamp[2]+15,zb=lamp[2]-24;if(P[3*q+2]>zb)zb=P[3*q+2];if(zb>=zt){O[q]=0;continue;}float st=(zt-zb)/N;float jit=U(H(i,j,5,11));
  for(int k=0;k<N;k++){float z=zt-(k+jit)*st,back=(P[3*q+2]-z)/dz;float x=P[3*q]-dx*back-lamp[0],y=P[3*q+1]-dy*back-lamp[1],zz=z-lamp[2];float al=x*c+y*s,pe=-x*s+y*c;float m=1;if(al<0){al=-al;m=dir[1];}if(al<.9f)continue;
   float wd=par[4]+par[5]*al,wz=par[4]*.8f+par[5]*.62f*al;float r=(pe*pe)/(wd*wd)+(zz+.02f*al)*(zz+.02f*al)/(wz*wz);if(r>9)continue;float I=(expf(-r)+1.7f*expf(-r*5.5f))/(wd*wz);
   float n=fbm((x+lamp[0])*.055f,(y+lamp[1])*.055f,z*.09f,4,sd)*2.0f*par[1]+fbm(x*.21f,y*.21f,z*.3f,3,sd+3)*1.0f*par[1];float d=par[0]*(1+n);if(d<par[0]*.12f)d=par[0]*.12f;
   o+=m*I*d*expf(-al/par[2])*ss(.8f,3.2f,al)*st;}
  O[q]=o;}}
