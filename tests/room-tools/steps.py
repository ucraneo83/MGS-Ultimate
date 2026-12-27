exec(open((__import__('os').environ['MGS_TOOLS']+'/steps.py')).read().split("for a,i in")[0])
def fl(t,lab):   # flights: treads grouped by side, slope
    c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); a=np.linalg.norm(c,axis=1); t=t[(np.abs(c[:,1])/np.maximum(a,1e-9)>.95)&(a>4e4)]; S={}
    for x in t:
        lo,hi=x.min(0),x.max(0)
        for side,u in (('z-',0),('x+',2),('z+',0),('x-',2)):
            w=2-u; o=(lo[w]<=-6300 and hi[w]<=-4300) if side[1]=='-' else (hi[w]>=5300 if side[0]=='z' else hi[w]>=6300) and lo[w]>=3300
            d=hi[u]-lo[u]
            if o and 150<d<400: S.setdefault((side,int(round(d/50)*50)),[]).append((int(round(x[:,1].mean())),int(lo[u]),int(hi[u])))
    for k,l in sorted(S.items()): l=sorted(set(l)); print('  ',lab,k,len(l),l[0],l[-1])
for a,i in ((9843,0x0A4F52E3),(9848,0x0AE71290),(9849,0x0AE8F076),(10219,0x0A5052E3),(10224,0x0AE81290),(10229,0x0AE97498),(9845,0x0A287E63),(9846,0x0A981A62),(10221,0x0ACF60A6),(10220,0x0ACF60A8),(10223,0x0ACF60A7),(10225,0x0ACF60A9)):
    q=GZ(a); print('==',a,'%08X'%i); fl(np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]),'old'); fl(T[i][0],'new')
