# fps.sh <state> <exe> <model|->: new pictures a second and the game thread's time for one, at normal speed
s=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows/tests; e=(); case $2 in *old*) e=(--env PS1RECOMP_VULKAN_SHADER_DIR=$T/shaders-old);; esac
rm -f tlx.txt; RT=$2 bash $s/hdrun.sh w4 $3 ${FULL:+--env PS1_MGS_NATIVE_PICTURE=1} --load $T/$1 --frames 1200 --capture-every 0 --height 720 --as-played --env PS1_TIMELINE=$T/tlx.txt "${e[@]}" > /dev/null 2>&1
py -3 -c "
import collections
E=[l.rstrip('\n').split('\t') for l in open('tlx.txt')]; t=[int(x[1]) for x in E if x[0]=='tick'][300:]; a,b=t[0],t[-1]; S=(b-a)/1e9; D=collections.defaultdict(list)
for n,s,e,_,v in E:
    if n[0]!='#' and a<=int(s) and int(e)<=b: D[n].append((int(e)-int(s))/1e6)
f=lambda n:(len(D[n])/S, sum(D[n])/max(len(D[n]),1))
print('$1 $2 $3: speed %.1f%%, new pictures %.1f/s; per new picture: DrawOTag %.1f ms, prepare %.1f ms; renderFrame %.1f/s %.1f ms'%(100*(len(t)-1)/S/59.94,f('g.prepareMeshReplay')[0],f('g.DrawOTag')[1],f('g.prepareMeshReplay')[1],*f('renderFrame')))"
