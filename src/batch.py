# All the finished pictures of one sea state, and the patches with boats and animals. python3 batch.py STATE [scenes|life]
import sys,time,glob,json; from grade import *
st=int(sys.argv[1]); what=sys.argv[2]; S=Sea('final2/dry%d.npz'%st,'final2/wet%d.npz'%st if os.path.exists('final2/wet%d.npz'%st) else None); t0=time.time()
DAY=['dawn','morning','noon','afternoon','golden','sunset','overcast','rain','storm','dim','dimrain','blue','fog','fogdim','morningb','noonb','afternoonb']; NIGHT=['night0','night1','night2','nightcloud','nightrain','nightstorm','nightfog','flash']; SEAS=['spring','summer','autumn','winter']
DIR=lambda n:'boats' if n.split('-')[0] in('trawler','yacht','coaster','tender') else 'life'
def pic(se,l,sea=None):
    q=sea or S; b=l[-1]=='b'; m=l[:-1] if b else l; k=SEAS.index(se) if se in SEAS else 3; seed=st*4+k+(20 if b else 0)
    if m=='noon': m='noonhigh' if se in('spring','summer') else 'noonlow'
    if l in('fog','fogdim','nightfog'): seed=st
    return q.render(m,se,b,seed)
if what=='scenes':
    J=[(se,se,l) for se in SEAS for l in DAY]+[('frost','frost',l) for l in DAY if l not in('rain','dimrain')]+[('night-'+n,se,l) for n,se in(('green','summer'),('brown','winter'),('frost','frost')) for l in NIGHT if not(n=='frost' and l=='nightrain')]
    for d,se,l in J:
        p='assets2/%s/%s-%d.jpg'%(d,l,st); os.makedirs(os.path.dirname(p),exist_ok=True)
        if not os.path.exists(p): save(p,pic(se,l),84)
else:
    import copy
    F=sorted(glob.glob('final2/life/%d-*.npz'%st)); os.makedirs('out/life',exist_ok=True); B={}; 
    for f in F: n=os.path.basename(f)[2:-4]; B[n]=json.load(open(f[:-4]+'.json'))
    def rect(b,h,w): return round(b[0]*1092),round(b[1]*1144)
    G=[]
    for n in B:
        for g in G:
            if all(B[n][0]>=B[m][2] or B[n][2]<=B[m][0] or B[n][1]>=B[m][3] or B[n][3]<=B[m][1] for m in g): g.append(n); break
        else: G.append([n])
    W,H=S.w,S.h; n_=0
    for g in G:
        base=np.load('final2/dry%d.npz'%st); d={k:np.nan_to_num(base[k].astype(np.float32),posinf=30,neginf=0) for k in base.files}; R={}
        for n in g:
            q=np.load('final2/life/%d-%s.npz'%(st,n)); h,w=q['_sea'].shape[:2]; x0=int(B[n][0]*W); y1=H-int((1-B[n][3])*H); y0=y1-h; best=None
            for dx in(-1,0,1):          # the renderer rounds the frame of a crop: find its place by the depth
                for dy in(-1,0,1):
                    X,Y=x0+dx,y0+dy
                    if X<0 or Y<0 or X+w>W or Y+h>H: continue
                    e=np.median(np.abs(d['_pos'][Y:Y+h,X:X+w]-np.nan_to_num(q['_pos'])).sum(-1))
                    if best is None or e<best[0]: best=(e,X,Y)
            e,X,Y=best; R[n]=(X,Y,w,h); mk=np.zeros((h,w),np.float32); mk[3:-3,3:-3]=1
            if X==0: mk[:,:3]=1
            if Y==0: mk[:3]=1
            if X+w==W: mk[:,-3:]=1
            if Y+h==H: mk[-3:]=1
            for k in d:
                if k in q.files: s_=(slice(Y,Y+h),slice(X,X+w)); a=mk if d[k].ndim==2 else mk[...,None]; d[k][s_]=d[k][s_]*(1-a)+np.nan_to_num(q[k].astype(np.float32),posinf=30,neginf=0)*a
            print(n,'offset',X-x0,Y-y0,'err %.3f'%e,flush=True)
        np.savez('out/life/t%d.npz'%st,**d); del d; L=Sea('out/life/t%d.npz'%st,'final2/wet%d.npz'%st if S.wd is not None else None); L.air=S.air
        obj=((S.sea>.5)&(L.sea<.5))|(np.abs(np.nan_to_num(L.pos)-np.nan_to_num(S.pos)).sum(-1)>.45)&(L.sea<.5); obj=cv2.dilate(obj.astype(np.uint8),np.ones((3,3)))
        if L.wd is not None: L.wm=L.wm*(1-obj)
        done=0
        for l in DAY+NIGHT:
            if l=='flash': continue
            def ok(n):
                night=l.startswith('night'); k=n.split('-')[0]
                if k in('trawler','coaster','seal'): return not(l in('fog','fogdim','nightfog') and k!='seal')
                if night or l in('blue',) and k not in('tender',) : return False
                if k=='tender': return l not in('fog','fogdim')
                if k=='keeper': return l not in('rain','dimrain','storm','fog','fogdim','dim')
                return l not in('rain','dimrain','fog','fogdim')
            N=[n for n in g if ok(n) and not os.path.exists('assets2/%s/%s%s-%s.png'%(DIR(n),'' if n.split('-')[0] in('keeper','puffins') else '%d-'%st,n,l))]
            if not N: continue
            bf='out/life/base%d-%s.npy'%(st,l)
            if not os.path.exists(bf): np.save(bf,pic('summer',l).astype(np.float16))
            base=np.load(bf).astype(np.float32)
            im=pic('summer',l,L); df=np.abs(im-base).max(-1); df=cv2.GaussianBlur(df,(0,0),1.2)
            for n in N:
                X,Y,w,h=R[n]; s_=(slice(Y,Y+h),slice(X,X+w)); land=n.split('-')[0] in('keeper','puffins','gulls','cormorant','seal'); e=df[s_]; o=obj[s_].astype(np.float32)
                a=smooth(.030,.075,e) if not land else smooth(.045,.10,e); near=cv2.GaussianBlur(cv2.dilate(o,np.ones((3,3)),iterations=20 if land else 60),(0,0),6); a=np.maximum(np.clip(a*near*1.6,0,1),cv2.dilate(o,np.ones((3,3)))*1.); a=cv2.GaussianBlur(cv2.dilate(a,np.ones((3,3))),(0,0),1.3); a=np.maximum(a,cv2.GaussianBlur(o,(0,0),.7))
                m=np.zeros((h,w),np.float32); m[6:-6,6:-6]=1
                if X==0: m[:,:6]=m[:,6:7]
                if Y==0: m[:6]=m[6:7]
                if X+w==W: m[:,-6:]=m[:,-7:-6]
                if Y+h==H: m[-6:]=m[-7:-6]
                a=a*cv2.GaussianBlur(m,(0,0),2.5); a[a<.02]=0; q=np.dstack([im[s_][...,::-1],a]); q[a==0]=0; os.makedirs('assets2/'+DIR(n),exist_ok=True); cv2.imwrite('assets2/%s/%s%s-%s.png'%(DIR(n),'' if n.split('-')[0] in('keeper','puffins') else '%d-'%st,n,l),(q*255+.5).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,9]); json.dump([X,Y,w,h],open('out/life/%d-%s.json'%(st,n),'w')); n_+=1
    print('patches',n_)
print(st,what,'done',round(time.time()-t0),flush=True)
