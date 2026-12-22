# packs for the larger view: one small file per season and light, with the six seas inside
import glob,os,cv2,json,base64,collections,numpy as np,re
os.chdir('/home/claude/work'); os.system('rm -rf page/a; mkdir -p page/a'); P=collections.defaultdict(dict); enc=lambda b:base64.b64encode(b).decode()
for f in sorted(glob.glob('assets/*/*.jpg')):
    st,n=f.split('/')[1:]; l,s=re.match(r'(\w+)-(\d)\.jpg',n).groups(); P[st+'-'+l][s]=enc(cv2.imencode('.webp',cv2.imread(f),[cv2.IMWRITE_WEBP_QUALITY,68])[1].tobytes())
for k,v in P.items(): json.dump(v,open('page/a/%s.json'%k,'w'),separators=(',',':'))
webp=lambda f:enc(cv2.imencode('.webp',cv2.imread(f,-1),[cv2.IMWRITE_WEBP_QUALITY,82])[1].tobytes())
json.dump({os.path.basename(f)[:-4]:webp(f) for f in sorted(glob.glob('assets/life/*.png'))},open('page/a/life.json','w'),separators=(',',':'))
fx={os.path.basename(f)[:-4]:webp(f) for f in sorted(glob.glob('assets/fx/*.png')) if not re.search('beam|rain$|rainheavy|snow|rain\\.',f)}
d=np.load('final/sea2.npz'); s=np.nan_to_num(d['_sea'].astype(np.float32)); s=cv2.GaussianBlur(cv2.erode(np.clip(s,0,1),np.ones((5,5))),(0,0),5); fx['mask']=enc(cv2.imencode('.webp',(np.dstack([s]*3)*255).astype(np.uint8),[cv2.IMWRITE_WEBP_QUALITY,85])[1].tobytes())
json.dump(fx,open('page/a/fx.json','w'),separators=(',',':')); F=sorted(glob.glob('page/a/*')); print(len(F),sum(map(os.path.getsize,F))//2**20,'MB'); print(' '.join(os.path.basename(f)[:-5] for f in F))
