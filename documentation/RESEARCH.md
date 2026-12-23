# RESEARCH — verified state of candidate projects

Verified 2026‑12‑23 by independently fetching each GitHub page. "Verified" = read from the live
repo page. Items the page did not state are marked *not stated*. Nothing here is assumed from
general knowledge. **Scope note:** the project now targets Branch B and Branch C only; PSX/Branch A
is dropped. PSX‑only tools are retained below for reference where they still inform B/C.

## In scope for Branch B (Native HD)

### coccofresco/mgsone-recomp — **Branch B foundation**
- **What:** "A native PC recompilation of Metal Gear Solid for PlayStation, with a modern Vulkan
  presentation built around the original game assets." Static MIPS→native recompilation plus
  selected decompiled C routines. Explicitly unofficial, not affiliated with Konami.
- **License:** GPL‑3.0 (engine). Third‑party code keeps its own terms.
- **Target / input:** **USA v1.0, both discs — SLUS‑00594 and SLUS‑00776.** Needs the owner's own
  BIN images or single‑track **MODE2/2352 CUE/BIN** pairs. *Other regions, Integral, and modified
  images are NOT currently supported.* No BIOS needed.
- **Build:** Linux/SteamOS x86_64 primary. Deps: Python 3.11+, CMake 3.20+, Ninja, a C++20 compiler,
  SDL 2.26+, Vulkan dev files, glslc, working Vulkan driver. Windows x64 cross‑compiles from Linux.
  Prebuilt **alpha.1** ZIP/AppImage/Flatpak exist (no compiler needed to run).
- **Maturity:** **alpha.1 — UNTESTED.** "Not gameplay- or platform-qualified." A continuous
  completed campaign, every boss fight, and physical Steam Deck compat are **not** certified. "Full
  fights, jeep combat and a continuous start-to-finish playthrough still need work." Opt‑in 60 FPS
  interpolation via a dev env var (original speed preserved). Labeled an **AI‑made project under
  human direction.**
- **Activity:** 25 commits, 32 stars, 1 open issue.
- **Risk:** Medium‑High — third‑party alpha we don't control; full‑game completeness unproven.

## In scope for Branch C (Twin Snakes Faithful)

### gminustwo/mgs-snakes ("Twin Snakes Recomp") — **Branch C foundation**
- **What:** "A static recompilation of Metal Gear Solid: The Twin Snakes (GameCube) for PC."
  PowerPC `main.dol` + `mgso.rel` translated to C++ ahead of time, native runtime, Aurora renderer.
  No game data included — bring your own disc images.
- **License:** MIT (repo's own code only; not the recompiled game code in builds). Third‑party libs
  (incl. NVIDIA DLSS) keep their own licenses.
- **Target / input:** TTS GameCube, **USA GGSEA4 / EU GGSPA4 / JP GGSJA4** (rev 0). Needs disc 1
  image (disc 2 less tested). `tools/rvz.py` extracts/converts discs.
- **Platforms:** Windows, Linux (Steam Deck AppImage), macOS (Apple Silicon), Android (experimental).
- **Build:** C++ / CMake 3.25+ / Ninja. Windows: VS2022 Build Tools (C++), clang‑cl (LLVM),
  PowerShell scripts. Linux: clang, lld, SDL3. `tools/rvz.py` needs Python + libzstd. Prebuilt
  releases exist.
- **Features:** widescreen/ultrawide, CRT gamma, DLSS, HDR, cheats, save states, texture packs
  (Dolphin packs work), Gecko/Action Replay codes, file mods (`mods/` folder), RetroAchievements.
- **Known limits:** **locked 60 FPS — game logic is tied to frame rate**, higher not supported.
  Save states are version‑specific; disc 2 under‑tested; Windows build needs AVX2 (a slower "compat"
  build exists). **No cinematic-editing tool.** Only a "Skip credits" speedrun option.
- **Activity:** 154 commits, 400 stars, 6 open issues.
- **Risk:** Low‑Medium as a vehicle; the cinematic goal on top of it is the hard part (see below).

### g-e-o/mgs_compilation_tools — **reference for Branch C cinematic timing**
- **What:** "Decompile/recompile Metal Gear Solid game files." README: "MGS1 Compilation Tools for
  PSX/PC." Currently handles **demo, vox, radio, gcx** files — i.e. the 1998 game's cutscene (`demo`)
  and dialog (`radio`/`gcl`) data, which is the authoritative reference for the original direction.
- **License:** *none shown.* **Status:** very early — 2 commits, 10 stars. TODO: compile `gcl`
  scripts, radio dialog, repack more `.dat`. Decompile‑only vs round‑trip *not stated*.
- **Use here:** extract/compare original MGS1 cinematic timing + dialogue to drive Branch C
  restoration. Not a TTS tool.
- **Risk:** High (immature, no license — treat as read‑only reference until clarified).

## Shared model tooling (serves Branch B HD characters + any TTS↔MGS1 model work)

### virusek20/mint (MetalMintSolid) — **model import linchpin**
- **What:** "CLI archive manipulation and model / texture conversion program for Metal Gear Solid."
  Handles **DAR, PCX, KMD (model), DIR (PSX archive), STG (PSX stage), VOX (export only)**.
  **Input formats it accepts: GLTF (model), PNG/JPG (texture)** — i.e. it converts modern assets
  *toward* MGS1 formats (a model‑swap mod + wiki guides are linked).
- **Tested:** PC CD, GOG, **PS1 US, PS1 Integral.** Master Collection = WIP ("might take a while").
- **License:** MIT. **Build:** C# / .NET (`.sln`), binaries don't need the .NET runtime.
- **Activity:** 39 commits, 14 stars. AI‑assisted after v1.0.1 (disclosed).
- **Note:** the page shows GLTF/PNG as *inputs* and KMD as a supported format, implying GLTF→KMD, but
  does not state the write‑back result in those words — **to be confirmed by testing**, not assumed.
- **Relevance to B:** the recomp renders original KMD assets, so replacing a KMD with a
  higher‑detail one is exactly how Branch B gets HD characters. mint is the import side of that.

### gdkchan/kmy2obj — TTS model exporter
- **What:** "Metal Gear Solid: The Twin Snakes model exporter." Converts **KMY → OBJ** (viewable),
  **one way only** — no import mentioned. Author: "some kmy parsing is kinda hacky."
- **License:** *none shown.* **Build:** Visual Studio solution (.NET). **Activity:** 3 commits, 6 stars.
- **Use here:** get TTS character geometry *out* to feed Blender → mint for Branch B HD models.

## Out of scope now (PSX / Branch A dropped) — kept for the record
- **FoxdieTeam/mgs_reversing** — MGS **Integral (SLPM‑862.47/.48/.49)** PSX decompilation. Main
  executables 100% decompiled; many overlays WIP/not started; **no repacker tool yet** ("planned").
  Very active (8,422 commits, 845 stars). License *not shown on page* — verify before any reuse.
- **nuggslet/MGSM2Fix** — Master Collection (Steam/M2) fix. MIT, mature (430 stars). Widescreen,
  60 FPS interpolation, supersampling, dithering/reverb, first‑person, freecam, and **mod loading
  via "Ketchup"** (PPF3/IPS/BPS/xdelta, Squirrel scripts, asset overlays). Relevant only as a possible
  way to read/patch the Master Collection's MGS1 data if we ever need it as a reference source.

## Open research items
- **R1 — Branch B input:** Can the US retail **SLUS‑00594/00776 MODE2/2352** images be extracted from
  the Master Collection install in a form mgsone-recomp accepts? If not, Branch B needs the actual
  US PSX discs. *Verify; do not assume.*
- **R2 — mint write‑back:** confirm GLTF→KMD actually produces a loadable KMD + repacked archive.
- **R3 — TTS cutscene format:** camera/event/animation data for TTS cutscenes is not publicly
  reverse‑engineered (community has only partial KMY/MAR notes). This is Branch C's core unknown.
- **R4 — licenses:** `kmy2obj`, `mgs_compilation_tools` show no license; `mgs_reversing` none on page.
