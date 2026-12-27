exec(open((__import__('os').environ['MGS_TOOLS']+'/fine.py')).read().split("A=[(")[0])
J=[('s03b',0x0A81644B,[(7000,0,0),(6550,0,0)]),('s07b',0x0A8163EB,[(0,0,0),(500,0,0)]),('s08c',0x0A8163CD,[(2250,0,-6000)]),('s08c',0x0A2638BC,[(3175,0,-6375),(2250,0,-6000)]),('s06a',0x0A8160AB,[(-6500,0,-6200),(-6000,0,-6000)]),('s10a',0x0A81642B,[(-500,-8100,-600),(0,-8000,0)]),('s10a',0x0A8B6257,[(0,-8000,0),(2000,-8000,-24000)]),('s11d',0x0A81646E,[(-250,-9075,0),(0,-9000,0)]),('s11i',0x0A81646F,[(-275,-9075,425),(0,-9000,0)]),('s11h',0x0A8164AB,[(0,0,0),(-350,0,-725)]),('s11h',0x0A52EB8B,[(0,0,0),(-350,0,-725)]),('s14e',0x0A8167CC,[(0,0,0),(850,-425,1100)]),('s17a',0x0A81682B,[(0,0,0),(-10000,0,0)]),('s18a',0x0A81684B,[(0,0,15000),(0,0,0)]),('s18a',0x0A7211E9,[(4000,0,0),(0,0,0),(1200,250,250)]),('d18a',0x0A81684B,[(0,0,15000),(0,0,0)]),('d18a',0x0A7211E9,[(4000,0,0),(0,0,0)]),('s16c',0x0A81680B,[(0,0,-4325)]),('s16c',0x0AE96B98,[(0,0,-4325)]),('s20a',0x0A8173AB,[(250,0,0),(0,0,0)]),('ending',0x0A8173AC,[(4225,0,-1325)]),('s12a',0x0A81678B,[(0,17875,0)]),('s12a',0x0AD34CB7,[(0,17875,0)]),('s09a',0x0A81640B,[(0,0,0)]),('s05a',0x0A81608B,[(0,-1000,0)]),('s13a',0x0A8167AB,[(0,0,0)])]
def go(j):
    st,i,starts=j; key=next(k for k in S if st in S[k]); q=np.concatenate([G(a) for a in key]); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); p,n,_=pts(t,200.); a,b,_=pts(T[i][0],300.); K=np.abs(n).argmax(1); B=np.abs(b).argmax(1); out=[]
    def code(x,k,o):
        c=np.empty((len(x),3),np.int64)
        for u in range(3): c[:,u]=np.floor((x[:,u]+40000)/(50 if u==k else 500))+o[u]
        return c@np.array([1,4000,16000000])
    occ=[np.unique(np.concatenate([code(p[K==k],k,o) for o in np.array(np.meshgrid(*[(0,) if u==k else (-1,0,1) for u in range(3)])).reshape(3,-1).T])) if (K==k).any() else np.zeros(0) for k in range(3)]
    def score(k,d): m=B==k; return float(np.isin(code(a[m]+d,k,(0,0,0)),occ[k]).mean()) if m.sum()>20 else 0
    for s in starts:
        d=np.array(s,float)
        for w in (1000,300):
            for k in (1,0,2):
                c=[]
                for o in range(-w,w+1,50): e=d.copy(); e[k]+=o; c.append((round(score(k,e),3),-abs(o),o))
                d[k]+=max(c)[2]
        out.append(([round(score(k,d),2) for k in range(3)],d.round().tolist()))
    return st,f'{i:08X}',out
if __name__=='__main__':
    with Pool(6) as p:
        for x in p.imap(go,J): print(*x)
