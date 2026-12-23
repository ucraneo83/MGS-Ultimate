# COMPATIBILITY

Only what was actually tested.

| System | State |
|---|---|
| Windows 11, GTX 1650 | Boots, launcher, visible window, menus, opening, dock gameplay, radar, Codec, pause, state save and load, clean exit |
| Linux build in Ubuntu (WSL) | AppImage: no game data inside, imports both discs into a fresh profile, 3,000 frames through the launcher with system or bundled libraries, launcher picture, HD picture at 720p (software driver). 1,391 unit tests passed, 31 skipped |
| Steam Deck | **Candidate built, never run on a Deck** |

Needs GLIBC 2.38 and GLIBCXX 3.4.32 or newer.

Not tested yet anywhere: a real controller, speakers, a Codec save, and everything after the dock.
