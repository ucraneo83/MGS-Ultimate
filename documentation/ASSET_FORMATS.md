# ASSET FORMATS

Only what was checked on the owner's own discs. All Twin Snakes numbers are big-endian.

## MGS1 (PSX): KMD model
Read by upstream `scripts/mgs_assets.py`. Rigid parts with a parent and a joint; seam vertices borrow a vertex of the
parent. Normals point **inward**. Snake in his sneaking suit is cache asset 1974 (16 parts, 341 faces, stage `init`).
Other bodies: 370 at the dock (diving hood), 371 mid-change in the lift film, 9671 and 18023 (stages `s10a`, `s10ar`),
18649 (tuxedo).

## Twin Snakes: model (`k`, id 0x0A......)
Reader: `shared/asset-converter/tts_model.py`. A descendant of KMD: one mesh per bone, same rest pose, same axes.

| Offset | Content |
|---|---|
| 0x04, 0x08 | number of bones, number of meshes |
| 0x0C | id of the texture archive |
| 0x40 | u16 counts: ?, positions, normals, texture coordinates |
| 0x4C, 0x5C | offsets of bone blends, positions, normals, coordinates; and the base they are relative to |
| 0x60 | bones, 0x40 bytes each: 0, parent, joint relative to parent, joint in the model, bounding box |
| base+0x14 | meshes, 0x48 bytes each: draw groups at +0x38, bone at +0x3A, group table at +0x44 |

- Group (0x24 bytes): flags; texture ids for **relief, colour, gloss**; strip count; node table; strip table.
- Strip (0x20 bytes): lists of positions, nodes, normals, two tangents, bone-blend palette, palette index per corner.
- A node is a u16 texture-coordinate index. Coordinates are 1/4096. Positions are whole units in the rest pose.
- A **bone blend** is 8 bytes: four weights adding up to 128, four bones (255 = unused). `kmy2obj` lists this block as
  unknown.

Snake in play is `stage.dat` group `r_sna`, model 0AF7A622: 21 bones, 23 meshes, 3,028 triangles.

## Twin Snakes: texture archive (`t`, id 0x13......)
Count at 0x10, offset of a standard GameCube **TPL** file at 0x18, then records of 0x80 bytes from 0x20 (id at +0x10,
image number at +0x1C). Formats seen: C8, C4, RGBA8, CMPR.

## Our HD model file (`.mgshd`)
Written by `shared/asset-converter/fit_snake.py`, which describes the layout. It contains game data: it stays on the
owner's machines and is never committed or uploaded.

## Not decoded
Twin Snakes motion (`MAR`) and cutscene (`demo.dat`) formats.
