# camst.sh film vblank : a state in the middle of a film
export MSYS_NO_PATHCONV=1 RT=mgs-runtime-new.exe; S=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows; d2=; case $1 in n2_*) d2=--disc2;; esac
timeout 60 bash $S/hdrun.sh cam_$1_$2 characters.mgshd --load $T/wp_$1 $d2 --save-at $2 --fast >/dev/null 2>&1; ls tests/hd_cam_$1_$2/states | head -1
