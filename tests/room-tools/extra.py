exec(open((__import__('os').environ['MGS_TOOLS']+'/icp.py')).read().split("J=[(")[0].replace("V is not None and n>=8 and np.ptp(V.reshape(-1,3).astype(int),axis=0).max()>1500","V is not None and n>=4"))
A={'s00a':[('area01a',(0,0,0))],'s01a':[('area02a',(0,0,0))],'s02a':[('area04a',(0,0,0))],'s02b':[('area04a',(0,0,0))],'s02c':[('area07a',(0,0,0))],'s02d':[('area07a',(0,0,0))],'s03a':[('area05a',(0,0,0))],'d03a':[('demo05a',(0,0,0))],'s03b':[('area16a',(6550,0,0))],'s04a':[('area06a',(0,0,0))],'s04b':[('area06b',(0,0,0))],'s04c':[('area06c',(0,0,0))],'s05a':[('area08a',(0,-1000,0))],'s06a':[('area09a',(-6500,0,-6200))],'s07a':[('area10a',(0,0,0))],'s07b':[('area13a',(0,0,0))],'s08a':[('area11a',(0,0,0))],'s08b':[('area12b',(0,0,0))],'s08c':[('area12c',(2250,0,-6000)),('area12a',(2250,0,-6000))],'s09a':[('area14a',(-50,0,50)),('area14a',(0,0,0))],'s10a':[('area15a',(0,-8100,-50)),('area15a',(1500,-8100,-24600))],'s11b':[('area17b',(0,0,0))],'s11d':[('area17d',(-250,-9075,0))],'s11g':[('area17c',(0,0,0))],'s11h':[('area19a',(0,0,0))],'s11i':[('area17e',(225,-9075,-225))],'s12a':[('area20a',(0,17875,0))],'s13a':[('area21a',(0,0,0))],'s14e':[(f'area22{x}',(0,0,0)) for x in 'abcd'],'s15a':[('area23a',(0,0,0))],'s15b':[('area23b',(0,0,0))],'s16a':[('area24a',(0,10500,-4325))],'s16b':[('area24a',(0,4500,-4325))],'s16c':[('area24a',(0,0,-4325))],'s16d':[('area24b',(0,0,-4325))],'s17a':[('area25a',(500,0,0))],'s18a':[('area26a',(3600,0,50)),('area26a',(0,0,15000))],'d18a':[('area26a',(3600,0,50)),('area26a',(0,0,15000))],'s19a':[('area27a',(0,0,0))],'s20a':[('demo51a',(0,0,0))],'ending':[('demo51b',(4225,0,-1325))]}
from collections import Counter
use=Counter(); bones={}
for g,o,t in pickle.load(open(__import__('os').path.expanduser('~/mgs/tts_rooms.pkl'),'rb')):
    for i,e,b,n,V,a in o:
        bones[i]=b
        if g[2:6]=='area': use[i]+=1
def go(st):
    key=next(k for k in S if st in S[k]); q=np.concatenate([G(a) for a in key]); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); p,n,_=pts(t,200.); K=np.abs(n).argmax(1)
    def code(x,k,o):
        c=np.empty((len(x),3),np.int64)
        for u in range(3): c[:,u]=np.floor((x[:,u]+40000)/(50 if u==k else 500))+o[u]
        return c@np.array([1,4000,16000000])
    occ=[np.unique(np.concatenate([code(p[K==k],k,o) for o in np.array(np.meshgrid(*[(-1,0,1) for u in range(3)])).reshape(3,-1).T])) if (K==k).any() else np.zeros(0) for k in range(3)]; out=[]
    for g,s in A[st]:
        for i in T:
            if g not in T[i][1] or use[i]>4 or bones[i]>=18 and np.ptp(T[i][0].reshape(-1,3).astype(int),axis=0).max()<2500: continue
            v=T[i][0]; a,b,_=pts(v,200.); a=a+np.array(s); B=np.abs(b).argmax(1); h=sum(np.isin(code(a[B==k],k,(0,0,0)),occ[k]).sum() for k in range(3))/len(a); size=np.ptp(v.reshape(-1,3),axis=0); c=(v.reshape(-1,3).max(0)+v.reshape(-1,3).min(0))/2
            if h>.3 or len(v)>1500: out.append((len(v),f'{i:08X}:{len(v)}t {h:.2f} size{"x".join(str(int(x)) for x in size)}@{",".join(str(int(x)) for x in c)}'))
    return st,A[st],[x for _,x in sorted(out,reverse=True)]
if __name__=='__main__':
    with Pool(6) as p:
        for x in p.imap(go,A): print(x[0],x[1],len(x[2]),' | '.join(x[2][:9]))
