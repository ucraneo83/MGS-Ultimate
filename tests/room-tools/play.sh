# play.sh <1|2> <stage:story> ... : jump into each stage at a spot and look at it; two at a time
export MSYS_NO_PATHCONV=1 RT=mgs-runtime-new.exe; S=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; W=/mnt/d/ClaudeCode/MGS-Ultimate; cd /d/ClaudeCode/MGS-Ultimate/builds/windows; k=$1; shift
r(){ st=${1%%:*}; sy=${1##*:}; n=v_$st$k; at=$(grep "^$st " $S/spots.txt | cut -d' ' -f$((k+1))); rm -rf tests/nd_$n tests/rj_$n; mkdir tests/nd_$n
wsl -- python3 $W/tests/stage_jump.py /home/user/mgs/mgsone-recomp/scripts $W/builds/windows/tests/heliport $W/builds/windows/tests/rj_$n $st --story $sy --at=$at >/dev/null
timeout 100 bash $S/hdrun.sh $n characters.mgshd --load $T/rj_$n --frames ${FR:-1100} --fast --capture-every ${CE:-100} --height 720 --env PS1_MGS_HD_ROOMS=D:/ClaudeCode/MGS-Ultimate/assets-local/derived/hd/${RM:-rooms.mgshd} --env PS1_NATIVE_DISPLAY_DUMP_DIRECTORY=$T/nd_$n --env PS1_NATIVE_DISPLAY_DUMP_FROM=1 --env PS1_NATIVE_DISPLAY_DUMP_TO=99999 --env PS1_NATIVE_DISPLAY_DUMP_STEP=6 --env PS1_MGS_NATIVE_PICTURE=1 $XE | cut -c1-60; rm -rf tests/rj_$n; }
while [ $# -gt 0 ]; do r $1 & [ $# -gt 1 ] && r $2 & wait; shift; [ $# -gt 0 ] && shift; done
