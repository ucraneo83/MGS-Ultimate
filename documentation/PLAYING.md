# PLAYING

Metal Gear Solid (1998, USA v1.0) running natively through `mgsone-recomp`. This is the unmodified
upstream alpha plus one fix of ours (HD at 1080p and 1440p). No HD models yet.

## This PC
Start `builds\windows\MGS-Recomp\MGSRecomp.exe` and choose **PLAY**. The discs are already imported
and the resolution is set to 1080p in a window. Saves and settings live in `userdata` inside that folder.

| PlayStation | Keyboard | | PlayStation | Keyboard |
|---|---|---|---|---|
| D-pad | arrows | | L1 / R1 | Q / W |
| Cross | Z | | L2 / R2 | E / R |
| Circle | X | | Start | Enter |
| Square | A | | Select | Backspace |
| Triangle | S | | | |

Controllers work too. Esc or a right-stick click opens the pause menu, F11 toggles fullscreen,
F5 / F9 save and load a quick state.

**Save through the Codec (140.96), as in the original.** Quick states can stop loading in a later build.

## Steam Deck
1. In Desktop Mode, copy `builds\steam-deck\MGS-Recomp-x86_64.AppImage` and the two folders
   `assets-local\mgs-psx\disc1` and `disc2` (a `.cue` and a `.bin` in each, 1.4 GB together) to the Deck.
2. Right-click the AppImage > Properties > Permissions > allow running as a program.
3. In Steam: Add a Non-Steam Game > browse to the AppImage. In its Properties, set the launch options to
   `--big-picture`, and pick the **Gamepad** controller layout.
4. Start it, import disc 1 and disc 2, set the resolution to **720p**, then **PLAY**.
5. The disc copies from step 1 can be deleted after the import; the game keeps its own.

If the AppImage does not start, the Windows ZIP can be tried through Proton in the same way.

### Deck checklist
Upstream has never tested on a real Deck, so each answer is new information.
- [ ] The launcher opens in Gaming Mode and can be used with the buttons only.
- [ ] Both discs import.
- [ ] The opening plays with sound, and speech matches the picture.
- [ ] Snake moves with the D-pad and the stick, and the camera follows.
- [ ] Speed feels right outdoors at the heliport. Note the FPS from the Steam overlay.
- [ ] The Codec opens and its text is readable.
- [ ] A Codec save survives closing and reopening the game.
- [ ] Sleep and wake: picture, sound and controls all return.

For any fault: where it happened, what you did just before, and a screenshot (Steam + R1).
The launcher's support menu can export a diagnostics file.

## Good to know
- The second half of the opening runs slowly and its sound may break up. Start skips it. Gameplay at the dock runs at
  full speed.
- Close heavy programs before playing.
- On a GTX 1650 use 1080p. 4K is too heavy for it.

## Not confirmed to work
Upstream has not verified complete boss fights, the jeep chase or a full playthrough.
