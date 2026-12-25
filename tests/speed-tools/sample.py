# sample.py <pid> <seconds> <out>: where the threads of one of my own test programs spend their time
import ctypes as C,ctypes.wintypes as W,sys,time,json,collections
k=C.WinDLL('kernel32',use_last_error=True); pid=int(sys.argv[1]); secs=float(sys.argv[2])
class TE(C.Structure): _fields_=[('dwSize',W.DWORD),('cntUsage',W.DWORD),('tid',W.DWORD),('pid',W.DWORD),('b',W.LONG),('d',W.LONG),('f',W.DWORD)]
class ME(C.Structure): _fields_=[('dwSize',W.DWORD),('mid',W.DWORD),('pid',W.DWORD),('g',W.DWORD),('p',W.DWORD),('base',C.c_void_p),('size',W.DWORD),('h',W.HMODULE),('name',C.c_char*256),('path',C.c_char*260)]
k.CreateToolhelp32Snapshot.restype=W.HANDLE; k.OpenThread.restype=W.HANDLE
s=k.CreateToolhelp32Snapshot(4,0); t=TE(); t.dwSize=C.sizeof(t); T=[]; ok=k.Thread32First(W.HANDLE(s),C.byref(t))
while ok:
    if t.pid==pid: T.append(t.tid)
    ok=k.Thread32Next(W.HANDLE(s),C.byref(t))
s=k.CreateToolhelp32Snapshot(0x18,pid); m=ME(); m.dwSize=C.sizeof(m); M=[]; ok=k.Module32First(W.HANDLE(s),C.byref(m))
while ok: M.append((m.base,m.size,m.name.decode())); ok=k.Module32Next(W.HANDLE(s),C.byref(m))
buf=C.create_string_buffer(1232+16); a=(C.addressof(buf)+15)&~15; H=[(x,W.HANDLE(k.OpenThread(0x4A,False,x))) for x in T]; R=collections.Counter(); end=time.time()+secs; n=0
while time.time()<end:
    for x,h in H:
        if k.SuspendThread(h)==0xFFFFFFFF: continue
        C.memset(a,0,1232); C.c_uint32.from_address(a+0x30).value=0x100001; g=k.GetThreadContext(h,C.c_void_p(a)); ip=C.c_uint64.from_address(a+0xF8).value; k.ResumeThread(h)
        if g: R[(x,ip)]+=1
    n+=1; time.sleep(.001)
main=[b for b in M if b[2].lower().startswith('mgs-runtime')][0]; out=collections.defaultdict(collections.Counter)
for (x,ip),c in R.items():
    mod=next((b for b in M if b[0]<=ip<b[0]+b[1]),(0,0,'?')); out[x][f'{ip-main[0]:x}' if mod==main else mod[2]+'+'+format(ip-mod[0],'x')]+=c
json.dump({'n':n,'threads':{str(x):dict(v) for x,v in out.items()}},open(sys.argv[3],'w')); print(n,'samples,',len(H),'threads')
