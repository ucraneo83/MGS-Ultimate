# waits until fewer than 2 of my test games run; a lock keeps two waiters apart (older than a minute: left behind); PRIO=1 goes first
[ "$PRIO" = 1 ] && touch /tmp/mgs-prio-$$; P=$$
while :; do
  [ -n "$(find /tmp/mgs-slot -maxdepth 0 -mmin +1 2>/dev/null)" ] && rmdir /tmp/mgs-slot 2>/dev/null
  if [ "$PRIO" = 1 ] || ! ls /tmp/mgs-prio-* > /dev/null 2>&1; then
    if [ "$(tasklist | grep '^mgs-runtime-' | grep -vc 'runtime-lig')" -lt 2 ] && mkdir /tmp/mgs-slot 2>/dev/null; then break; fi
  fi; sleep 3
done; (sleep 8; rm -f /tmp/mgs-prio-$P; rmdir /tmp/mgs-slot) > /dev/null 2>&1 &
