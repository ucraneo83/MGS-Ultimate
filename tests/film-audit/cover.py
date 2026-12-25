# which frames of which film have been covered by the runs so far (30 film frames = 60 ticks)
import glob,re,json
D='D:/ClaudeCode/MGS-Ultimate/builds/windows/tests/films3/'; C=json.load(open('D:/ClaudeCode/MGS-Ultimate/assets-local/derived/streams/casts.json')); by={}
for k,v in C.items(): by.setdefault((k[0],v[1],v[0]),[]).append(k)
best={}
for p in glob.glob(D+'c*.txt'):
    t=open(p,errors='replace').read(); m=re.search(r'vblanks (\d+)-(\d+)',t)
    if not m: continue
    end=int(m[2]); d=re.search(r'c(\d)\.',p)[1]; ev=re.findall(r'cast (\w+) of (\d+) frames begins at vblank (\d+)|ended at its frame (\d+)',t); cur=None
    for h,n,v,e in ev:
        if h:
            cur=(h,int(n),int(v)); fr=min(int(n),(end-int(v))//2)
            for k in by.get((d,h,int(n)),[]): best[k]=max(best.get(k,(0,))[0:1]+(0,))and max(best.get(k,(0,int(n),''))
                ,(fr,int(n),p[-10:-4])) if False else max(best.get(k,(0,int(n),'')),(fr,int(n),p.split('c')[-1][:-4]))
        elif cur and e and int(e)<cur[1]:
            for k in by.get((d,cur[0],cur[1]),[]):
                if best[k][2]==p.split('c')[-1][:-4]: best[k]=(min(best[k][0],int(e)),)+best[k][1:]
part=[(k,v) for k,v in best.items() if v[0]<v[1]*.97]; none=[k for k,v in C.items() if k not in best and v[2]>0]
key=lambda k:[int(x) for x in k.split('.')]
print(len(best),'films seen; only in part:',[f'{k}: {v[0]} of {v[1]} (run {v[2]})' for k,v in sorted(part,key=lambda x:key(x[0]))]); print('not seen yet:',sorted(none,key=key))
