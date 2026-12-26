# FEASIBILITY MATRIX — Branch B & C

**Branch C was dropped by the owner on 2026-12-25; its part below is kept as a record only.**

Risk: Low / Med / High / Very High. Effort: rough engineering size, not calendar time.
Grounded in verified repo state (see RESEARCH.md). PSX/Branch A components removed.

---

## Branch B — Native HD (MGS1 → PC)

### B1 · Native PC recompilation (get MGS1 running natively)
- **Verified foundation:** `mgsone-recomp` — static MIPS→native + Vulkan, GPL‑3, US SLUS‑00594/00776
  v1.0, prebuilt alpha.1 for Win/Linux. AI‑made under human direction.
- **Required work:** dump the US PSX discs → MODE2/2352 BIN/CUE → run prebuilt (validate) → set up
  source build in WSL → measure boot/early‑game stability.
- **Dependencies:** US discs (owner has PSX discs — region TBC); WSL build deps; Vulkan driver.
- **Known limits:** UNTESTED; no certified full campaign / all bosses; "full fights, jeep combat,
  continuous playthrough still need work."
- **Risk:** Med‑High. **Effort:** Low (run prebuilt) → Med (build) → High (reliable full game).
- **Acceptance:** boots from the owner's discs; reaches Heliport → Tank hangar → DARPA with a
  working cinematic; perf captured vs. a reference run.

### B2 · HD character model integration
- **Verified foundation:** the recomp draws characters from its own Vulkan cache with one matrix per
  body part, so a renderer-side mesh override is possible in principle (RESEARCH.md).
- **Not viable:** repacking a modified KMD into the disc. The importer requires byte-exact discs.
- **Required work:** own KMY reader (parts + materials) -> Blender fit to MGS1's rigid parts -> HD mesh
  file -> override table and draw path in the recomp's renderer.
- **Known limits:** kmy2obj drops bones and materials; rigid parts show seams at the joints unless
  blended; the override is new C++/shader work in an alpha codebase.
- **Benefit over the old plan:** no 255-vertex or PSX memory limits; game logic is untouched.
- **Risk:** High. **Effort:** High.
- **Acceptance:** Solid Snake replaced in the recomp; original animations intact; at least one
  cinematic intact; no gameplay/collision change.

### B3 · 60 FPS rendering & timing
- **Verified foundation:** recomp has opt‑in experimental 60 FPS interpolation (dev env var),
  original sim speed preserved.
- **Required work:** evaluate interpolation quality; *true* 60 Hz simulation = audit every
  timing‑coupled system (movement, AI, detection, projectiles, timers, codec, scripted events).
- **Risk:** Med (interpolation) / High (true 60 Hz). **Effort:** Low (use interp) / Very High (true).
- **Acceptance:** 60 FPS render at correct game speed; documented verdict on true‑60 Hz feasibility.

---

## Branch C — The Twin Snakes: Faithful Edition

### C1 · TTS → PC vehicle
- **Verified foundation:** `mgs-snakes` — static TTS GC→PC recomp, MIT(code), USA/EU/JP, mature‑ish
  (400★), `mods/` folder, codes, texture packs. Needs disc 1 (+2) images.
- **Required work:** dump TTS GameCube discs (incoming) → `rvz.py` → run prebuilt / build → validate.
- **Dependencies:** TTS dump; VS2022+clang‑cl (Win) or clang/lld/SDL3 (WSL).
- **Known limits:** **locked 60 FPS (logic tied to frame rate)**; disc 2 under‑tested; AVX2 needed.
- **Risk:** Low‑Med. **Effort:** Low (prebuilt) / Med (build).
- **Acceptance:** TTS boots and plays from the owner's dump; `mods/` load path confirmed.

### C2 · Cinematic reconstruction (restore 1998 direction) — **hardest component**
- **Verified foundation:** **none that edits TTS cutscenes.** `mgs_compilation_tools` decodes MGS1
  `demo`/`radio`/`gcx` (the authoritative original timing) — reference side only, immature, no license.
  mgs-snakes exposes no cinematic tool. TTS cutscene/camera/event format not publicly RE'd (**R3**).
- **Required work:** RE the TTS cutscene data; extract MGS1 cinematic timing; design the
  engine‑independent interchange format (scene/camera/character/anim/dialogue/music/fx/transition);
  build a TTS cutscene editor + injector — largely from scratch.
- **Risk:** **Very High.** **Effort:** **Very High / open‑ended.**
- **Acceptance (prototype only):** change one camera track + one event in the DARPA scene; gameplay
  transitions intact.

### C3 · Gameplay balance restoration (Classic Mode)
- **Verified foundation:** mgs-snakes supports Gecko/AR codes + file mods; TTS vs MGS1 mechanical
  deltas are well documented by the community.
- **Required work:** constrain first‑person aim, tranq availability, hanging/railing, enemy detection,
  boss patterns toward MGS1 — via codes/patches/recomp mods, without creating progression blockers.
- **Risk:** Med. **Effort:** Med‑High.
- **Acceptance:** Classic / Modern modes toggle independently; full no‑softlock traversal of one area.

### C4 · Audio / soundtrack restoration
- **Verified foundation:** MGS1 audio extractable (`vox` via mgs_compilation_tools / mint); TTS uses
  a different score. Restoring MGS1 OST/SFX into TTS = asset swap + re‑sync.
- **Required work:** extract MGS1 cues (owner's files) → map to TTS scene triggers → re‑sync timing.
- **Risk:** Med. **Effort:** Med. **Acceptance:** one scene with a restored MGS1 cue, synced.

---

## Sequencing recommendation
1. **B1** and **C1** in parallel (independent, each just needs its dump + a build) — quickest proof
   both engines run on the owner's own assets.
2. **B2** next (model pipeline) — the headline "HD character" deliverable, and the pipeline is
   reusable. Gated on **R2**.
3. **C3 / C4** (restoration via existing mod/code hooks) before **C2** (cinematics), because C2 is a
   from‑scratch RE effort and shouldn't block the parts that have real hooks today.
