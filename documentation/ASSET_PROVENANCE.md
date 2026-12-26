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
| C | Twin Snakes disc 2, revision 0 | yes, since 2026-12-25: GGSEA4, disc 2, RVZ, every block sound |

## Provenance log (SHA-256)
```
af59d9b247489d4bb4be4da30b5cdd1d236d0d2052b78dd3cd14b8656578e141  mgs-psx/disc1/Metal Gear Solid (USA) (Disc 1).bin  705,614,112
d213ea8be0379c823d176ca3d23d59b9a3e1defe4ddf2c55d79a6753caaaba94  mgs-psx/disc2/Metal Gear Solid (USA) (Disc 2).bin  731,911,824
e3580d6471a6930995ad633c10f96f6d41a5ee96477daeba994c5ca5ddc55870  twin-snakes/disc1/...The Twin Snakes (USA) (Disc 1).nkit.iso  1,304,332,288
b953baece48fb410d210eefe42fc3fb918a0ba2de4fcab6790e1a3f75e104f7b  incoming: Metal Gear Solid (USA) (Disc 1).zip
aa25db27a170c43d39e0c4e7ca17b317e6c9357116f9ab74a0ed70a62f535a53  incoming: Metal Gear Solid (USA) (Disc 2).zip
5c49b51d6bead0b6ff61e5a0d155d18be7f9484d2f25323b8abbcd0ccdba52af  twin-snakes/disc2-damaged/...The Twin Snakes (USA) (Disc 2).rvz  1,296,455,148
3eb664830b9236da4db9c41e0be1a6278d2d61f1a3dbd4b558368f3578b3080f  twin-snakes/disc2/...The Twin Snakes (USA) (Disc 2).rvz (complete)  1,295,677,896
63aae4740b041d823e3d91802efe5aaab029ea5aaa6982733fbe82ae1ca3f0aa  incoming: ...The Twin Snakes (USA) (Disc 2).zip
f6af6fc1148ab7adb6066d71bf817599c127759f37cac6c70da7bfd82fba1ebe  incoming: Metal Gear Solid_ The Twin Snakes.zip.7z
```
Derived, local only: `derived/hd/characters.mgshd`, SHA-256
e4b1aeab0c4f89c1b400229d58643940ee5603d2fad09d12cfeb35c82a909afd, made by `hd_cast.py`
from Twin Snakes discs 1 and 2 (groups and model numbers in its tables `CAST`, `MACHINES`, `WEAPONS`, `POSED` and `LIMBS`) and MGS1 disc 1 (joints, and a few kept pieces).

Derived, local only: `derived/hd/rooms.mgshd`, SHA-256 d177610993005ec9c920826786dcb5f31b7f7543f60378f38de9b9bcc10af93b, made by `hd_rooms.py` from Twin Snakes discs 1 and 2
and saved states of MGS1 disc 1 (light, a few kept surfaces).

Disc 2 of Twin Snakes came from the owner's Drive on 2026-12-24 with a gap, and whole on 2026-12-25; `stage.dat`, `demo.dat`, `movie.dat`, `vox.dat`,
`codec.dat` and `face.dat` are the same in both. `derived/twin-snakes-disc2.iso` is unpacked from it with `rvz_to_iso.py`, fillers and damaged blocks as zeros.
MGS1 discs 1 and 2 hold the same 859 models, so disc 2 adds no original model that still needs an HD version.

Extracted images are marked read-only. Everything derived from them goes to `assets-local/derived/`.

## Rules
- Never commit, upload, or publish any file under `assets-local/`, `builds/`, `patches/*` outputs.
- Keep originals read‑only; checksum before and after any copy.
- Patches we produce must be reversible (PPF/xdelta/BPS against a recorded original hash).
