# KNOWN ISSUES

- **Fixed by us (patch 0001): 1080p and 1440p were not HD.** Upstream's renderer accepted only 720p and 4K and
  silently showed original PlayStation pixels at the other two sizes offered in its menu.
- **Fixed by us (patch 0002): black launcher window.** SDL's default Direct3D 9 drawing stayed black on this PC
  (Intel UHD Graphics 27.20.100.8280). The launcher now asks for Direct3D 11.
- **Open: the visible game window.** Started from the launcher it runs and uses the GPU, but our screen capture
  of it is black. Hidden-window captures of the final picture are correct. Needs a look by a person.
- **Opening slows down and its sound breaks up when the PC is busy** (PERFORMANCE_BASELINE.md). Not yet
  measured on a quiet PC.
- One upstream Python test (`test_mgs_shutdown`) fails at random: it reads a file before it is written.

- **mgsone-recomp is alpha/UNTESTED:** no certified full campaign; full fights, jeep combat, and a
  continuous playthrough still need work. (Upstream, not ours.)
- **mgs-snakes locks 60 FPS** (logic tied to frame rate); disc 2 under‑tested; Windows build needs AVX2.
- **Branch C cinematic editing has no existing tool** — the TTS cutscene data format is not publicly
  reverse‑engineered. This is the project's biggest unknown.
- **mgsone-recomp rejects modified discs**, so HD models need a renderer-side override (not built yet).
- Twin Snakes disc 2 is missing.
- Licenses absent on `kmy2obj` and `mgs_compilation_tools`; treat as read‑only reference until clarified.
