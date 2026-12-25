cd ~/mgs/mgsone-recomp; X=.local/windows-sdk/toolchain/llvm-mingw-20261006-ucrt-ubuntu-22.04-x86_64/bin/llvm-nm; $X -C --defined-only build-windows/ps1Runtime/ps1Runtime.exe | grep -i " t " | sort > ~/mgs/syms.txt; wc -l ~/mgs/syms.txt
python3 - <<'P'
import json,bisect,os
S=[(int(l.split(None,2)[0],16),l.split(None,2)[2].strip()) for l in open(os.path.expanduser('~/mgs/syms.txt'))]; base=0x140000000; A=[a for a,_ in S]; d=json.load(open('/mnt/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/prof.json'))
for x,v in sorted(d['threads'].items(),key=lambda a:-sum(c for k,c in a[1].items() if '.' not in k))[:2]:
    F={}
    for k,c in v.items():
        n=k if '.' in k else S[bisect.bisect(A,base+int(k,16))-1][1]; F[n]=F.get(n,0)+c
    t=sum(v.values()); idle=sum(c for n,c in F.items() if n.startswith('sys.') and any(w in n for w in('Wait','Delay','Yield','Alert'))); print('thread',x,'busy %.0f%%'%(100-100*idle/t))
    for n,c in sorted(F.items(),key=lambda a:-a[1])[:26]: print(f'  {100*c/t:5.1f}%  {n[:150]}')
P
