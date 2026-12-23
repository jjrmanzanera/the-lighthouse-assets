# the place of every boat, animal and person, for the engine
import json,glob,os
S={}
for f in sorted(glob.glob('/home/claude/work/out/life/[0-5]-*.json')):
    n=os.path.basename(f)[2:-5]; X,Y,w,h=json.load(open(f)); r=[round(X/1092,5),round(Y/1144,5),round((X+w)/1092,5),round((Y+h)/1144,5)]; assert S.get(n,r)==r,(n,r,S[n]); S[n]=r
json.dump(S,open('/home/claude/work/engine2/spot.json','w'),separators=(', ',': ')); print(len(S))
