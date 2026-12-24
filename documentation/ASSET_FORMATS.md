# ASSET FORMATS

Only what was checked on the owner's own discs. All Twin Snakes numbers are big-endian.

## MGS1 (PSX): KMD model
Read by upstream `scripts/mgs_assets.py`. Rigid parts with a parent and a joint; seam vertices borrow a vertex of the
parent. Normals point **inward**. Snake in his sneaking suit is cache asset 1974 (16 parts, 341 faces, stage `init`).
His outfits, all with the same 16 joints (within 6 units):

| Assets | Outfit | Where |
|---|---|---|
| 1974 | sneaking suit | from the lift on |
| 370, 2475 | hood, goggles, vest | playable at the dock |
| 371, 18647 | hood, goggles, no vest | lift film |
| 368, 18645 | vest, bare head | not seen in play yet |
| 369, 18646 | hood, goggles, vest, swim fins | arrival at the dock |
| 367, 18644, 19147 | the same with breathing mask | under water |

Not replaced: 9671 and 18023 (stages `s10a`, `s10ar`), 18649 (tuxedo).

## MGS1: films and voices (`DEMO.DAT`, `VOX.DAT`)
Reader: `shared/cinematic-tools/mgs_stream.py`. A stream starts on a sector and is a run of chunks: type (1 byte), size with these four
bytes (3 bytes), data. `10` announces a kind, `02` sound header (rate 0x0C00 = 33,075 Hz, 1 or 2 channels), `01` PS1 ADPCM (stereo: first
half of each chunk left, second half right), `03`/`04` subtitles, `05` one film frame (30 a second), `F0` end.
- Subtitles count quarters of the sound clock, 24.61 a second. Entry: u32 step to the next, start, length, 0, text.
- First frame record: u32 0, frames, maps, models, offset of the maps, offset of the models; per model 20 bytes, file id at 8.
- In memory (USA): film actor function `8007c024`, frame at +44, first record at +48; current subtitle block at `800baaa8`.

## MGS1: several models in one file (`KMDa`)
u32 magic, count, offset of the shared data - 16, its size; then per model u32 file id and a KMD header with its parts. The loader sets the
top bit of normal indices at seams, which single models have on the disc.

## Twin Snakes: face bones
Film models have 53 bones: 21 head, 22-25 lower lip, 34-35 upper lip, 36-37 corners, 42 jaw, 26-27 and 45-52 lids and lashes, 28-33 brows. The game's
own models have 21 bones and the same head in the same place; a film model's id is often the game's + 0x109.

## Twin Snakes: model (`k`, id 0x0A......)
Reader: `shared/asset-converter/tts_model.py`. A descendant of KMD: one mesh per bone, same rest pose, same axes.

| Offset | Content |
|---|---|
| 0x04, 0x08 | number of bones, number of meshes |
| 0x3E | u16 number of meshes in the table below; use this one (rooms have more meshes than nodes) |
| 0x0C | id of the texture archive |
| 0x40 | u16 counts: ?, positions, normals, texture coordinates |
| 0x4C, 0x5C | offsets of bone blends, positions, normals, coordinates; and the base they are relative to |
| 0x60 | bones, 0x40 bytes each: 0, parent, joint relative to parent, joint in the model, bounding box |
| base + u32 at base+0x10 | (0x14, more in rooms, where a list of nodes comes first) meshes, 0x48 bytes each: draw groups at +0x38, bone at +0x3A, group table at +0x44 |

- Group (0x24 bytes): flags; texture ids for **relief, colour, gloss**; strip count; node table; strip table.
- Strip (0x20 bytes): lists of positions, nodes, normals, two tangents, bone-blend palette, palette index per corner.
- A node is a u16 texture-coordinate index. Coordinates are 1/4096. Positions are whole units in the rest pose.
- A **bone blend** is 8 bytes: four weights, four bones (bone 255 = unused); the used weights add up to 128. `kmy2obj` lists this block as
  unknown.

Snake in play is `stage.dat` group `r_sna`, model 0AF7A622: 21 bones, 23 meshes, 3,028 triangles. At the dock he is
group `area01a`, model 0AA5346D (textures 13A5346D). The breathing mask is group `r_open`, model 0AB57FCE. All share one
skeleton; film versions add 32 face bones below the head. No swim fins were found in the groups of the opening, the
dock and the lift.

## Twin Snakes: texture archive (`t`, id 0x13......)
Count at 0x10, offset of a standard GameCube **TPL** file at 0x18, then records of 0x80 bytes from 0x20 (id at +0x10,
image number at +0x1C). Formats seen: C8, C4, RGBA8, CMPR.

Mesh group flag 0x1000 means "drawn with the alpha of its texture" (hair, lashes, lenses, badges). Without it, alpha
holds something else and must be ignored. A strip without a list of nodes or normals (offset 0)
uses its list of positions for them. Bone numbers past the end of the
bone list are small helper bones; they follow the body part of their mesh. Exception: film models with 53 bones number 17
finger bones per hand from there: 53-69 right, 70-86 left (`nja_dmo`, 21 bones: 21-37 and 38-54).

## Our HD model file (`.mgshd`)
Written by `shared/asset-converter/hd_cast.py`, which describes the layout. It contains game data: it stays on the
owner's machines and is never committed or uploaded.

Twin Snakes machines often have no bone list: each mesh then names its parent mesh, and vertices are already in place.

## Not decoded
Twin Snakes motion (`MAR`) and the movement records of its films.

## Twin Snakes: films (`demo.dat`)
Reader: `shared/asset-converter/film_cast.py`. Each film starts on a 0x800 border with a record of 16 bytes. Records are u32
kind, u32 size. A record of kind 2 can hold a zlib stream (after u32 length and packed size): the setup, a list of entries (u32
kind, u32 size). Entry 0x80000004 puts a model on stage; its id is the word at 0x1C. Both discs start with the same 31 films.
