# aud2.sh <film> <stage> <story|-> <vblanks>: like aud1, but the switch starts the film
export MSYS_NO_PATHCONV=1 RT=mgs-runtime-au4.exe; s=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; W=/d/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd $W; id=$1; st=$2; case $id in 1.49|1.50|1.51|1.52) st=s07c;; esac; v=$3; fr=$4; n=c$id; d=${id%%.*}
grep -q "^pictures" films3/$n.txt 2>/dev/null && exit; w=warp.py; x=(); at=17440; [ $d = 2 ] && { w=warp2.py; x=(--disc2); at=7783; }; [ $v = - ] && a=() || a=(0x800b644a=$v)
wsl -d Ubuntu -- python3 /mnt$s/$w $st "${a[@]}" tag=r$n > /dev/null < /dev/null; sec=$(py -3 -c "import json;print(json.load(open('D:/ClaudeCode/MGS-Ultimate/assets-local/derived/streams/films.json'))['$d'][int('${id#*.}')])" | tr -d '\r'); mkdir -p natv_$n
bash $s/slot.sh; bash $s/hdrun.sh $n characters.mgshd --load $T/wp_r$n --frames $fr --env PS1_MGS_PLAY_FILM=$at:$sec${PROC:+:$PROC} --env PS1_MGS_HD_AUDIT=$T/aud_$n.txt --capture-every 1 --height 720 --env PS1_MGS_THUMBNAILS=$T/$n.rgb --env PS1_NATIVE_DISPLAY_DUMP_DIRECTORY=$T/natv_$n --env PS1_NATIVE_DISPLAY_DUMP_FROM=$at --env PS1_NATIVE_DISPLAY_DUMP_TO=99999 --env PS1_NATIVE_DISPLAY_DUMP_STEP=6 --env PS1_MGS_NATIVE_PICTURE=1 "${x[@]}" < /dev/null | cut -c1-90 > films3/$n.txt; echo "switch $st $v" >> films3/$n.txt
grep -a "\[Film\]\|\[Speed\]\|Bake" hd_$n/runtime.log | tr -d '\r' | head -60 >> films3/$n.txt; py -3 $(cygpath -w $s/gaps.py) aud_$n.txt >> films3/$n.txt 2>&1
wsl -d Ubuntu -- python3 /mnt$s/scan2.py $n >> films3/$n.txt 2>&1 < /dev/null
grep -q 'exit=0' films3/$n.txt || { [ -f hd_$n/runtime.log ] && cp hd_$n/runtime.log films3/$n.log; }
rm -rf $W/natv_$n $W/$n.rgb $W/hd_$n $W/aud_$n.txt $W/hd_$n.txt $W/wp_r$n
