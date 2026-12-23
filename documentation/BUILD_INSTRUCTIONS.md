# BUILD INSTRUCTIONS

*Stub — written once each build is reproduced locally.* Planned:
- **Branch B (`mgsone-recomp`)** in WSL Ubuntu: apt deps (ninja, clang/lld, SDL2, Vulkan, glslc),
  `bash scripts/build_alpha.sh <disc1.cue> <disc2.cue>`. Prebuilt alpha.1 for a quick first run.
- **Branch C (`mgs-snakes`)**: Windows (VS2022 + clang‑cl + Ninja) or WSL (clang/lld/SDL3);
  `tools/rvz.py` to prep the TTS dump. Prebuilt release for a quick first run.
- **Model tools:** `dotnet build` for `mint` and `kmy2obj` (native Windows).
