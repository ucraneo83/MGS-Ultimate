# one.sh <N|T|S> <name> <disc> <state|stage> <story|-> <frames> : one film, checked, its pictures deleted
export MSYS_NO_PATHCONV=1 RT=mgs-runtime-new.exe; S=$MGS_TOOLS; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; W=/d/ClaudeCode/MGS-Ultimate/builds/windows/tests; [ -e $S/stop_films ] && exit
k=$1 n=v_$2_L d=$3 st=$4 v=$5 fr=$6; x=(); e=(); min=0; at=17440; [ $d = 2 ] && { x=(--disc2); at=7783; }
case $k in
N) l=wp_$st; [ $d = 2 ] && min=14300 || min=23900;;
T) l=st_$st;;
S) w=warp.py; [ $d = 2 ] && w=warp2.py; a=(); [ "$v" != - ] && a=(0x800b644a=$v); l=wp_L$2; wsl -- python3 /mnt$S/$w $st "${a[@]}" tag=L$2 >/dev/null </dev/null
   sec=$(py -3 -c "import json;print(json.load(open('D:/ClaudeCode/MGS-Ultimate/assets-local/derived/streams/films.json'))['$d'][int('${2#*.}')])" | tr -d '\r'); e=(--env PS1_MGS_PLAY_FILM=$at:$sec);;
esac
cd $W/..; mkdir -p tests/nd_$n
timeout $((fr/90+60)) bash $S/hdrun.sh $n ${CAST:-characters.mgshd} --load $T/$l "${x[@]}" --frames $fr --fast --capture-every 60 --height 720 "${e[@]}" --env PS1_MGS_HD_ROOMS=D:/ClaudeCode/MGS-Ultimate/assets-local/derived/hd/${RMS:-rooms.mgshd} --env PS1_NATIVE_DISPLAY_DUMP_DIRECTORY=$T/nd_$n --env PS1_NATIVE_DISPLAY_DUMP_FROM=1 --env PS1_NATIVE_DISPLAY_DUMP_TO=999999 --env PS1_NATIVE_DISPLAY_DUMP_STEP=12 --env PS1_MGS_NATIVE_PICTURE=1 </dev/null >/dev/null 2>&1
f=$(grep -ac "\[Film\]" tests/hd_$n/runtime.log 2>/dev/null)
for t in 1 2 3 4; do o=$(wsl -- env MIN=$min python3 /mnt$S/keepodd.py $n </dev/null 2>/dev/null); [ -n "$o" ] && break; sleep 15; done; echo "$(date +%T) $k $2 films:$f ${o:-CHECK FAILED}"
rm -rf "$W/nd_$n" "$W/hd_$n/gpu"; [ $k = S ] && rm -rf "$W/wp_L$2"
