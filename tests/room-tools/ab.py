# ab.py out stage ex ey ez tx ty tz ... : new | original from a point
import sys; av=sys.argv[1:]; SP=(__import__('os').environ['MGS_TOOLS']+'/'); OUT,st=av[:2]; vv=list(map(float,av[2:]))
sys.argv=['x',st]; exec(open(SP+'gaps2.py').read().split('def go(')[0]); exec(open(SP+'rooms2.py').read()); from PIL import Image
new,old=both_rooms(st); v=np.array(vv).reshape(-1,2,3); S=Image.new('RGB',(1600,460*len(v)))
for i,(e,t) in enumerate(v):
    for j,r in enumerate((new,old)): S.paste(Image.fromarray(rv.shot(r,e,t,(796,456),1 if j else -1)),(j*800,i*460))
S.save(R+'builds/windows/tests/'+OUT)
