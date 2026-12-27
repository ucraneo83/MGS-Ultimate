import sys,re,struct; sys.path.insert(0,(__import__('os').environ['MGS_TOOLS']+'')); from cond import *
S=stages(2); inv={v:k for k,v in ((f'2.{i}',s) for i,s in enumerate(F['2']))}
for st in('s20a','ending'):
    for ident,ext,a,z in files(S[st]):
        if ext!=b'g': continue
        b=S[st][a:z]; q,T,end=procs(b); print(st,len(b),'procs',[(hex(i),o) for i,o in T][:12],'main from',hex(end))
        for m in re.finditer(b'\x50\x73\x06\x0a',b):
            k=inv.get(struct.unpack_from('>I',b,m.start()+4)[0]); 
            if k: print('  film',k,'at',hex(m.start()),'main' if m.start()>=end else 'proc')
        for m in re.finditer(rb'\x0d\x86',b):  # if
            p=m.start()+2; print('  if at',hex(m.start()),b[p:p+b[p+1]+1].hex(' '))
print('=====')
for st in('s20a','ending'):
    b=next(S[st][a:z] for i,ext,a,z in files(S[st]) if ext==b'g'); print(st,[(hex(m.start()),int.from_bytes(m.group(1),'big'),m.group(2).hex()) for m in re.finditer(rb'\x30.\x11\x00\x00\x0a\x01(..)\x31(.)\x31',b,re.S)])
