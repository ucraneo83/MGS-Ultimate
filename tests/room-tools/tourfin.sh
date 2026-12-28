# tourfin.sh : the last round, room by room, once the final file is there: tour with cameras, then the blocked views by calculation
S=$MGS_TOOLS; cd $S; export RT=${RT:-mgs-runtime-73.exe} SH=${SH:-shaders-71} RM=rooms-g; sed 's#rooms-w#rooms-x#; s#rooms-d#rooms-g#g' jd.sh > jg.sh
for s in "$@"; do for i in $(seq 500); do grep -qE "^$s .*stand out" allx.log && break; sleep 5; done; sleep 1
 MSYS_NO_PATHCONV=1 wsl -- bash $MGS_TOOLS_WSL/jg.sh $s >/dev/null; bash idle.sh; F=; [ $s = s00a ] && F=dock; if [ -n "$F" ]; then FROM=$F bash tour.sh $s 70 | tail -1; else bash tour.sh $s 70 | tail -1; fi
 MSYS_NO_PATHCONV=1 wsl -- bash -c "cd /mnt$S; RD=rooms-x timeout 200 python3 eyes.py $s pose_to_$s.txt" | cut -c1-200; done; echo all done
