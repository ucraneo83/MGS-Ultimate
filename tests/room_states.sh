# room_states.sh stage story ... : a state in each stage, for hd_rooms.py: jump there from the heliport state, let it load, keep it (no graphics)
# s01a: copy the heliport state itself to rs_s01a
export MSYS_NO_PATHCONV=1; R=/d/ClaudeCode/MGS-Ultimate; cd $R/builds/windows; W=/mnt/d/ClaudeCode/MGS-Ultimate
one(){ st=$1; sy=$2; rm -rf tests/rj_$st tests/rs_$st
 wsl -- python3 $W/tests/stage_jump.py /home/user/mgs/mgsone-recomp/scripts $W/builds/windows/tests/heliport $W/builds/windows/tests/rj_$st $st --story $sy >/dev/null
 timeout 90 MGS-Recomp/python/python.exe -X utf8 ../../tests/launch_check.py MGS-Recomp tests/rs_$st --load tests/rj_$st --save-at ${AT:-18000} --frames 1200 > tests/rs_$st.txt 2>&1
 echo "$st $sy: $(tail -1 tests/rs_$st.txt | cut -c1-150)"; rm -rf tests/rj_$st; }
while [ $# -gt 0 ]; do one $1 $2 & [ $# -gt 2 ] && one $3 $4 & [ $# -gt 4 ] && one $5 $6 & wait; shift 2; [ $# -gt 0 ] && shift 2; [ $# -gt 0 ] && shift 2; done
