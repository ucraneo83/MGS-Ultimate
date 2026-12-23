# ASSET PROVENANCE

All game assets are owner‑supplied from lawfully‑obtained copies, kept under `assets-local/`
(git‑ignored) and **immutable** — every modification happens on a working copy elsewhere. Record a
SHA‑256 and source for each original here before processing it.

## Sources stated by the owner (2026-12-23)
- MGS1 PSX discs, US and Integral: owned. Integral is reference only.
- The Twin Snakes, 2-disc GameCube set: owned.
- MGS Master Collection (Steam): installed at `D:\SteamLibrary\steamapps\common\MGS1`, reference.

The three archives below were supplied by the owner through their own Google Drive on 2026-12-23.
How each image was dumped is not recorded; the Twin Snakes image inside its archive is dated 2019-11-27.

## Status
| Branch | Needed | Have |
|---|---|---|
| B | MGS1 US v1.0 disc 1 + 2, exact hashes | yes, both match mgsone-recomp's required SHA-256 |
| C | Twin Snakes disc 1, revision 0 | yes: GGSEA4, disc 1, revision 0, NKit v01 |
| C | Twin Snakes disc 2 | **missing** |

## Provenance log (SHA-256)
```
af59d9b247489d4bb4be4da30b5cdd1d236d0d2052b78dd3cd14b8656578e141  mgs-psx/disc1/Metal Gear Solid (USA) (Disc 1).bin  705,614,112
d213ea8be0379c823d176ca3d23d59b9a3e1defe4ddf2c55d79a6753caaaba94  mgs-psx/disc2/Metal Gear Solid (USA) (Disc 2).bin  731,911,824
e3580d6471a6930995ad633c10f96f6d41a5ee96477daeba994c5ca5ddc55870  twin-snakes/disc1/...The Twin Snakes (USA) (Disc 1).nkit.iso  1,304,332,288
b953baece48fb410d210eefe42fc3fb918a0ba2de4fcab6790e1a3f75e104f7b  incoming: Metal Gear Solid (USA) (Disc 1).zip
aa25db27a170c43d39e0c4e7ca17b317e6c9357116f9ab74a0ed70a62f535a53  incoming: Metal Gear Solid (USA) (Disc 2).zip
f6af6fc1148ab7adb6066d71bf817599c127759f37cac6c70da7bfd82fba1ebe  incoming: Metal Gear Solid_ The Twin Snakes.zip.7z
```
Derived, local only: `derived/hd/snake.mgshd`, SHA-256
b26984b513e050fea7c285aa774478f6847faea9a516412473a5b2eea2b41b3e, made by `fit_snake.py` from Twin Snakes disc 1
(`r_sna`: 0AF7A622, 13413AA8; `area01a`: 0AA5346D, 13A5346D; `r_open`: 0AB57FCE, 13A53576) and MGS1 disc 1 (joints of
cache asset 1974, swim fins of 369).

Extracted images are marked read-only. Everything derived from them goes to `assets-local/derived/`.

## Rules
- Never commit, upload, or publish any file under `assets-local/`, `builds/`, `patches/*` outputs.
- Keep originals read‑only; checksum before and after any copy.
- Patches we produce must be reversible (PPF/xdelta/BPS against a recorded original hash).
