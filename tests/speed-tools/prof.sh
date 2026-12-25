# prof.sh <state> <model|-> [options]: sample 12 s of my own test program, name the functions of the game thread
unset MSYS_NO_PATHCONV; s=/tmp/scratch; cd /d/ClaudeCode/MGS-Ultimate/builds/windows/tests; st=$1 m=$2; shift 2
(RT=mgs-runtime-new.exe bash $s/hdrun.sh w3 $m --load D:/ClaudeCode/MGS-Ultimate/builds/windows/tests/$st --frames 1800 --capture-every 0 --height 720 --as-played "$@" > /dev/null 2>&1) & sleep 14; pid=$(tasklist //FI "IMAGENAME eq mgs-runtime-new.exe" //FO CSV //NH | head -1 | cut -d'"' -f4); py -3 $(cygpath -w $s/sample.py) $pid 12 prof.json || exit 1; wait; grep -a Speed hd_w3/runtime.log
py -3 $(cygpath -w $s/exports.py) D:/ClaudeCode/MGS-Ultimate/builds/windows/tests/prof.json; MSYS_NO_PATHCONV=1 wsl -d Ubuntu -- bash /mnt$s/sym1.sh 2>/dev/null
