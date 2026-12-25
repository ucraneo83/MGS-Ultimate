# nat.sh <disc> <stage> <story> <vblanks> <model|-> [opts]: let the game start its film by itself; NAME= RT=
export MSYS_NO_PATHCONV=1 s=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows/tests
d=$1 st=$2 v=$3 fr=$4 m=$5; shift 5; n=${NAME:-n${d}_${st}_$v}; w=warp.py; x=(); [ $d = 2 ] && { w=warp2.py; x=(--disc2); }
[ -d wp_n${d}_${st}_$v ] || wsl -d Ubuntu -- python3 /mnt$s/$w $st 0x800b644a=$v tag=n${d}_${st}_$v > /dev/null < /dev/null
bash $s/slot.sh; rm -f aud_$n.txt aud_$n.txt.inexact; RT=${RT:-mgs-runtime-new.exe} bash $s/hdrun.sh $n $m --load $T/wp_n${d}_${st}_$v --frames $fr --env PS1_MGS_HD_AUDIT=$T/aud_$n.txt "${x[@]}" "$@" < /dev/null | cut -c1-90
