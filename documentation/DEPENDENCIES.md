# DEPENDENCIES — toolchain state & plan (Branch B + C)

Verified on this machine 2026‑12‑23. Windows 11, work drive **D:** (226 GB free). C: is tight
(26 GB) — keep everything on D:, including WSL build trees where possible.

## Present
| Tool | Version / path | Notes |
|---|---|---|
| git | Git\cmd\git.exe | ✓ |
| Python | **3.15.2** via `py` | The bare `python` is the Microsoft Store stub — **always invoke `py`**. |
| CMake | 4.4.4 (winget) | ✓ meets both recomps' ≥3.20 / ≥3.25 |
| dotnet | Program Files\dotnet | ✓ for building `mint` and `kmy2obj` |
| WSL2 | Ubuntu (running) | Primary place to build `mgsone-recomp` (Linux-first). |
| Steam + library | D:\SteamLibrary | Master Collection downloading here now. |
| Adrenaline (Vita) | D:\AdrenalineRA | Was the PSX playback target — now moot (Branch A dropped). |

## Missing — needed per branch
| Tool | For | Install plan |
|---|---|---|
| Ninja | B (recomp), C (recomp) | WSL: `apt install ninja-build`; Windows: winget `Ninja-build.Ninja` |
| C++20 toolchain | B, C | **WSL:** `apt install clang lld`. **Windows (C only):** VS 2022 Build Tools + clang‑cl. |
| SDL (2.26+ for B, 3 for C), Vulkan dev, glslc | B (and C on Linux) | WSL apt packages per each README. |
| Blender | B HD‑model pipeline | winget `BlenderFoundation.Blender` (install to D:). CLI + Python scripting. |
| libzstd + Python | C disc tooling (`rvz.py`) | WSL apt / `py -m pip`. |

## Recommended build homes
- **Branch B (`mgsone-recomp`)** → build in **WSL Ubuntu** (Linux is its primary path; Windows
  cross‑compiles from Linux). Keep the clone on the Windows side under `upstream/` and bind‑mount,
  or clone inside WSL on a D:-backed path. Fastest first result: run the prebuilt **alpha.1** Windows
  ZIP to validate discs before building.
- **Branch C (`mgs-snakes`)** → either WSL (clang/lld/SDL3) or Windows (VS2022 + clang‑cl). Fastest
  first result: run the prebuilt Windows release against the TTS dump.
- **Model tools (`mint`, `kmy2obj`)** → native Windows `dotnet build`.

## Not yet done (needs a decision before I install)
Installing WSL apt packages and Blender modifies your environment. I'll lay out exact commands and
ask before running the heavier installs. Cloning the source repos into `upstream/` (reversible) I'll
do now.

## Downloads policy
Prebuilt release binaries (alpha.1 ZIP, mgs-snakes release) are **executables from third parties** —
I won't download or run them without your explicit OK. Source clones of the repos you listed are
part of the authorized research and go into `upstream/`.
