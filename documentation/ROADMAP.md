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
