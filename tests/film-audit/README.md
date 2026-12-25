# Audit of all films, every picture

Working scripts of 2026-12-24/25, with the paths of this computer in them. They need the test switches of patch 0013
(`PS1_MGS_THUMBNAILS`, `PS1_MGS_HD_AUDIT`, `PS1_MGS_PLAY_FILM`), a runtime `mgs-runtime-aud.exe` beside the installed one and a model file `audit.mgshd`.

1. `scout.py` reads from the stage scripts which story values matter, `scout.sh <lane> <lanes>` tries them: which film does the game start by itself?
   A film entered at a wrong story value shows people who are long gone, and wrong light.
2. `plan2.py` writes `runs.txt` (name, disc, stage, story value, length): 59 runs for 81 films. `rest.txt`: 35 films which the switch has to start.
3. `audall.sh <lane> <lanes>` plays them (`aud1.sh`; the rest one by one with `aud2.sh`). Not more than three at once.
4. `scan2.py` lists flashes of single pictures and places unlike the console's own picture (likeness of the brightness, below 0.5 for two
   samples or more), and makes sheets of pictures. `res.sh` shows what is new; then look at the sheets.

State 2026-12-25: 40 of the 59 runs done and looked at, none of `rest.txt`.
