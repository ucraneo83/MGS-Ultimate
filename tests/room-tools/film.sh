# film.sh <state name without wp_> ... : films from their start with the new rooms, two at a time; then dark.py v_f_<name>
export MSYS_NO_PATHCONV=1 RT=mgs-runtime-new.exe; S=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows
r(){ n=v_f_$1; rm -rf tests/nd_$n; mkdir tests/nd_$n; d2=; case $1 in n2_*) d2=--disc2;; esac
timeout 110 bash $S/hdrun.sh $n characters.mgshd --load $T/wp_$1 $d2 --frames ${FR:-3000} --fast --capture-every ${CE:-100} --height 720 --env PS1_MGS_HD_ROOMS=D:/ClaudeCode/MGS-Ultimate/assets-local/derived/hd/rooms.mgshd --env PS1_NATIVE_DISPLAY_DUMP_DIRECTORY=$T/nd_$n --env PS1_NATIVE_DISPLAY_DUMP_FROM=1 --env PS1_NATIVE_DISPLAY_DUMP_TO=99999 --env PS1_NATIVE_DISPLAY_DUMP_STEP=6 --env PS1_MGS_NATIVE_PICTURE=1 | cut -c1-60; }
while [ $# -gt 0 ]; do r $1 & [ $# -gt 1 ] && r $2 & wait; shift; [ $# -gt 0 ] && shift; done
