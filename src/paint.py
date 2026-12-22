# draws what shoot.mjs lays out, from the same picture files that the phone downloads
import json,sys,cv2,numpy as np,os,re
def draw(j,k=3):
    W,H=round(j['w']*k),round(j['h']*k); b=np.zeros((H,W,3),np.float32); b[:]=(.3,.26,.09)
    for i in j['items']:
        p='/home/claude/work/assets/'+re.sub(r'^.*?assets@[^/]+/','',i['url']); q=cv2.imread(p,-1)
        if q is None: print('MISSING',p,file=sys.stderr); j['missing']=1; continue
        q=q.astype(np.float32)/255; q=q if q.shape[2]==4 else np.dstack([q,np.ones(q.shape[:2],np.float32)]); q[...,:3]*=q[...,3:]
        h,w=q.shape[:2]; s=(max if i['mode']=='fill' else min)(i['w']/w,i['h']/h)*k; cx,cy=(i['x']+i['w']/2)*k,(i['y']+i['h']/2)*k; big=cv2.GaussianBlur(q,(0,0),.35/s) if s<.8 else q
        M=np.array([[s,0,cx-w*s/2+s/2-.5],[0,s,cy-h*s/2+s/2-.5]]); r=cv2.warpAffine(big,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); x0,x1,y0,y1=[round(v*k) for v in(i['x'],i['x']+i['w'],i['y'],i['y']+i['h'])]; m=np.zeros((H,W,1),np.float32); m[max(0,y0):max(0,y1),max(0,x0):max(0,x1)]=1; r=np.clip(r,0,1)*i['o']*m; b=b*(1-r[...,3:])+r[...,:3]
    return b
def corner(b,r):
    h,w=b.shape[:2]; m=np.zeros((h,w),np.float32); cv2.rectangle(m,(r,0),(w-r,h),1,-1); cv2.rectangle(m,(0,r),(w,h-r),1,-1)
    for x in(r,w-r-1):
        for y in(r,h-r-1): cv2.circle(m,(x,y),r,1,-1,cv2.LINE_AA)
    return b*m[...,None]+np.array([.93,.93,.94])*(1-m[...,None])
if __name__=='__main__':
    J=json.load(open(sys.argv[1])); out=sys.argv[2]; n=int(sys.argv[3]); k=float(sys.argv[4]) if len(sys.argv)>4 else 1.5; T=[]
    for j in J:
        b=draw(j,k); b=corner(b,int(24*k)); print(j.get('name'),j['world']['light'],j['world']['set'],'sea',j['world']['sea'],j['world']['fx'],[l['n'] for l in j['world']['life']]); T.append(cv2.copyMakeBorder(b,14,14,14,14,cv2.BORDER_CONSTANT,value=(.93,.93,.94)))
    h=max(t.shape[0] for t in T); w=max(t.shape[1] for t in T); T=[cv2.copyMakeBorder(t,0,h-t.shape[0],0,w-t.shape[1],cv2.BORDER_CONSTANT,value=(.93,.93,.94)) for t in T]
    while len(T)%n: T.append(np.full_like(T[0],.93))
    cv2.imwrite(out,(np.clip(np.vstack([np.hstack(T[i:i+n]) for i in range(0,len(T),n)]),0,1)*255).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,88])
