# mkstate.sh <name> <disc> <stage> <story label> <save at>: a state in the middle of a film chain, really paced, without graphics
s=$MGS_TOOLS; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows; x=(); w=warp.py; [ $2 = 2 ] && { x=(--disc2); w=warp2.py; }
[ -d tests/wp_n$2_$3_$4 ] || MSYS_NO_PATHCONV=1 wsl -d Ubuntu -- python3 /mnt$s/$w $3 0x800b644a=$4 tag=n$2_$3_$4 > /dev/null < /dev/null
[ -f tests/st_$1/states/quick_slot_0.ps1s ] || MGS-Recomp/python/python.exe -X utf8 ../../tests/launch_check.py MGS-Recomp tests/st_$1 --runtime MGS-Recomp/bin/mgs-runtime-lig.exe "${x[@]}" --load $T/wp_n$2_$3_$4 --frames 25000 --save-at $5 --env PS1_VBLANK_PERIOD_US=16683 > tests/st_$1.txt 2>&1 < /dev/null; echo "$1: $(tail -1 tests/st_$1.txt | cut -c1-60)"
