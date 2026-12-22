import sys; from grade import *
S=Sea(sys.argv[1])
for j in sys.argv[3].split(','):
    m,se,b=(j.split(':')+['',''])[:3]; save(sys.argv[2]+m+b+'.jpg',S.render(m,se or 'summer',bool(b)),86); print(m,os.path.getsize(sys.argv[2]+m+b+'.jpg')//1024)
