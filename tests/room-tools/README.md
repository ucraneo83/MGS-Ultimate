# Finding and checking the HD rooms (2026-12-25, with the paths of this computer)
Working scripts, kept as they were used.
Set `MGS_TOOLS` to the folder with the scripts (in `tests/film-audit` and `tests/speed-tools` too); shell scripts also use `MGS_TOOLS_WSL`, the same folder as WSL sees it, and `MGS_HOME`, the WSL home folder.
- Which Twin Snakes model belongs to which stage: `objs.py`, `objs2.py`, `scan.py` (the original's rooms in saved states), `ttsg.py` (all rooms of Twin
  Snakes), `fft.py` (best place by correlation, also turned and moved), `fine.py`, `icp.py` (the exact shift), `extra.py` (smaller pieces which fit).
- Rooms of repeated pieces (stairs, tunnel): `zm.py` (models packed in one file), `tile.py` (which piece is which), `steps.py` (flights of stairs), `double_tiles.py`.
- Standing somewhere in a saved state: `tele.py <state> <new> x y z <zone 1, 2 or 4>`, then `st_run.sh <state> ...`. Without the zone the game shows nothing.
- After a play test: `front.py` (new surfaces before walls one can lean on), `big.py` and `zz.py` (a few moments large beside the console's), `acts.py` (which actors are alive in a state).
- Making them: `../room_states.sh` for the states, then `mk.sh <stage> ...` and `jn.sh` (`shared/asset-converter/hd_rooms.py make` and `join`).
- Looking at them without the game: `shared/model-validator/room_view.py`; `ovw.py`: one stage and raw models from high above.
- In the game: `spots.py` (places on the floor), `play.sh <1|2> <stage:story> ...` (jump there), `pv.py`, `seq.py` (pictures with the console's below),
  `dark.py` (parts of the picture which are black though the console shows something), `floors.py` (floors at another height than the original's), `owners.py` (floors which belong to a model
  the game may hide), `double.py` (surfaces in the same place, which would flicker), `film.sh` (films from their start).
- Doors: `gaps2.py` (doors and rays, used by the others; reads `doors.json`, written by `doors.py` from the saved states), `slits.py` (open strips beside and above each closed door, new room
  against original), `hid2.py` (doors which a new wall covers), `cov.py` (how far the first surface is from a door), `dview.py` (doors head-on), `wv.py` (a place from four sides),
  `tv.py` (pieces of the towers), `tk.py` (see-through faces of the original which stay). `rooms2.py` loads both rooms. They look at the folder of room files named in `RD`.
- Films: `block.py` (something plain before the camera), `cont.py` (all films on contact sheets), `camst.sh` + `cam.py` + `who.py` (where a film's camera stands, and which new piece is before it),
  `xs.py` (new pieces where the original has nothing; its objects which the new room lost), `open_doors.py` (states in which the game opens all doors, Snake beside one).
- All films to two minutes: `full.sh <frames> <every> <film> ...` (runs them, keeps the moments least like the console's in `tests/odd`, by `odd.py` and `keepodd.py`), `odsh.py` and `odbig.py` (sheets of
  them), `gst.sh` (a state in the middle of a film on the same clock as the pictures), `flo.py` (pieces which hang in the air), `ab.py` and `sh3.py` (both pictures side by side).
- Films past two minutes: `one.sh` (one film, from a state or started by the test switch, checked, its pictures deleted), `gss.sh` (a state in the middle of a film which the switch starts),
  `thru.py` (rays through the holes of the original's surfaces: where the new room is closed).
