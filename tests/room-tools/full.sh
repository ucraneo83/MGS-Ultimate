# full.sh <frames> <every> film... : run films two at a time to their end, keep only the suspicious moments; stops when the file stop_films exists
cd $MGS_TOOLS; export FR=$1 CE=$2 TAG=_x; shift 2; T=/d/ClaudeCode/MGS-Ultimate/builds/windows/tests
sed "s/timeout 110/timeout \${TMO:-110}/; s/DUMP_STEP=6/DUMP_STEP=12/" film2.sh > film3.sh
while [ $# -gt 0 ]; do [ -e stop_films ] && { echo stopped at $1; break; }
  TMO=170 bash film3.sh $1 $2 >/dev/null 2>&1
  for f in $1 $2; do MSYS_NO_PATHCONV=1 wsl -- python3 $MGS_TOOLS_WSL/keepodd.py v_f_${f}_x </dev/null; rm -rf "$T/hd_v_f_${f}_x/gpu" "$T/nd_v_f_${f}_x"; done; date +%T; shift; [ $# -gt 0 ] && shift; done
