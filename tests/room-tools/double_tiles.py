# per tile
import sys,pickle,pathlib; av=sys.argv[1:]; sys.argv=['x']; src=open('/mnt/d/ClaudeCode/MGS-Ultimate/tests/room-tools/double.py').read().split("if __name__")[0].replace("'/home/user/mgs/rooms'","'/home/user/mgs/t/one'"); exec(src)
D=pathlib.Path('/home/user/mgs/t/one'); D.mkdir(parents=True,exist_ok=True)
for st in av:
    c,p=pickle.loads(open(f'/home/user/mgs/rooms/{st}.pkl','rb').read())
    for q in c: (D/f'{st}_{q[0]}.pkl').write_bytes(pickle.dumps(([q],p))); print(*go(f'{st}_{q[0]}'))
