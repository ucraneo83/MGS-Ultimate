import glob,re,json,os
D='D:/ClaudeCode/MGS-Ultimate/builds/windows/tests/films3/'; S=D+'seen.txt'; seen=set(open(S).read().split()); C=json.load(open('D:/ClaudeCode/MGS-Ultimate/assets-local/derived/streams/casts.json')); by={}
for k,v in C.items(): by.setdefault((k[0],v[1]),[]).append(k)
n=0
for p in sorted(glob.glob(D+'c*.txt'),key=lambda p:[int(x) for x in re.findall(r'(\d+)\.(\d+)\.txt',p)[0]]):
    t=open(p,errors='replace').read(); f=os.path.basename(p)
    if '\ncompared' not in t: continue
    n+=1
    if f in seen: continue
    open(S,'a').write(f+'\n'); g=lambda r:(re.findall(r,t) or ['?'])[0]
    cast=[h for h in re.findall(r'cast (\w+) of [1-9]',t)]; films=[x for h in cast for x in by.get((f[1],h),['?'])]; me=f[1:-4]
    print(f"== {f[:-4]} exit={g('exit=(\\S+)')} films {films} {'' if me in films or me not in C or C[me][2]==0 else '*** DID NOT PLAY ***'} flashes{g('flashes (.*)')[:170]}\n   compared {g('compared (.*)')[:230]}")
    print('   '+' | '.join(sorted(set(re.findall(r'\d+ unmapped \d+/\d+',t)))[:4]) if 'unmapped' in t else '',end='\n' if 'unmapped' in t else '')
print(n,'done')
