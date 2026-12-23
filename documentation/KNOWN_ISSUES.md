# KNOWN ISSUES

- **Fixed by us (patch 0001): 1080p and 1440p were not HD.** Upstream's renderer accepted only 720p and 4K and
  silently showed original PlayStation pixels at the other two sizes offered in its menu.
- **Fixed by us (patch 0002): black launcher window.** SDL's default Direct3D 9 drawing stayed black on this PC
  (Intel UHD Graphics 27.20.100.8280). The launcher now asks for Direct3D 11.
- **Fixed by us (patch 0004): the AppImage crashed at start** ("Failed loading SDL3 library"). The packager left out
  SDL3, which today's SDL2 loads while running. System libraries now come first and ours fill the gaps.
- The game window itself is fine on Windows. Earlier black captures were of a dark part of the intro.
- **Fixed by us (patch 0005): the second half of the opening ran at about 73% speed.** Two causes:
  1. The game recorded about 7,000 single 8x8 texture tiles per picture, and each was copied, checked and moved several
     times. Neighbouring tiles are now recorded as one rectangle (about 200 per picture).
  2. The game clock waited whenever the game was drawing. It now keeps running, and the picture is taken as the drawing
     ends. `PS1_MGS_MERGE_TILES=0` and `PS1_MGS_DEFER_LATCH=0` switch the two parts off.
- In that scene the game draws about 21-24 pictures a second on this PC (measured while the PC was busy); its goal is
  about 30. Speed and sound are right, but motion is a little less smooth than it could be.
- **Open:** the fix was timed with a hidden window only. A visible-window check was impossible because the screen was
  asleep (Windows then refreshes 3.5 times a second, which stalls any game window). Not timed on a Deck either.
- Patch 0003 (catch-up pacing) gave no measurable gain on its own; patch 0005 builds on it.
  `PS1_MGS_CATCH_UP=0` switches both clock changes off.
- One upstream Python test (`test_mgs_shutdown`) fails at random: it reads a file before it is written.

- **mgsone-recomp is alpha/UNTESTED:** no certified full campaign; full fights, jeep combat, and a
  continuous playthrough still need work. (Upstream, not ours.)
- **mgs-snakes locks 60 FPS** (logic tied to frame rate); disc 2 under‑tested; Windows build needs AVX2.
- **Branch C cinematic editing has no existing tool** — the TTS cutscene data format is not publicly
  reverse‑engineered. This is the project's biggest unknown.
- **HD Snake, known limits:** checked in the opening, at the dock, in the lift films and at the heliport (run, crouch, crawl).
  Not checked: every weapon in his hand, first-person view, ladders, ropes, water, stages `s10a`/`s10ar` (a slightly
  different original model there, so he shows as the original).
- HD Snake's face does not move. The original head is also one rigid piece, so there is no motion to follow.
- See-through effects inside his own depth range (breath, smoke touching him) can be hidden behind the HD body.
- Twin Snakes disc 2 is missing.
- Licenses absent on `kmy2obj` and `mgs_compilation_tools`; treat as read‑only reference until clarified.
