# ARCHITECTURE

## Branch B: how HD characters work
The original game runs unchanged. Its models are only replaced in the picture.

1. `tts_model.py` reads the Twin Snakes bodies from the owner's disc. `hd_cast.py` fits each one to the 15-17 joints of
   its original and writes one `characters.mgshd` (local only). Its table `CAST` lists which original gets which body.
2. `mgs_hd_model.cpp` loads that file at start (`PS1_MGS_HD_SNAKE`) and adds its textures to the asset storage on the
   graphics card. Textures shared by several bodies are stored once (40 MB for all).
3. Each picture, the body belonging to an original model on screen follows that model's live joints. Up to four joints
   are blended per vertex, so elbows and knees bend without gaps.
4. `mgs_mesh_replay.cpp` hides the original faces and inserts one draw per texture. They enter the drawing
   order at the body's nearest distance, so the ground shadow stays below it.
5. The game's own lights are applied per pixel.
6. Speech: `mgs_speech.py` turns the films' sound into three numbers per picture (open, wide, round) for each speaker; `speakers.py` names
   the speaker of every line. Both are in the model file. While a film runs, the program reads its length, cast and frame from
   the film's own actor in memory and moves the mouth points of the body whose speaker talks (`mouthOf`).

### Flat things on a wide screen
The world counts its coordinates from the middle of the screen, menus and texts from a corner. What counts from a corner is drawn three
quarters as wide around the middle (`keepFlatProportions`), except pieces from border to border. Screens made only of pictures (title,
difficulty, options, briefing...) are drawn as on a 4:3 screen and placed by the last shader (`present_picture.glsl`), which also makes the sides.

It falls back to the original body, for that picture, when the game gives it a special look: stealth camouflage,
thermal goggles, see-through states, or a face the game changed itself. Guest memory, collision and saves never see it.

### How a body is fitted
Heights follow landmarks (sole, ankle, knee, hip, waist, shoulder, elbow, wrist) and are tuned until both surfaces lie
closest; the head keeps its proportions. Sideways, each limb is scaled and slid onto the original's middle line.
Original pieces are kept where Twin Snakes has none on the body: swim fins and the tail of Liquid's coat. The bandaged Ocelot's arm is folded as in the original.

### Animals and machines
`hd_machines.py` (used by `hd_cast.py`) ties each Twin Snakes mesh to one moving part of the original: rotors, turret,
gun, legs. Machines mostly share the original's measures; REX is fitted part by part, wolves joint by joint.
- A part which the game hides (`DG_OBJ.raise` = -30000, Snake's head under a mask) is hidden in HD too.
- Up to a quarter of special faces is accepted; above that (stealth, thermal) the original body shows.
- See-through surfaces reset the depth they cover. A hull with crew and glass of its own is therefore drawn first.

### Weapons and gear
`hd_weapons.py` (used by `hd_cast.py`). Both games keep a held thing in the frame of the hand bone, so it goes through the
same change as the HD hand (measured on the hand's own corners) and lies in its grip; only the scale along the barrel is
chosen per weapon, to end where the original ends. Goggles and gas mask are stored with a copy of Snake's HD head, because
the game hides his head and shows another model.

### People in one fixed pose
`hd_pose.py`. Some originals exist only lying or sitting. The standing HD body is bent until both surfaces lie closest:
Gauss-Newton on 15 joints, closest points in both directions, from a rough start pose. The result is one rigid piece.
`hd_limbs.py` does the same for close-ups of hands, finger by finger, and for an empty uniform (jacket, trousers and boots each
on their own). A finger joint is not in the file: it is the middle of the corners which two neighbouring bones share.

### Glass and hair
Glass is drawn after the solid part of its body, at the nearest slot, against the depth of the scene but without writing any: a hull
hides it, a pilot shows through. Hair and lashes come twice: what is solid like any surface, then the soft edges like glass.

### Things inside a room
The wrecked jeeps are parts of the room's own model. The HD file names the parts which a body replaces; the room keeps the
rest. Their place comes from the same jeep as a model of its own: same faces, same pictures, so rotation and shift are exact.

### Effects which look at the scene
Snow, smoke, breath, glows, water and glass read the picture behind them. `planScreenSnapshots` (patch 0007) walks
through the drawing list once, marks 16x16 tiles which each run of effects will read, and only those are copied. Glass,
water, stealth and mosaics look sideways and still get their whole half of the screen.

## Switches
| Variable | Effect |
|---|---|
| `PS1_MGS_HD_SNAKE` | model file; empty = original. The launcher sets it from the "HD characters" box |
| `PS1_MGS_SMALL_SNAPSHOTS=0` | copies whole screens for effects, as before patch 0007 |
| `PS1_MGS_HD_LOG=1` | lists each model of 12 or more parts the first time it appears, and where; `2` lists all models |

## Branch C
Dropped by the owner on 2026-12-25; nothing was built.
