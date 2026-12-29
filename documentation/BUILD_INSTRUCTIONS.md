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

The finished program asks for glibc 2.38 and GLIBCXX 3.4.32, because it is linked against Steam Runtime 4. An older Linux cannot start it.

## Tests of the menu and the flash filter
`PS1_HOST_MENU_TEST="folder;Escape,wait,shot:menu,Down,Return,shot:page"` presses keys in the running game as if they were real and writes pictures of the window, also of a hidden one.
`PS1_FLASH_GUARD_LOG=file` writes the brightness of each picture as drawn and as shown while the switch is on. `MGS_FRONTEND_TEST_PAGE`, `_FRAMES` and `_CAPTURE` make a picture of a page of the launcher.

## HD characters (local only)
In WSL, with numpy and Pillow, from the project folder (about 6 minutes for all):
```
OPENBLAS_NUM_THREADS=1 python3 shared/asset-converter/hd_cast.py ~/mgs/mgsone-recomp/scripts \
  assets-local/derived/mgs1-cache "<Twin Snakes disc 1 image>|<disc 2 image>" assets-local/derived/hd/characters.mgshd \
  assets-local/derived/hd/preview [names, to make only those again]
```
The speech of the films comes first (2 minutes); its result is taken into the model file:
```
python3 shared/cinematic-tools/mgs_speech.py <DEMO.DAT of disc 1> <DEMO.DAT of disc 2> assets-local/derived/hd/speech.bin
```
`mgs_disc.py <disc.bin> /MGS/DEMO.DAT <output>` takes DEMO.DAT from a disc image.

Each preview picture shows original, HD front and back, both sides, and both laid over each other.
Copy the file to `userdata/hd/` (Windows package) or next to the AppImage.

Generated code and builds contain the game's own code: never publish them. Use 4 jobs at most; this PC ran
out of memory with more work alongside.
