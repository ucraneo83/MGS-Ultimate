import sys,re,struct,json
sys.path.insert(0,(__import__('os').environ['MGS_TOOLS']+'')); from films3 import *
def files(D):
    out=[]; at=2048; i=4; R=[]
    while D[i:i+8]!=b'\0'*8 and i<2048:
        ident,mode,ext,size=struct.unpack_from('<HccI',D,i); R.append((ident,mode,ext,size)); i+=8
    k=0
    while k<len(R):
        ident,mode,ext,size=R[k]
        if mode==b'c':
            j=k
            while j<len(R) and R[j][1]==b'c' and R[j][2]!=b'\xff': j+=1
            end=R[j][3] if j<len(R) else 0
            for m in range(k,j): out.append((R[m][0],R[m][2],at+R[m][3],at+(R[m+1][3] if m+1<j else end)))
            at+=(end+2047)//2048*2048; k=j+1
        else: out.append((ident,ext,at,at+size)); at+=(size+2047)//2048*2048; k+=1
    return out
def script(b):
    q=4; T=[]
    while struct.unpack_from('>I',b,q)[0]: T.append(struct.unpack_from('>HH',b,q)); q+=4
    body=q+4; size=struct.unpack_from('>I',b,body)[0]; return body+4,size,T
if __name__=='__main__':
    M={}
    for n in(1,2):
        S=stages(n); idx={f:i for i,f in enumerate(films[str(n)])}
        for st,D in S.items():
            for ident,ext,a,z in files(D):
                if ext!=b'g': continue
                b=D[a:z]
                try: body,size,T=script(b)
                except struct.error: print('?',st,hex(ident)); continue
                if st=='s16a' and n==1: print(hex(ident),len(b),size,len(T),[(hex(i),o) for i,o in T[:4]])
                for m in re.finditer(b'\x50\x73\x06\x0a',b):
                    f=struct.unpack_from('>I',b,m.end())[0]
                    if f in idx:
                        pos=m.start()-body; own=[i for i,o in T if o<=pos]; M.setdefault(f'{n}.{idx[f]}',[]).append((st,ident,own[-1] if own and pos<size else 'main'))
        print(n,'missing',[i for i in range(len(films[str(n)])) if f'{n}.{i}' not in M])
    R={}
    for k in sorted(M,key=lambda s:tuple(map(int,s.split('.')))):
        u=[]; [u.append(x) for x in M[k] if x not in u]; R[k]=u; print(k,[(a,hex(i),hex(b) if b!='main' else b) for a,i,b in u][:5])
    json.dump(R,open('assets-local/derived/streams/film_procs.json','w'))
