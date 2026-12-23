# ARCHITECTURE

## Branch B: how HD Snake works
The original game runs unchanged. Its models are only replaced in the picture.

1. `tts_model.py` reads the Twin Snakes body from the owner's disc; `fit_snake.py` fits it to the 16 joints of the
   original Snake and writes `snake.mgshd` (local only).
2. `mgs_hd_model.cpp` loads that file at start (`PS1_MGS_HD_SNAKE`) and adds its textures to the asset storage on the
   graphics card.
3. Each picture, the body follows the live joints of original model 1974. Up to four joints are blended per vertex, so
   elbows and knees bend without gaps.
4. `mgs_mesh_replay.cpp` hides the 341 original faces and inserts five draws, one per texture. They enter the drawing
   order at the body's nearest distance, so his ground shadow stays below him.
5. The game's own lights are applied per pixel.

It falls back to the original body, for that picture, when the game gives him a special look: stealth camouflage,
thermal goggles, see-through states, or a face the game changed itself. Guest memory, collision and saves never see it.

Because the swap is tied to one model, the story is kept: he wears the original diving hood at the dock, and is HD from
the moment he takes it off in the lift.

## Switches
| Variable | Effect |
|---|---|
| `PS1_MGS_HD_SNAKE` | model file; empty = original. The launcher sets it from the "HD Snake" box |
| `PS1_MGS_HD_LOG=1` | lists each character model the first time it appears |

## Branch C
Not started: Twin Snakes disc 2 is missing.
