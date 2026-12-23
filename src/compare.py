import json,sys,cv2,numpy as np,importlib.util as u
def mod(p): s=u.spec_from_file_location(p.replace('/','_')[:-3],p); m=u.module_from_spec(s); s.loader.exec_module(m); return m
W='/home/claude/work/'; T=[]; import os; os.makedirs(W+'cmp/i',exist_ok=True)
for v,e in((1,'engine'),(2,'engine2')):
    m=mod(W+e+'/paint.py'); J=json.load(open(W+'out/p%d.json'%v)); R=[]
    for i,j in enumerate(J):
        b=np.clip(m.draw(j,3),0,1); assert not j.get('missing'); cv2.imwrite(W+'cmp/i/%d-%d.jpg'%(i+1,v),(b*255).astype(np.uint8),[1,86]); w=j['world']; print(v,j['name'],w['light'],w['set'],w['sea'],w['fx'],w['life'] if v==2 else [q['n'] for q in w['life']]); R.append(m.corner(m.draw(j,1.5),36))
    T.append(R)
bg=.93; P=lambda x:cv2.copyMakeBorder(x,10,10,10,10,cv2.BORDER_CONSTANT,value=(bg,bg,bg+.01)); rows=[]
from cv2 import putText
for a in range(0,8,4):
    for v in(0,1):
        r=np.hstack([P(x) for x in T[v][a:a+4]]); s=np.full((r.shape[0],70,3),bg); t=np.full((70,r.shape[0],3),237,np.uint8); putText(t,'%d.0'%(v+1),(r.shape[0]//2-40,48),cv2.FONT_HERSHEY_DUPLEX,1.3,(70,55,40),2,cv2.LINE_AA); rows.append(np.hstack([np.rot90(t)/255.,r]))
    rows.append(np.full((26,rows[0].shape[1],3),bg))
cv2.imwrite(W+'out/The Lighthouse 1.0 y 2.0.jpg',(np.clip(np.vstack(rows[:-1]),0,1)*255).astype(np.uint8),[1,88])
