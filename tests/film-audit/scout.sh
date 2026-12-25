# scout.sh <lane> <lanes>: which films start by themselves (short, fast runs)
export MSYS_NO_PATHCONV=1 RT=mgs-runtime-aud.exe; s=/tmp/scratch; M=/mnt$s; T=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests; cd /d/ClaudeCode/MGS-Ultimate/builds/windows/tests; mkdir -p scout; i=0
while read d st v; do i=$((i+1)); [ $((i%$2)) = $1 ] || continue; k=${d}_${st}_$v; grep -q exit= scout/$k.txt 2>/dev/null && continue
 w=warp.py; x=(); [ $d = 2 ] && { w=warp2.py; x=(--disc2); }
 wsl -d Ubuntu -- python3 $M/$w $st 0x800b644a=$v tag=q$k > /dev/null < /dev/null
 bash $s/hdrun.sh q$k - --load $T/wp_q$k --frames 700 --capture-every 0 --fast --height 720 --env PS1_MGS_HD_AUDIT=$T/aud_q$k.txt "${x[@]}" < /dev/null | cut -c1-60 > scout/$k.txt
 grep -a "\[Film\] cast" hd_q$k/runtime.log | tr -d '\r' >> scout/$k.txt; rm -rf hd_q$k wp_q$k aud_q$k.txt hd_q$k.txt; done < $s/scout.txt; echo "lane $1 done"
