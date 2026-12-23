# TEST PLAN

A feature is not done because the game boots, and a test must fail on a faulty build.

| Tool (`tests/`) | Checks |
|---|---|
| `launch_check.py` | Runs the packaged game on the real GPU in a hidden window; captures, counters, input routes, states, sound recording. Uses its own memory cards, never the player's |
| `speed.py` | Real speed, as played |
| `sound_check.py` | Loudness, clipping and dropouts of a recording |
| `routes/` | `to-dock` (title to gameplay), `dock-walk`, `dock-codec` |

The HD check is `m0_reanchor`: more than 1 or 2 means frames fell back to original pixels. The faulty build
gave 6,185; the fixed one gives 2.

Upstream's own tests: Python 210 (1 random failure, 8 skipped). The compiled ones run with the Deck build.
