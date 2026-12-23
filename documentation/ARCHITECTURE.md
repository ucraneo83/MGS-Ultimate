# ARCHITECTURE

## Branch B: how HD Snake works
The original game runs unchanged. Its models are only replaced in the picture.

1. `tts_model.py` reads the Twin Snakes bodies from the owner's disc; `fit_snake.py` fits them to the 16 joints of the
   original Snake, combines heads, bodies and gear into six outfits, and writes one `snake.mgshd` (local only).
2. `mgs_hd_model.cpp` loads that file at start (`PS1_MGS_HD_SNAKE`) and adds its textures to the asset storage on the
   graphics card.
3. Each picture, the outfit belonging to the original model on screen follows that model's live joints. Up to four joints are blended per vertex, so
   elbows and knees bend without gaps.
4. `mgs_mesh_replay.cpp` hides the original faces and inserts five draws, one per texture. They enter the drawing
   order at the body's nearest distance, so his ground shadow stays below him.
5. The game's own lights are applied per pixel.

It falls back to the original body, for that picture, when the game gives him a special look: stealth camouflage,
thermal goggles, see-through states, or a face the game changed itself. Guest memory, collision and saves never see it.

Because each original model has its own outfit, the story is kept: mask and fins under water, hood and goggles at the
dock, vest off and then hood off in the lift. The fins are the original's own, since Twin Snakes has none.

## Switches
| Variable | Effect |
|---|---|
| `PS1_MGS_HD_SNAKE` | model file; empty = original. The launcher sets it from the "HD Snake" box |
| `PS1_MGS_HD_LOG=1` | lists each character model the first time it appears |

## Branch C
Not started: Twin Snakes disc 2 is missing.
