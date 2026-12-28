# Audit of all films, every picture

Working scripts of 2026-12-24/25, with the paths of this computer in them. They need the test switches of patch 0013
(`PS1_MGS_THUMBNAILS`, `PS1_MGS_HD_AUDIT`, `PS1_MGS_PLAY_FILM`), a runtime `mgs-runtime-aud.exe` beside the installed one and a model file `audit.mgshd`.

1. `scout.py` reads from the stage scripts which story values matter, `scout.sh <lane> <lanes>` tries them: which film does the game start by itself?
   A film entered at a wrong story value shows people who are long gone, wrong light, or nothing.
2. `plan2.py` writes `runs.txt` (name, disc, stage, story value, length). `rest.txt`: films which the switch has to start (`aud2.sh`).
3. `lane2.sh <lane>` works through `q2.txt`, two lanes side by side. N: natural start (`aud1.sh`), S: by the switch (`aud2.sh`), T: from a saved state
   (`aud3t.sh`, states by `mkstate.sh`) for the ends of long chains. `slot.sh` keeps it at two games at once; `PRIO=1` goes first.
4. `scan2.py` lists flashes of single pictures and places unlike the console's own picture, and makes sheets of pictures. `res.py` shows what is new and
   says when a film **did not play**; `cover.py` which films were seen to their end. Then look at the sheets.
5. A finding: `cmp.sh` (or `fromst.sh` from a saved state) and `both.py` put our picture and the console's of the same tick below each other. Half speed
   (`PS1_VBLANK_PERIOD_US=33333`) keeps a busy PC from dropping pictures. `spikes.py`: does the console flash as well?

True starting points found by reading the scripts (`conditions.py`; story counter 0x800b644a):

| films | stage | story | besides |
|---|---|---|---|
| 1.50, 1.51, 1.52 | s07c | 112 | room part 0x9987 at 0x800b6c4e, 0x800b751e, 0x800ba07c (else all is black) |
| 1.49 (other clothes) | s07c | 112 | the same, and bit 4 of 0x800b67ef |
| 1.13, 1.14, 1.15 | **s03d** | 22 | in s03a the game never starts them |
| 1.16, 1.17 | s03d | 60 | by the switch; at 22 the game starts 1.13 over them |
| 1.68 | s03c | 165 | by the switch |
| 1.76 | s11h | 190 | by the switch |
| 1.28 | s04c | 49 | |
| 2.18 | s17a | 254 | |
| 2.18, 2.19, 2.20, 2.21 | s17a | 252 | 0x800b67e5 = 1; with 0 the script ends in the developers' menu and the game stops |
| 2.32 / 2.33 | s20a | 286 | bit 3 of 0x800b649c: 0 / 1 (which ending) |
| 2.34 / 2.36 | s20a | 290 | the same |
| 2.35 / 2.37 | ending | 292 | the same |
| 2.38 / 2.39 | ending | 293 | the same |

`filmcuts.py <film>` reads the camera's cuts from the film data itself, `ev1.py <film> <from> <to>` its effects, `events.py` for how long each kind is
listed. `lum.py` and `veil.py` compare brightness and the darkest colours with the console's. The graphics programs come from
`builds/windows/tests/shaders-new`: copy the new `.spv` files there after every shader change. `PS1_MGS_FILM_STALL=<film picture>:<ms>` forces a stall.

`--save-at` runs unpaced and comes to another place of the film: give it `PS1_VBLANK_PERIOD_US=16683`.

Added 2026-12-28, for faults the owner saw which the flash list missed:
`flick4.py <run> <sheet>` finds small places that jump back and forth in our pictures while the console's stay calm there (two surfaces fighting, a part switching on and off); it needs a run with full pictures and the console's
(`--capture-every 2`, `PS1_NATIVE_DISPLAY_DUMP_STEP=2`, at half speed `PS1_VBLANK_PERIOD_US=33333`, or the runner's time limit cuts it off). `side.py <sheet> <ticks> <run>...` puts runs and the console side by side at chosen ticks,
`seq.py` every picture of a stretch, `contact.py` an overview, `tint.py` how red each picture is (the siren at the dock's lift pulses in the original too). `scan2.py` now shows the console's picture beside every flash.
The tour of the dock (`rs_s00a`) must begin after the Codec call: `WAIT=4600`, or it finds Snake's place too early and he stays on the landing; look at the sheet whether he moves.
Pictures at 1440 lines fill the disk within minutes (3 GB a run): 720 lines, few pictures, and delete them after reading.
Run one game window at a time when Windows has less than 1 GB free: two waiting runs can start in the same second.

