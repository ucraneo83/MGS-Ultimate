# fpsr.sh <state> <model> : speed of play with a model file
s=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows/tests; rm -f tl_r.txt
RT=mgs-runtime-new.exe bash $s/hdrun.sh wr $2 --load $T/$1 --frames 1100 --capture-every 0 --height 720 --as-played $XR --env PS1_TIMELINE=$T/tl_r.txt >/dev/null 2>&1
py -3 -c "
import collections
E=[l.rstrip('\n').split('\t') for l in open('tl_r.txt')]; t=[int(x[1]) for x in E if x[0]=='tick'][300:]; a,b=t[0],t[-1]; S=(b-a)/1e9; D=collections.defaultdict(list)
for n,s,e,_,v in E:
    if n[0]!='#' and a<=int(s) and int(e)<=b: D[n].append((int(e)-int(s))/1e6)
m=lambda n:sorted(D[n])[len(D[n])//2] if D[n] else 0
print('$2: pictures %.1f/s'%(len(D['g.DrawOTag'])/S),{n.split('.')[-1]:round(m(n),1) for n in ('g.prepareMeshReplay','g.DrawOTag','renderFrame','host.renderer.vulkan_replay_bake_us','host.renderer.vulkan_replay_prepare_upload_us')})"
