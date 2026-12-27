# for each stage: which models of the area lie on the original, and by exactly how much they are shifted
exec(open((__import__('os').environ['MGS_TOOLS']+'/fft.py')).read().split("def tt(i)")[0].replace("n>=400 and V is not None and np.ptp(V.reshape(-1,3).astype(int),axis=0).max()>7000","V is not None and n>=8 and np.ptp(V.reshape(-1,3).astype(int),axis=0).max()>1500"))
A=[('s00a','area01a',(0,0,0)),('d00a','area01a',(0,0,0)),('s01a','area02a',(0,0,0)),('d01a','area02a',(0,0,0)),('s02a','area04a',(0,0,0)),('s02b','area04a',(0,0,0)),('s02c','area07a',(0,0,0)),('s02d','area07a',(0,0,0)),('s03a','area05a',(0,0,0)),('d03a','area05a',(0,0,0)),('s03b','area16a',(7,0,0)),('s03c','area16a',(7,0,0)),('s04a','area06a',(0,0,0)),('s04b','area06b',(0,0,0)),('s04c','area06c',(0,0,0)),('s05a','area08a',(0,-1,0)),('s06a','area09a',(-6,0,-6)),('s07a','area10a',(0,0,0)),('s07c','area10a',(0,0,0)),('s07b','area13a',(0,0,0)),('s08a','area11a',(0,0,0)),('s08b','area12b',(0,0,0)),('s08c','area12a',(2,0,-6)),('s08c','area12c',(2,0,-6)),('s09a','area14a',(0,0,0)),('s10a','area15a',(0,-8,0)),('s11b','area17b',(0,0,0)),('s11d','area17d',(0,-9,0)),('s11g','area17c',(0,0,0)),('s11h','area19a',(0,0,0)),('s11i','area17e',(0,-9,0)),('s12a','area20a',(0,18,0)),('s12b','area20a',(0,18,0)),('s13a','area21a',(0,0,0)),('s14e','area22a',(0,0,0)),('s14e','area22b',(0,0,0)),('s14e','area22c',(0,0,0)),('s14e','area22d',(0,0,0)),('s15a','area23a',(0,0,0)),('s15b','area23b',(0,0,0)),('s16a','area24a',(0,11,-4)),('s16b','area24a',(0,5,-4)),('s16c','area24a',(0,0,-4)),('s16d','area24b',(0,0,-4)),('d16e','area24a',(0,0,-4)),('s17a','area25a',(0,0,0)),('s18a','area26a',(0,0,0)),('d18a','area26a',(0,0,15)),('s19a','area27a',(0,0,0)),('s20a','demo51a',(0,0,0)),('ending','demo51b',(4,0,-1))]
def hist(p,n,k,w):  # where planes across this axis lie
    m=np.abs(n[:,k])>.9; return np.bincount(np.clip(((p[m,k]+40000)/25).astype(int),0,3299),w[m]*np.sign(n[m,k]).clip(-1,1)*0+w[m],3300)
def go(x):
    st,g,s=x; key=next(k for k,v in S.items() if st in v); q=np.concatenate([G(a) for a in key]); t=np.concatenate([q[:,[0,1,2]],q[:,[0,2,3]]]); p,n,w=pts(t); H=[hist(p,n,k,w) for k in range(3)]
    ids=[i for i in T if g in T[i][1]]; big=max(ids,key=lambda i:len(T[i][0])); P=np.concatenate([T[i][0] for i in ids]); pp,nn,ww=pts(T[big][0]); d=[]
    for k in range(3):
        h=hist(pp,nn,k,ww); c=[(float((np.minimum(np.roll(h,o),H[k])).sum()),o*25) for o in range(int(s[k]*40)-48,int(s[k]*40)+49)]; d.append(max(c)[1])
    from collections import defaultdict
    cell=lambda p,o=0:np.floor((p+o)/400).astype(int)@np.array([1,1000,1000000])
    K=np.abs(n).argmax(1); occ=[set((cell(p[K==k]+np.array(e)*200)).tolist()) for k in range(3) for e in [(0,0,0)]]
    near=[set().union(*[set(cell(p[K==k]+np.array([a,b,c])*250.).tolist()) for a in(-1,0,1) for b in(-1,0,1) for c in(-1,0,1)]) for k in range(3)]
    out=[]
    for i in ids:
        a,b,c=pts(T[i][0]); a=a+d; K2=np.abs(b).argmax(1); hit=sum(np.isin(cell(a[K2==k]),list(near[k])).sum() for k in range(3))/len(a); out.append(f'{i:08X}:{len(T[i][0])}t {hit:.2f}')
    return st,g,s,d,out
if __name__=='__main__':
    with Pool(6) as p:
        for st,g,s,d,o in p.imap(go,A): print(st,g,s,'->',d,'|',' '.join(sorted(o,key=lambda x:-int(x.split(':')[1].split('t')[0]))[:14]))
