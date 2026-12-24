# TEST PLAN

A feature is not done because the game boots, and a test must fail on a faulty build.

| Tool (`tests/`) | Checks |
|---|---|
| `launch_check.py` | Runs the packaged game on the real GPU in a hidden window; captures, counters, input routes, states, sound recording. Uses its own memory cards, never the player's |
| `speed.py` | Real speed, as played |
| `scene_time.py`, `stalls.py` | Where the time goes in the slow opening scene, and its longest pauses |
| `compare_pictures.py` | Captures of two runs, pixel by pixel |
| `desktop_refresh.py` | Whether the screen is awake, before timing a visible window |
| `stage_jump.py` | Makes a state that starts any stage at a chosen point of the story, to look at later characters |
| `close_check.py` | Opens and closes the game many times, eight copies at once; compares programs in turns |
| `sound_check.py` | Loudness, clipping and dropouts of a recording |
| `routes/` | `to-dock` (title to gameplay), `dock-walk`, `dock-codec` |

The HD check is `m0_reanchor`: more than 1 or 2 means frames fell back to original pixels. The faulty build
gave 6,185; the fixed one gives 2. `m0_present_only` must be absent: it is a one-frame flash of original pixels.

Upstream's own tests: Python 211 (1 random failure, 8 skipped). Compiled, on Linux: 1,398 passed, 0 failed, 31 skipped.
