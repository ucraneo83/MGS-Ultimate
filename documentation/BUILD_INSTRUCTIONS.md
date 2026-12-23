# BUILD INSTRUCTIONS

Build tree: Ubuntu (WSL) `~/mgs/mgsone-recomp`, upstream commit 2ae09d4. Apply
`patches/mgsone-recomp/*.patch` with `git apply` first. Packages: `ninja-build libvulkan-dev glslc`.

## Common steps
1. Import the discs: `python3 scripts/mgs_alpha.py --user-dir data/alpha-build import DISC1.cue DISC2.cue`
2. Build `ps1Analyzer ps1Recomp` with `-DPS1RECOMP_USE_STUB=ON`.
3. `scripts/prepare_native.py --campaign ...`, `build/ps1Recomp/ps1Recomp ...`, `scripts/install_decomp_bridges.py ...`
   (exact arguments: upstream `scripts/build_alpha.sh`). Result: 160 files, 27,688 functions.

## Windows (cross-compiled)
`python3 scripts/build_windows.py --jobs 5`, then `python3 scripts/package_windows.py OUTPUT`. 17 minutes.
After a renderer change: `ninja -C build-windows ps1Runtime`, about 3 minutes.

## Steam Deck (AppImage)
Kit in `~/mgs/deck`, all verified by SHA-256: Steam Runtime 4 *Platform* sysroot 4.0.20261021.265997 (the
1 GB SDK is not needed), appimagetool 1.9.1, type2-runtime 20251108. Configure with
`-DMGS_ABI_LIBRARY_DIR=<sysroot>/usr/lib/x86_64-linux-gnu`, build `ps1Runtime mgsFrontend`, then
`scripts/package_alpha.py` and `scripts/package_portable.py appimage`.

## HD Snake model (local only)
In WSL, with numpy and Pillow, from the project folder:
```
python3 shared/asset-converter/tts_extract.py <Twin Snakes disc 1 image> r_sna assets-local/derived/tts_r_sna
python3 shared/asset-converter/fit_snake.py ~/mgs/mgsone-recomp/scripts assets-local/derived/mgs1-cache \
  assets-local/derived/tts_r_sna/0AF7A622.bin assets-local/derived/tts_r_sna/13413AA8.bin \
  assets-local/derived/hd/snake.mgshd assets-local/derived/hd/fit.png
```
Copy it to `userdata/hd/` (Windows package) or next to the AppImage.

Generated code and builds contain the game's own code: never publish them. Use 4 jobs at most; this PC ran
out of memory with more work alongside.
