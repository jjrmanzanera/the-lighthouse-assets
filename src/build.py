import json,sys,re
rev=json.load(open('/home/claude/work/engine/rev.json')); e=open('/home/claude/work/engine/engine.js').read(); v=open('/home/claude/work/engine/view.js').read().replace('__REV__',json.dumps(rev)).replace('__VIEW__',open('/home/claude/work/engine/viewurl').read().strip()); open('/home/claude/lighthouse/widget.js','w').write(e+v); print(len(e+v),(e+v).count('\n'))
