# audall.sh <lane> <lanes>
s=/tmp/scratch; i=0; while read n d st v fr; do i=$((i+1)); [ $((i%$2)) = $1 ] || continue; f=/d/ClaudeCode/MGS-Ultimate/builds/windows/tests/films3/$n.txt; grep -q "^pictures" $f 2>/dev/null && continue; bash $s/aud1.sh $n $d $st $v $fr < /dev/null; done < $s/runs.txt; echo "lane $1 done"
