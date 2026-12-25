# Where the time goes (2026-12-25, with the paths of this computer)

- `fps.sh <state> <exe> <model|->`: **new** pictures a second at normal speed and the game thread's time for one. The number which matters: the clock
  keeps up even when the game cannot finish its pictures. Compare versions in turns, several rounds, medians; other programs disturb.
- `prof.sh <state> <model|->`: samples one's own test program for 12 seconds and names the functions of its busiest threads.
- `same.py <A> <B> <out>`: compares two runs recorded with `PS1_MGS_THUMBNAILS` picture by picture.
- Do not measure speed with `launch_check.py --fast`: it is capped at 250 ticks a second, and the game skips pictures.
- `fpsh.sh`, `fpsr.sh`: the same for the helicopter film after its Codec call, and for a room with another model file.
- `tele.py <from> <to> x y z`: moves Snake inside a saved state. `room.sh <room> <state>`: makes an HD room and a model file to test it with;
  `roomtop.py`: that room from above beside the original. `hc.py`, `pr2.py`, `pairs2.py`: pictures side by side. `p14.sh`: writes patch 0014.
