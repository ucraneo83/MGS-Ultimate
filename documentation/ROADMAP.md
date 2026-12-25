# ROADMAP — Branch B + C

## Milestone 0 — Research validation  *(in progress)*
- [x] Verify the candidate repos/tools (RESEARCH.md).
- [x] Establish the dev‑environment baseline (DEPENDENCIES.md).
- [x] Create the project tree + git exclusions.
- [x] Confirm owner's lawful source files: Master Collection (ref), Twin Snakes GC (dumping),
      MGS1 **US SLUS** + Integral PSX discs.
- [x] MGS1 US discs 1 + 2 verified by SHA-256; Twin Snakes disc 1 verified (USA, revision 0).
- [ ] Twin Snakes disc 2: a copy with a gap in its sound is here (enough for the models); a complete one is needed for Branch C.
- [ ] Install build deps (pending owner OK on WSL apt + Blender).

## Milestone B1 — MGS1 runs natively from the owner's discs
- Run prebuilt `mgsone-recomp` alpha.1 against the SLUS dump; record boot + early‑game behavior.
- Build from source in WSL; reach Heliport → Tank hangar → DARPA with a working cinematic.
- Capture performance vs. a reference run (PERFORMANCE_BASELINE.md).

## Milestone C1 — Twin Snakes runs natively from the owner's dump
- Run `mgs-snakes` (prebuilt, then source) against the TTS dump; validate disc 1 → disc 2.
- Confirm the `mods/` load path for later restoration work.

## Milestone B2 — HD Solid Snake, then the whole cast  *(both working since 2026-12-23, play test open)*
- Prove the model pipeline on **Solid Snake only** first: own KMY reader → Blender fit to MGS1's
  16 parts → HD mesh override in the recomp's renderer. (Disc repacking is not possible: RESEARCH.md.)
- Original animations + ≥1 cinematic intact; no gameplay/collision regressions; perf vs. baseline.

## Talking faces and livelier films  *(step 1 done 2026-12-24)*
Done: mouths follow the voices in 94 films (CHANGELOG).

Next, each step useful alone: (2) blinking and small eye movements (the film heads have the bones); (3) mouths for remarks in the game (`VOX.DAT`);
(4) smooth in-between pictures in films (the switch exists, off by default); (5) breathing, finger poses, moving hair and coats on top of
the original movement; (6) gestures from Twin Snakes' own motion data (`MAR`, not decoded yet).

Now: look at every film at normal speed from its true story value, fix what turns up, then build both versions again.

## Milestone C3/C4 — Restoration via existing hooks (before cinematics)
- Classic/Modern gameplay modes via mgs-snakes codes/file mods (no progression blockers).
- Restore selected MGS1 audio cues into TTS, re‑synced.

## Milestone C2 — Cinematic reconstruction prototype  *(research‑heavy, last)*
- RE enough of the TTS cutscene data to change one camera track + one event in the DARPA scene;
  design the engine‑independent interchange format; validate gameplay transitions.

Order rationale: B1 ∥ C1 (independent, fast) → B2 (reusable pipeline) → C3/C4 (real hooks) → C2
(from‑scratch RE). See FEASIBILITY_MATRIX.md.

## HD rooms from The Twin Snakes (asked for by the owner, 2026-12-25)
Studied, first room in work. Facts:
- Twin Snakes keeps its rooms as one large model per area in `stage.dat` (group `areaNNa`, readable with `tts_model.py`), 3,500 to 20,000 triangles against
  the original's 500 to 3,800 faces. Pictures lie beside them.
- **Most rooms stand at the very same coordinates and scale as the original's.** Share of the original's space which the match covers (cells of 1,000 units):
  s00a dock = area01a .62, s01a heliport = area02a .65, s02 hangar = area04a .77, s03 cells = area05a .89, s04a = area06a .75, s04b/c = area06c .79,
  s07a = area10a .78, s07b = area13a .93, s08a = area11a .76, s11b = area17b .65, s11g = area17c .64, s11h = area19a .53, s13a = area21a .82,
  s15a = area23a .70, s15b = area23b .49, s17a = area25a .44, s19a = area27a .60. Unclear or shifted: s05a, s06a, s08b/c, s10a, s11d/i, s12, s14e, s16, s18a, s20a.
- Walls to bump into, guards' ways and cameras stay the original's. Where Twin Snakes moved something, picture and collision differ: to be checked room by room.
- Light: the original has its mood in pictures and corner light, Twin Snakes lights bright pictures while it runs. Plan: carry the original's local colour
  over to the new surfaces.
- One file for each room, loaded with its stage: all of them at once would not fit into memory.

**State 2026-12-25, evening: the dock works in the game** (`shared/asset-converter/hd_rooms.py`, patch 0014). Not in a release yet: Windows candidate 17 and Steam Deck
candidate 18 are built from patches 0001 to 0013.
- Light: read from the memory of a saved state (the game's own corner light), carried over by region; long triangles get corners where the light changes.
  7,900 triangles become 16,700, 6.7 MB of pictures, 25 seconds to make.
- Speed at 720p on this PC: 30 of 30 pictures a second with and without it, about 1 ms more for each picture.
- Under water the new floor gets less light. Walls which Twin Snakes left out (behind its cameras) stay the original's.
- Still open here: a dark corner beside the lift from below, a thin pane left over at the forklift, a column which covers half of Snake at the lift's
  right edge, crates which are lower than what one bumps into; the films which play in the dock.
- Next: one file for each room, loaded with its stage; then the rooms which lie at the same coordinates; then the shifted ones.
