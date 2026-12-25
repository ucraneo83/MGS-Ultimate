s=/tmp/scratch; W=/d/ClaudeCode/MGS-Ultimate/builds/windows/tests
while read k a b c d e; do # each lane takes the next one nobody has taken
  mkdir $W/films3/taken_$a 2>/dev/null || continue
  case $k in N) grep -q "^pictures" $W/films3/$a.txt 2>/dev/null || bash $s/aud1.sh $a $b $c $d $e < /dev/null;; S) bash $s/aud2.sh $a $b $c $d < /dev/null;; T) bash $s/aud3t.sh $a $b $c $d < /dev/null;; esac
done < $s/q2.txt; echo "lane $1 done"
