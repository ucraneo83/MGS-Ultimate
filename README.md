# Metal Gear Solid Ultimate

A non-commercial preservation and enhancement project for Metal Gear Solid (1998): the native PC version of
[mgsone-recomp](https://github.com/coccofresco/mgsone-recomp) with patches, and tools which take the characters, rooms and objects of
The Twin Snakes from **your own discs** and fit them to the original game.

**No game is included.** There are no game data, extracted models, pictures, disc images, BIOS files or built programs here, only our patches, tools
and notes. You need your own lawfully obtained copies of both games. This is a work in progress: a play-through from start to end has not been
done yet, see `documentation/KNOWN_ISSUES.md`. It is not connected with or approved by Konami, Nintendo or Silicon Knights.

## AI disclosure

What this project adds was written with Claude, an AI model from Anthropic, under the maintainer's supervision.

## Status — Phase 0 (research & validation), 2026‑12‑23

Environment and the seven candidate projects have been **independently verified** (see
`documentation/RESEARCH.md`). The project tree exists. **Branch A (PSX) is dropped** at the owner's
direction (2026‑12‑23), **Branch C (Twin Snakes Faithful) as well** (2026‑12‑25); the project is **Branch B (Native HD)**.
Lawful sources are confirmed: Master Collection (reference), Twin Snakes GameCube disc 1,
and MGS1 **US SLUS** + Integral PSX discs. MGS1 discs and both Twin Snakes discs are here and verified; Twin Snakes is the source of the HD models and rooms. See `documentation/ASSET_PROVENANCE.md`.

## The branches

| Branch | Goal | Verified foundation | Maturity |
|---|---|---|---|
| **B — Native HD** | Native PC MGS1 at 60 FPS, HD models, original logic | `mgsone-recomp` (static MIPS→native + Vulkan, US SLUS); HD models via a renderer override | **Alpha / untested** |
| ~~C — Twin Snakes Faithful~~ | ~~dropped 2026‑12‑25~~ | — | **Out of scope** |
| ~~A — PSX Enhanced~~ | ~~dropped 2026‑12‑23~~ | — | **Out of scope** |

Shared tooling lives in `shared/`.

## Layout
```
assets-local/   owner-supplied game files (git-ignored)   upstream/   cloned 3rd-party repos (ignored)
shared/         our conversion/validation/perf tools       research/   notes, format dumps
branches/       per-branch work                            tests/      regression tests
builds/ patches/ backups/   (git-ignored)                  documentation/  the docs below
```

## Documents
`PROJECT_SCOPE.md` · `RESEARCH.md` · `DEPENDENCIES.md` · `FEASIBILITY_MATRIX.md` ·
`ASSET_PROVENANCE.md` · `ROADMAP.md` · (stubs, filled as work proceeds) `ARCHITECTURE.md`,
`ASSET_FORMATS.md`, `PERFORMANCE_BASELINE.md`, `COMPATIBILITY.md`, `TEST_PLAN.md`,
`CHANGELOG.md`, `KNOWN_ISSUES.md`, `BUILD_INSTRUCTIONS.md`.

## Next steps
1. Branch B: Windows candidate 33 and Steam Deck candidate 35 are built, with the rooms of The Twin Snakes, HD people who talk in the films, animals, machines, weapons and objects. Next: play-test (`documentation/PLAYING.md`).
2. After the play test: fix what it shows.
3. All rooms of the game now have new ones; small parts are still the original's (list in `documentation/KNOWN_ISSUES.md`).

## Authorship and credits
What this project adds is under the GPL-3.0 (`LICENSE`), as the program it builds on.

Only what this project adds was built with Claude, from Anthropic, under the maintainer's supervision: the patches, the tools in `shared/`, `tests/` and `tools/`, and the documents.
It stands on the work of others:

- [mgsone-recomp](https://github.com/coccofresco/mgsone-recomp) (GPL-3.0): the native game itself. Our patches in `patches/mgsone-recomp/` change its code and stay under the
  GPL-3.0; some of our tools load its scripts. It names its own sources (PS1Recomp, SwanStation, Rex and others) in its README and `packaging/THIRD_PARTY_NOTICES.md`.
- [mgs_reversing](https://github.com/FoxdieTeam/mgs_reversing) by FoxdieTeam: the decompilation we read to learn how the original draws its effects, doors, sound and films.
- [mgs-snakes](https://github.com/gminustwo/mgs-snakes) (MIT): its notes describe the archives of The Twin Snakes, which `tts_extract.py` reads.
- [kmy2obj](https://github.com/gdkchan/kmy2obj) by gdkchan: first described parts of the model format which `tts_model.py` reads.

All of them keep their own authors and licences. The games and their data belong to their owners and are not included.
