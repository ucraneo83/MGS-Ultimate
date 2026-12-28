# tryst.sh <stage> <story> ... : jump there, picture after loading; a state tz_<stage>_<story>
export MSYS_NO_PATHCONV=1; S=$MGS_TOOLS; R=/d/ClaudeCode/MGS-Ultimate; W=/mnt/d/ClaudeCode/MGS-Ultimate; st=$1; shift
for y in "$@"; do n=${st}_$y; bash $S/idle.sh; wsl -- python3 $W/tests/stage_jump.py $MGS_HOME/mgs/mgsone-recomp/scripts $W/builds/windows/tests/heliport $W/builds/windows/tests/tj_$n $st --story $y > /dev/null
 cd $R/builds/windows; timeout 60 MGS-Recomp/python/python.exe -X utf8 ../../tests/launch_check.py MGS-Recomp tests/tz_$n --runtime MGS-Recomp/bin/mgs-runtime-73.exe --load tests/tj_$n $D2 --save-at ${AT:-21000} --env PS1RECOMP_VULKAN_SHADER_DIR=D:/ClaudeCode/MGS-Ultimate/builds/windows/tests/shaders-71 --env PS1_VULKAN_REPLAY_READBACK_LATE=1 > tests/tz_$n.txt 2>&1
 echo "$n $(grep scanout tests/tz_$n.txt | tail -1 | grep -o '[0-9]*% not black') $(ls tests/tz_$n/states 2>/dev/null | head -1)"; done
