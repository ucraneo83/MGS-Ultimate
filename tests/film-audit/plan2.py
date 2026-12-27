# runs which cover every film: natural starts with what follows them; the rest by the switch
import json,re,glob,os,sys
B='D:/ClaudeCode/MGS-Ultimate/assets-local/derived/streams/'; T='D:/ClaudeCode/MGS-Ultimate/builds/windows/tests/scout/'
C=json.load(open(B+'casts.json')); ST=json.load(open(B+'film_procs.json')); by={}
for k,(f,c,_) in C.items(): by.setdefault((f,c),[]).append(k)
F={}
for p in glob.glob(T+'*.txt'):
    d,st,v=os.path.basename(p)[:-4].split('_')
    for c,f in re.findall(r'cast (\w+) of (\d+) frames',open(p).read()):
        for k in by.get((int(f),c),[]):
            if k[0]==d: F.setdefault(k,[]).append((st,int(v)))
key=lambda s:[int(x) for x in s.split('.')]; allf=sorted(C,key=key); runs=[]; got=set()
for k in allf:
    if k not in F: continue
    st,v=sorted(F[k],key=lambda a:a[1])[0]; L=C[k][0]*2+260; d,i=key(k); cover=[k]; j=i+1
    while f'{d}.{j}' in C and f'{d}.{j}' not in F and st in [a for a,_,_ in ST[f'{d}.{j}']]: L+=C[f'{d}.{j}'][0]*2+120; cover.append(f'{d}.{j}'); j+=1
    runs.append((k,d,st,v,min(L,14000),cover)); got|=set(cover)
rest=[k for k in allf if k not in got]
if __name__=='__main__':
    print(len(glob.glob(T+'*.txt')),'scouted; natural',len(F),'runs',len(runs),'films hoped for',len(got),'minutes',round(sum(r[4] for r in runs)/3600)); print('rest',rest)
    open((__import__('os').environ['MGS_TOOLS']+'/runs.txt'),'w',newline='\n').write(''.join(f'c{r[0]} {r[1]} {r[2]} {r[3]} {r[4]}\n' for r in sorted(runs,key=lambda r:-r[4])))
