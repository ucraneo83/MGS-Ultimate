# aud3t.sh <name> <disc> <state> <frames>: like aud1, from a saved state
s=/tmp/scratch; W=/d/ClaudeCode/MGS-Ultimate/builds/windows/tests; n=$1; grep -q "^pictures" $W/films3/$n.txt 2>/dev/null && exit
until [ -f $W/st_$3/states/quick_slot_0.ps1s ]; do sleep 5; done; sleep 3
export RT=mgs-runtime-au4.exe; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; export MSYS_NO_PATHCONV=1; cd $W; x=(); [ $2 = 2 ] && x=(--disc2); mkdir -p natv_$n; bash $s/slot.sh
bash $s/hdrun.sh $n characters.mgshd --load $T/st_$3 --frames $4 "${x[@]}" --capture-every 1 --height 720 --env PS1_MGS_THUMBNAILS=$T/$n.rgb --env PS1_NATIVE_DISPLAY_DUMP_DIRECTORY=$T/natv_$n --env PS1_NATIVE_DISPLAY_DUMP_FROM=5000 --env PS1_NATIVE_DISPLAY_DUMP_TO=999999 --env PS1_NATIVE_DISPLAY_DUMP_STEP=6 --env PS1_MGS_NATIVE_PICTURE=1 < /dev/null | cut -c1-90 > films3/$n.txt
grep -a "\[Film\]\|\[Speed\]" hd_$n/runtime.log | tr -d '\r' | head -60 >> films3/$n.txt; wsl -d Ubuntu -- python3 /mnt$s/scan2.py $n >> films3/$n.txt 2>&1 < /dev/null
grep -q 'exit=0' films3/$n.txt || { [ -f hd_$n/runtime.log ] && cp hd_$n/runtime.log films3/$n.log; }
rm -rf $W/natv_$n $W/$n.rgb $W/hd_$n $W/hd_$n.txt
