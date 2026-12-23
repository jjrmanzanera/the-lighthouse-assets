from lifegrade import *
for f in sorted(glob.glob('life/*.exr')):
    for m in KEYS: im,A=grade(f,m,size=.5); save('assets/life/%s-%s.png'%(os.path.basename(f)[:-4],m),im,A)
