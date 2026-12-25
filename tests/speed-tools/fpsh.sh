# fpsh.sh <old|new> : the film after the call at normal speed, from tick 16250 on
s=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows/tests; o=$1; rm -f tl_$o.txt
if [ $o = cda ]; then RT=mgs-runtime-cda.exe bash $s/hdrun.sh w$o characters.mgshd --load $T/hindfilm --frames 1400 --capture-every 0 --height 720 --as-played --input $T/hindfilm/press.input --env PS1_TIMELINE=$T/tl_$o.txt >/dev/null 2>&1
elif [ $o = old ]; then RT=mgs-runtime.exe bash $s/hdinst.sh w$o characters.mgshd --load $T/hindfilm --frames 1400 --capture-every 0 --height 720 --as-played --input $T/hindfilm/press.input --env PS1_TIMELINE=$T/tl_$o.txt >/dev/null 2>&1
else RT=mgs-runtime-new.exe bash $s/hdrun.sh w$o characters.mgshd --load $T/hindfilm --frames 1400 --capture-every 0 --height 720 --as-played --input $T/hindfilm/press.input --env PS1_TIMELINE=$T/tl_$o.txt >/dev/null 2>&1; fi
py -3 -c "
import collections
E=[l.rstrip('\n').split('\t') for l in open('tl_$o.txt')]; t=[int(x[1]) for x in E if x[0]=='tick'][300:]; a,b=t[0],t[-1]; S=(b-a)/1e9; D=collections.defaultdict(list)
for n,s,e,_,v in E:
    if n[0]!='#' and a<=int(s) and int(e)<=b: D[n].append((int(s),(int(e)-int(s))/1e6))
g=[x[0] for x in D['g.DrawOTag']]; gaps=sorted((q-p)/1e6 for p,q in zip(g,g[1:])); m=sorted(x[1] for x in D['g.DrawOTag'])
print('$o: speed %.1f%%, pictures %.1f/s; DrawOTag median %.1f ms, 95%% %.1f ms; gaps over 50 ms: %d of %d, longest %.0f ms'%(100*(len(t)-1)/S/59.94,len(g)/S,m[len(m)//2],m[int(len(m)*.95)],sum(x>50 for x in gaps),len(gaps),gaps[-1]))"
