# room.sh <name> <state folder>: one room, and a file for tests with it behind the people
R=/mnt/d/ClaudeCode/MGS-Ultimate; P=$R/assets-local/derived; S=$MGS_TOOLS_WSL
time python3 $R/shared/asset-converter/hd_rooms.py ~/mgs/mgsone-recomp/scripts $P/mgs1-cache "$(ls $R/assets-local/twin-snakes/disc1/*.iso | head -1)|$P/twin-snakes-disc2.iso" $R/builds/windows/tests/$2/states/quick_slot_0.ps1s $P/hd/room-$1.bin $1 || exit 1
python3 - $P/hd $1 <<'P'
import sys,struct
d,n=sys.argv[1:]; b=bytearray(open(d+'/characters.mgshd','rb').read()); r=open(d+f'/room-{n}.bin','rb').read(); c=struct.unpack_from('<I',b,8)[0]
struct.pack_into('<I',b,8,c+1); open(d+f'/test-room.mgshd','wb').write(bytes(b[:12])+r+bytes(b[12:])); print('bodies',c+1,'room',len(r))
P
