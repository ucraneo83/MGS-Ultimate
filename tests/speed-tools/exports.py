import ctypes as C,struct,json,sys,bisect,os
d=json.load(open(sys.argv[1])); E={}
def exports(path):
    b=open(path,'rb').read(); pe=struct.unpack_from('<I',b,60)[0]; n=struct.unpack_from('<H',b,pe+6)[0]; o=struct.unpack_from('<H',b,pe+20)[0]; rva=struct.unpack_from('<I',b,pe+24+112)[0]; S=[struct.unpack_from('<4I',b,pe+24+o+40*i+8) for i in range(n)]
    f=lambda r: next(p+r-v for vs,v,rs,p in S if v<=r<v+max(vs,rs)); x=f(rva); N,=struct.unpack_from('<I',b,x+24); A,Q,O=struct.unpack_from('<3I',b,x+28); A,Q,O=f(A),f(Q),f(O); L=[]
    for i in range(N):
        q=f(struct.unpack_from('<I',b,Q+4*i)[0]); L.append((struct.unpack_from('<I',b,A+4*struct.unpack_from('<H',b,O+2*i)[0])[0],b[q:b.index(b'\0',q)].decode()))
    return sorted(L)
for x,v in d['threads'].items():
    w={}
    for k,c in v.items():
        if '+' in k and k.split('+')[0].lower() in('ucrtbase.dll','ntdll.dll'):
            m,o=k.split('+'); 
            if m not in E: E[m]=exports('C:/Windows/System32/'+m)
            i=bisect.bisect([a for a,_ in E[m]],int(o,16))-1; k='sys.'+m.split('.')[0]+':'+(E[m][i][1] if i>=0 else '?')
        elif '+' in k: k=k.split('+')[0]
        w[k]=w.get(k,0)+c
    d['threads'][x]=w
json.dump(d,open(sys.argv[1],'w'))
