# All the finished pictures of one sea state
import sys,time; from grade import *
sea=int(sys.argv[1]); S=Sea('final/sea%d.npz'%sea); out='assets'; t=time.time(); n=0
def go(st,name,mood,b=False,seed=0):
    global n; p='%s/%s/%s-%d.jpg'%(out,st,name,sea); os.makedirs(os.path.dirname(p),exist_ok=True); save(p,S.render(mood,'summer' if st=='night' else st,b,seed),84); n+=1
for k,st in enumerate(('spring','summer','autumn','winter')):
    noon='noonhigh' if k<2 else 'noonlow'
    for m in('dawn','morning','afternoon','golden','sunset','overcast','dim','blue'): go(st,m,m,False,k)
    go(st,'noon',noon); go(st,'morningb','morning',True,10+k+4*sea); go(st,'noonb',noon,True,30+k+4*sea); go(st,'afternoonb','afternoon',True,50+k+4*sea)
    if sea>=3: go(st,'storm','storm',False,k)
    if sea<=2: go(st,'fog','fog',False,k+4*sea); go(st,'fogdim','fogdim',False,8+k+4*sea)
if sea<=4:
    for m in('dawn','morning','golden','overcast','dim','blue'): go('frost',m,m)
    go('frost','noon','noonlow')
for m in('night0','night1','night2','nightcloud'): go('night',m,m)
if sea<=2: go('night','nightfog','nightfog',False,sea)
if sea>=3: go('night','flash','flash',False,sea)
print(sea,n,round(time.time()-t))
