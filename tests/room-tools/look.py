# look.py <out.png> <stage> x,y,z,distance,turn,up ... : a place in the original (left) and new room (right), without the game
import sys,os,numpy as np; R='/mnt/d/ClaudeCode/MGS-Ultimate/'; sys.path[:0]=[R+'shared/model-validator',R+'shared/asset-converter']; import room_view as rv; from pathlib import Path; from PIL import Image,ImageDraw
exec(open(R+'tests/room-tools/rooms2.py').read().split('def tile_rooms')[0])
new,old=both_rooms(sys.argv[2]); W,H=760,430; P=sys.argv[3:]; O=Image.new('RGB',(W*2,H*len(P))); d=ImageDraw.Draw(O)
for i,s in enumerate(P):
    x,y,z,r,a,u=map(float,s.split(',')); t=np.array([x,y,z]); a=np.radians(a); u=np.radians(u); e=t+r*np.array([np.sin(a)*np.cos(u),np.sin(u),-np.cos(a)*np.cos(u)])
    for j,(room,c) in enumerate(((old,1),(new,-1))):
        g=np.clip(rv.shot(room,e,t,(W-4,H-4),c).astype(float)*2.2,0,255).astype(np.uint8); O.paste(Image.fromarray(g),(j*W,i*H))
    d.text((4,i*H+4),s,fill=(255,255,0))
O.save(sys.argv[1])
