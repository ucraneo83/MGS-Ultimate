# COMPATIBILITY

Only what was actually tested.

| System | State |
|---|---|
| Windows 11, GTX 1650 | Boots, launcher, visible window, menus, opening, dock gameplay, radar, Codec, pause, state save and load, clean exit |
| Linux build, input-only run without graphics | From the title through the dock, the lift and its films to control at the heliport, full health, no error |
| Linux build in Ubuntu (WSL) | AppImage: no game data inside, imports both discs into a fresh profile, 3,000 frames through the launcher with system or bundled libraries, launcher picture, HD picture at 720p (software driver). 1,396 unit tests passed, 31 skipped |
| Steam Deck | Runs on the owner's Deck (candidates up to 12, slightly below full speed at 720p; no report yet for candidates 14 to 17 |

Needs GLIBC 2.38 and GLIBCXX 3.4.32 or newer.

Not tested yet anywhere: a real controller, speakers, a Codec save, and everything after the start of the heliport.
