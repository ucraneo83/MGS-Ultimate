# aud1.sh <name> <disc> <stage> <story> <vblanks>: one natural run, every picture small + the console's own every 6 ticks, then the check
export MSYS_NO_PATHCONV=1 RT=${RT:-mgs-runtime-aud.exe}; s=/tmp/scratch; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows/tests; mkdir -p films3 natv_$1; n=$1
NAME=$n bash $s/nat.sh $2 $3 $4 $5 audit.mgshd --capture-every 1 --height 720 --env PS1_MGS_THUMBNAILS=$T/$n.rgb --env PS1_NATIVE_DISPLAY_DUMP_DIRECTORY=$T/natv_$n --env PS1_NATIVE_DISPLAY_DUMP_FROM=17190 --env PS1_NATIVE_DISPLAY_DUMP_TO=99999 --env PS1_NATIVE_DISPLAY_DUMP_STEP=6 ${EXTRA:-} > films3/$n.txt
grep -a "\[Film\]\|\[Speed\]\|Bake" hd_$n/runtime.log | tr -d '\r' | head -12 >> films3/$n.txt; py -3 $(cygpath -w $s/gaps.py) aud_$n.txt >> films3/$n.txt 2>&1
wsl -d Ubuntu -- python3 /mnt$s/scan2.py $n >> films3/$n.txt 2>&1 < /dev/null
rm -rf /d/ClaudeCode/MGS-Ultimate/builds/windows/tests/natv_$n /d/ClaudeCode/MGS-Ultimate/builds/windows/tests/$n.rgb /d/ClaudeCode/MGS-Ultimate/builds/windows/tests/hd_$n /d/ClaudeCode/MGS-Ultimate/builds/windows/tests/aud_$n.txt /d/ClaudeCode/MGS-Ultimate/builds/windows/tests/hd_$n.txt
