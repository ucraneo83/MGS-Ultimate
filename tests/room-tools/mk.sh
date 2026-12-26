R=/mnt/d/ClaudeCode/MGS-Ultimate; P=$R/assets-local/derived
JOBS=${JOBS:-4} python3 $R/shared/asset-converter/hd_rooms.py make ~/mgs/mgsone-recomp/scripts $P/mgs1-cache "$(ls $R/assets-local/twin-snakes/disc1/*.iso | head -1)|$P/twin-snakes-disc2.iso" $R/builds/windows/tests ~/mgs/rooms "$@" 2>&1
