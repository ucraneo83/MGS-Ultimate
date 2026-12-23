# KNOWN ISSUES

- **Fixed by us (patch 0001): 1080p and 1440p were not HD.** Upstream's renderer accepted only 720p and 4K and
  silently showed original PlayStation pixels at the other two sizes offered in its menu.
- **Fixed by us (patch 0002): black launcher window.** SDL's default Direct3D 9 drawing stayed black on this PC
  (Intel UHD Graphics 27.20.100.8280). The launcher now asks for Direct3D 11.
- **Fixed by us (patch 0004): the AppImage crashed at start** ("Failed loading SDL3 library"). The packager left out
  SDL3, which today's SDL2 loads while running. System libraries now come first and ours fill the gaps.
- The game window itself is fine on Windows. Earlier black captures were of a dark part of the intro.
- **The second half of the opening is slow**, also on a quiet PC: about 73% speed over the scene, lowest in the
  control room. Resolution makes no difference. Cause not found: neither thread is fully busy, and the many
  see-through sprites already use the fast route. It is not interactive. Not yet timed on a Deck.
- Patch 0003 (catch-up pacing) gave no measurable gain in that scene. It is kept because it only acts when a tick is
  already late; `PS1_MGS_CATCH_UP=0` switches it off.
- One upstream Python test (`test_mgs_shutdown`) fails at random: it reads a file before it is written.

- **mgsone-recomp is alpha/UNTESTED:** no certified full campaign; full fights, jeep combat, and a
  continuous playthrough still need work. (Upstream, not ours.)
- **mgs-snakes locks 60 FPS** (logic tied to frame rate); disc 2 under‑tested; Windows build needs AVX2.
- **Branch C cinematic editing has no existing tool** — the TTS cutscene data format is not publicly
  reverse‑engineered. This is the project's biggest unknown.
- **mgsone-recomp rejects modified discs**, so HD models need a renderer-side override (not built yet).
- Twin Snakes disc 2 is missing.
- Licenses absent on `kmy2obj` and `mgs_compilation_tools`; treat as read‑only reference until clarified.
