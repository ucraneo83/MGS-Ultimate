# Metal Gear Solid Ultimate

Private, non‑commercial game‑preservation and enhancement project. Not for distribution.
All game assets must be supplied locally by the project owner from lawfully‑obtained copies.
No game data, extracted assets, disc images, BIOS, or built executables are ever committed,
uploaded, or published (see `.gitignore` and `documentation/ASSET_PROVENANCE.md`).

## Status — Phase 0 (research & validation), 2026‑12‑23

Environment and the seven candidate projects have been **independently verified** (see
`documentation/RESEARCH.md`). The project tree exists. **Branch A (PSX) is dropped** at the owner's
direction; work is focused on **Branch B (Native HD)** and **Branch C (Twin Snakes Faithful)**.
Lawful sources are confirmed: Master Collection (reference), Twin Snakes GameCube (being dumped),
and MGS1 **US SLUS** + Integral PSX discs. Remaining Phase 0 work: dump SLUS + TTS and install build
deps. See `documentation/ASSET_PROVENANCE.md`.

## The three independent branches

| Branch | Goal | Verified foundation | Maturity |
|---|---|---|---|
| **B — Native HD** | Native PC MGS1 at 60 FPS, HD models, original logic | `mgsone-recomp` (static MIPS→native + Vulkan, US SLUS); `mint` + `kmy2obj` for HD models | **Alpha / untested** |
| **C — Twin Snakes Faithful** | Restore 1998 direction to Twin Snakes | `mgs-snakes` (TTS→PC recomp); `mgs_compilation_tools` (MGS1 demo/gcl refs) | **Vehicle ready; cinematic tool must be built** |
| ~~A — PSX Enhanced~~ | ~~dropped 2026‑12‑23~~ | — | **Out of scope** |

Branches are independent; a blocker in one does not stop the others. Shared tooling lives in `shared/`.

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

## Next steps (Milestone 0 → B1/C1)
1. Dump **MGS1 US SLUS** → MODE2/2352 BIN/CUE (Branch B input); dump **Twin Snakes** → ISO/RVZ
   (Branch C input). Log SHA‑256 + provenance.
2. Install build deps (WSL apt + Blender) — pending owner OK.
3. Run prebuilt `mgsone-recomp` and `mgs-snakes` against the dumps to validate the assets, then build
   from source. (Prebuilt binaries are third‑party executables — owner OK required before download/run.)
