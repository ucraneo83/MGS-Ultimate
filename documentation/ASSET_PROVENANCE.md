# ASSET PROVENANCE

All game assets are owner‑supplied from lawfully‑obtained copies, kept under `assets-local/`
(git‑ignored) and **immutable** — every modification happens on a working copy elsewhere. Record a
SHA‑256 and source for each original here before processing it.

## Owner‑stated sources (2026‑12‑23)
- **MGS Master Collection (Steam)** — downloading to `D:\SteamLibrary`. Lawful reference copy.
- **Twin Snakes (GameCube)** — owner dumping the 2‑disc set next. → Branch C input (`mgs-snakes`).
- **MGS1 original PSX discs** — owner owns both **US (SLUS‑00594/00776)** and **Integral (SLPM, JP)**.
  → Branch B uses the **US SLUS** discs (the only region `mgsone-recomp` accepts). Integral is kept as
  reference only (no native Integral target now that Branch A is dropped).

## What each branch needs (checklist)
| Branch | Needed | Format | Have? |
|---|---|---|---|
| B | MGS1 US disc 1 + 2 | MODE2/2352 BIN/CUE (SLUS‑00594/00776) | US discs owned ✓ — dump pending |
| C | Twin Snakes disc 1 (+2) | ISO/RVZ (GGSEA4/GGSPA4/GGSJA4 rev0) | dumping now |
| B2 | TTS character models | from the TTS dump via kmy2obj | pending TTS dump |
| C4 | MGS1 audio cues | from MGS1 disc/Master Collection | pending |

## Provenance log (fill as files arrive)
```
# <file>  <sha256>  <source>  <date>  <notes>
```

## Rules
- Never commit, upload, or publish any file under `assets-local/`, `builds/`, `patches/*` outputs.
- Keep originals read‑only; checksum before and after any copy.
- Patches we produce must be reversible (PPF/xdelta/BPS against a recorded original hash).
