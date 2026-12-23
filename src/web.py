# packs for the larger view: one small file per season and light, with the six seas inside
import glob,os,cv2,json,base64,collections,numpy as np,re
os.chdir('/home/claude/work'); os.system('rm -rf page2/a; mkdir -p page2/a'); P=collections.defaultdict(dict); enc=lambda b:base64.b64encode(b).decode()
for f in sorted(glob.glob('assets2/*/*.jpg')):
    st,n=f.split('/')[1:]; l,s=re.match(r'(\w+)-(\d)\.jpg',n).groups(); P[st+'-'+l][s]=enc(cv2.imencode('.webp',cv2.imread(f),[cv2.IMWRITE_WEBP_QUALITY,54])[1].tobytes())
for k,v in P.items(): json.dump(v,open('page2/a/%s.json'%k,'w'),separators=(',',':'))
webp=lambda f,q=82:enc(cv2.imencode('.webp',cv2.imread(f,-1),[cv2.IMWRITE_WEBP_QUALITY,q])[1].tobytes())
Q=collections.defaultdict(dict)
for f in sorted(glob.glob('assets2/life/*.png')+glob.glob('assets2/boats/*.png')): n,l=os.path.basename(f)[:-4].rsplit('-',1); Q[n][l]=webp(f,70)
for n,v in Q.items(): json.dump(v,open('page2/a/life-%s.json'%n,'w'),separators=(',',':'))
fx={os.path.basename(f)[:-4]:webp(f) for f in sorted(glob.glob('assets2/fx/*.png')) if not re.search('beam|rain$|rainheavy|snow|rain\\.',f)}
d=np.load('final2/dry2.npz'); s=np.nan_to_num(d['_sea'].astype(np.float32)); s=cv2.GaussianBlur(cv2.erode(np.clip(s,0,1),np.ones((5,5))),(0,0),5); fx['mask']=enc(cv2.imencode('.webp',(np.dstack([s]*3)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,85])[1].tobytes())
json.dump(fx,open('page2/a/fx.json','w'),separators=(',',':')); F=sorted(glob.glob('page2/a/*')); print(len(F),sum(map(os.path.getsize,F))//2**20,'MB'); print(' '.join(os.path.basename(f)[:-5] for f in F))

