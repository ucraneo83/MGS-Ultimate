# every room group of Twin Snakes: its models with triangles and box; pictures' size without repeats
import sys,glob,pickle,hashlib,numpy as np; from multiprocessing import Pool
sys.path.insert(0,'/mnt/d/ClaudeCode/MGS-Ultimate/shared/asset-converter'); import tts_extract,tts_model
P=(glob.glob('/mnt/d/ClaudeCode/MGS-Ultimate/assets-local/twin-snakes/disc1/*.iso')[0],'/mnt/d/ClaudeCode/MGS-Ultimate/assets-local/derived/twin-snakes-disc2.iso')
def one(g):
    d=tts_extract.Discs(*P); f=d.group(g); out=[]; tex=0
    for i,b in sorted((i,b) for i,b in f.items() if i is not None):
        if i>>24==0x0A:
            try: m=tts_model.Model(b)
            except Exception as e: out.append((i,'ERR '+repr(e)[:40],0,0,None,0)); continue
            V=[np.array([[x['corners'][k]['p'] for k in t] for t in x['triangles']],np.int16) for x in m.groups if x['triangles']]
            if not V: continue
            V=np.concatenate(V); out.append((i,'',len(m.bones),len(V),V,m.archive))
        if i>>24==0x13: tex+=len(b)
    return g,out,tex
if __name__=='__main__':
    d=tts_extract.Discs(*P); G=['1:'+g for g in sorted(d.discs[0].table) if g[:4] in('area','demo') or g in('ending','r_open','n_title')]+['2:'+g for g in sorted(d.discs[1].table) if (g[:4] in('area','demo')) and g not in d.discs[0].table]
    with Pool(4) as p: R=p.map(one,G,1)
    pickle.dump(R,open(__import__('os').path.expanduser('~/mgs/tts_rooms.pkl'),'wb'))
    for g,o,t in R: print(g,f'{t/1e6:.1f}MB',' '.join(f'{i:08X}:{e or n}:{b}b'+(f"[{V.reshape(-1,3).min(0).tolist()}{V.reshape(-1,3).max(0).tolist()}]" if n>1500 else '') for i,e,b,n,V,a in o if n>1500 or e))
