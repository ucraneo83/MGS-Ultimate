# CHANGELOG

## 2026-12-23 - Steam Deck candidate 1, Windows candidate 2
- Native AppImage for the Steam Deck, SHA-256 5ad48e07...c9c086.
- Fixed the AppImage crash at start (`0004`); added catch-up pacing (`0003`) with unit tests.
- Windows package brought to the same version.

## 2026-12-23 - Windows candidate 1
- Built `mgsone-recomp` for Windows from the owner's discs.
- Fixed HD rendering at 1080p and 1440p (`patches/mgsone-recomp/0001`).
- Fixed the launcher showing a black window (`0002`).
- Added play guide, launch, speed and sound tests, and a sampling profiler.

## 2026-12-23 - Assets verified
- MGS1 US discs and Twin Snakes disc 1 verified and logged.
- Added `list_characters.py`, `render_kmd.py`, `gc_list.py`, `tts_extract.py`.
- Replaced the disc-repack plan for HD models with a renderer-side override; corrected the WSL tool list.

## 2026‑12‑23 — Phase 0
- Verified all seven candidate repos against their live GitHub pages (RESEARCH.md).
- Captured dev‑environment baseline (DEPENDENCIES.md).
- Created project tree + `.gitignore` (assets/discs/binaries excluded).
- Owner dropped Branch A (PSX); project refocused on Branch B (Native HD) + Branch C (Twin Snakes).
- Confirmed lawful sources: Master Collection (ref), Twin Snakes GC (dumping), MGS1 US SLUS + Integral.
- Authored scope, feasibility matrix, roadmap, provenance, and stubs for the rest.
