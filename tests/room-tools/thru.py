# thru.py stage... : rays through the holes of the original's upright surfaces: how many the new room stops within 200 of it; groups where nearly all are stopped
import sys; ST=sys.argv[1:]; SP=(__import__('os').environ['MGS_TOOLS']+'/')
sys.argv=['x','s03a']; exec(open(SP+'gaps2.py').read().split('def go(')[0]); exec(open(SP+'rooms2.py').read()); H=rv.hd_rooms; rng=np.random.default_rng(3)
for st in ST:
    try: new,old=both_rooms(st)
    except Exception as x: print(st,repr(x)[:60],flush=True); continue
    O,UVo,_,ow,op=old; P,UVn,_,pw,pp=new; ho=np.array([(a[...,3]<100).mean() for a in op]); n=np.cross(O[:,1]-O[:,0],O[:,2]-O[:,0]); L=np.linalg.norm(n,axis=1); k=np.flatnonzero((ho[ow]>.2)&(np.abs(n[:,1])<.5*L)&(L>0)); hn=np.array([(a[...,3]<100).mean() for a in pp])
    if not len(k): continue
    g=H.together(O[k]); pc=P.mean(1); pr=np.abs(P-pc[:,None]).max((1,2)); out=[]
    for u in np.unique(g):
        f=k[g==u]; A=L[f]/2
        if A.sum()<4e5: continue
        b=O[f].reshape(-1,3); near=((pc-pr[:,None]<b.max(0)+250)&(pc+pr[:,None]>b.min(0)-250)).all(1); T=P[near]; tu=UVn[near]; tw=pw[near]
        stop=tot=0
        for i in rng.choice(f,140,p=A/A.sum()):
            w=rng.random(3); w/=w.sum(); a=op[ow[i]]; uv=w@UVo[i]; px=a[int(uv[1]*a.shape[0])%a.shape[0],int(uv[0]*a.shape[1])%a.shape[1]]
            if px[3]>100: continue
            tot+=1; d=n[i]/L[i]; p=w@O[i]-d*200
            if len(T):
                r,j=H.ray(T,p,d,400)
                if j>=0:
                    if hn[tw[j]]>.03:
                        e1,e2,q=T[j,1]-T[j,0],T[j,2]-T[j,0],p+d*r-T[j,0]; m=np.linalg.lstsq(np.column_stack([e1,e2]),q,rcond=None)[0]; v=tu[j,0]+m[0]*(tu[j,1]-tu[j,0])+m[1]*(tu[j,2]-tu[j,0]); a=pp[tw[j]]; stop+=a[int(v[1]*a.shape[0])%a.shape[0],int(v[0]*a.shape[1])%a.shape[1],3]>100
                    else: stop+=1
        if tot>12 and stop/tot>.72: out.append((round(float(A.sum()/1e6),1),f'{stop}/{tot}',b.min(0).round().astype(int).tolist(),b.max(0).round().astype(int).tolist()))
    out.sort(reverse=True); print(st,len(out),out[:12],flush=True)
