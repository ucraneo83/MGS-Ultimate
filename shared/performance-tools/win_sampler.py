"""Sampling profiler for one Windows process we started: which functions the busiest threads are in.

    py -3 win_sampler.py <process name> <symbols.txt from llvm-nm -nC> [seconds] [delay]

Standard library only. Each thread is paused for microseconds per sample. It reads the leaf function,
and the nearest callers it can find by scanning the stack for return addresses inside the program.
"""
import bisect
import collections
import ctypes as C
import ctypes.wintypes as W
import sys
import time

k = C.WinDLL('kernel32', use_last_error=True)
for f, r, a in (('CreateToolhelp32Snapshot', W.HANDLE, [W.DWORD, W.DWORD]), ('OpenThread', W.HANDLE, [W.DWORD, W.BOOL, W.DWORD]),
                ('OpenProcess', W.HANDLE, [W.DWORD, W.BOOL, W.DWORD]), ('SuspendThread', W.DWORD, [W.HANDLE]),
                ('ResumeThread', W.DWORD, [W.HANDLE]), ('GetThreadContext', W.BOOL, [W.HANDLE, C.c_void_p]),
                ('GetThreadTimes', W.BOOL, [W.HANDLE] + [C.POINTER(W.FILETIME)] * 4),
                ('ReadProcessMemory', W.BOOL, [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)])):
    getattr(k, f).restype, getattr(k, f).argtypes = r, a


class PE32(C.Structure):
    _fields_ = [('dwSize', W.DWORD), ('cntUsage', W.DWORD), ('pid', W.DWORD), ('heap', C.c_size_t), ('mod', W.DWORD),
                ('threads', W.DWORD), ('ppid', W.DWORD), ('pri', W.LONG), ('flags', W.DWORD), ('exe', C.c_char * 260)]


class TE32(C.Structure):
    _fields_ = [('dwSize', W.DWORD), ('cntUsage', W.DWORD), ('tid', W.DWORD), ('pid', W.DWORD), ('base', W.LONG),
                ('delta', W.LONG), ('flags', W.DWORD)]


class ME32(C.Structure):
    _fields_ = [('dwSize', W.DWORD), ('mid', W.DWORD), ('pid', W.DWORD), ('g', W.DWORD), ('p', W.DWORD), ('base', C.c_void_p),
                ('size', W.DWORD), ('h', W.HMODULE), ('name', C.c_char * 256), ('path', C.c_char * 260)]


def walk(flags, pid, kind, first, nxt):
    s = k.CreateToolhelp32Snapshot(flags, pid)
    e = kind(); e.dwSize = C.sizeof(kind)
    ok = getattr(k, first)(W.HANDLE(s), C.byref(e))
    while ok:
        yield kind.from_buffer_copy(e)
        ok = getattr(k, nxt)(W.HANDLE(s), C.byref(e))
    k.CloseHandle(W.HANDLE(s))


def cpu(h):
    t = [W.FILETIME() for _ in range(4)]
    k.GetThreadTimes(h, *[C.byref(x) for x in t])
    return sum((x.dwHighDateTime << 32 | x.dwLowDateTime) for x in t[2:]) / 1e7


def main():
    name, table = sys.argv[1].encode().lower(), sys.argv[2]
    seconds = float(sys.argv[3]) if len(sys.argv) > 3 else 8
    time.sleep(float(sys.argv[4]) if len(sys.argv) > 4 else 0)
    pid = next(p.pid for p in walk(2, 0, PE32, 'Process32First', 'Process32Next') if p.exe.lower() == name)
    mods = [(m.base, m.size, m.name.decode(errors='replace')) for m in walk(0x18, pid, ME32, 'Module32First', 'Module32Next')]
    base, size = next((b, s) for b, s, n in mods if n.lower().encode() == name)
    addr, sym = [], []
    for line in open(table, encoding='utf-8', errors='replace'):
        p = line.rstrip('\n').split(' ', 2)
        if len(p) == 3 and p[1] in 'tT':
            addr.append(int(p[0], 16)); sym.append(p[2])
    link = 0x140000000

    def where(ip):
        if base <= ip < base + size:
            i = bisect.bisect_right(addr, ip - base + link) - 1
            return sym[i][:150] if i >= 0 else '?'
        for b, s, n in mods:
            if b <= ip < b + s:
                return '[' + n + ']'
        return '[other]'
    proc = k.OpenProcess(0x0410, False, pid)
    th = {t.tid: k.OpenThread(0x004A, False, t.tid) for t in walk(4, 0, TE32, 'Thread32First', 'Thread32Next') if t.pid == pid}
    start = {t: cpu(h) for t, h in th.items()}
    time.sleep(1)
    busy = sorted(th, key=lambda t: start[t] - cpu(th[t]))[:4]
    raw = C.create_string_buffer(1232 + 16)
    ctx = (C.addressof(raw) + 15) & ~15
    stack = (C.c_uint64 * 600)()
    pair = collections.defaultdict(collections.Counter)
    leaf, incl, total = collections.defaultdict(collections.Counter), collections.defaultdict(collections.Counter), collections.Counter()
    c0, t0 = {t: cpu(th[t]) for t in busy}, time.perf_counter()
    while time.perf_counter() - t0 < seconds:
        for t in busy:
            C.cast(ctx + 0x30, C.POINTER(W.DWORD))[0] = 0x100003
            if k.SuspendThread(th[t]) == 0xFFFFFFFF:
                continue
            ok = k.GetThreadContext(th[t], ctx)
            ip = C.cast(ctx + 0xF8, C.POINTER(C.c_uint64))[0]
            sp = C.cast(ctx + 0x98, C.POINTER(C.c_uint64))[0]
            n = C.c_size_t()
            k.ReadProcessMemory(proc, sp, stack, C.sizeof(stack), C.byref(n))
            k.ResumeThread(th[t])
            if not ok:
                continue
            total[t] += 1
            leaf[t][where(ip)] += 1
            near = [where(v) for v in stack[:n.value // 8] if base <= v < base + size][:2]
            pair[t][' <- '.join([where(ip)[:70]] + [s[:70] for s in near])] += 1
            seen = {where(ip)} | {where(v) for v in stack[:n.value // 8] if base <= v < base + size}
            incl[t].update(seen)
        time.sleep(0.004)
    dt = time.perf_counter() - t0
    for t in busy:
        used = (cpu(th[t]) - c0[t]) / dt
        if used < 0.03:
            continue
        print(f'\n== thread {t}: {used:.0%} of a core, {total[t]} samples')
        print('  leaf');  [print(f'   {n / total[t]:6.1%}  {s}') for s, n in leaf[t].most_common(16)]
        print('  leaf with nearest return addresses'); [print(f'   {n / total[t]:6.1%}  {s}') for s, n in pair[t].most_common(45)]
        print('  on stack'); [print(f'   {n / total[t]:6.1%}  {s}') for s, n in incl[t].most_common(22)]


main()
