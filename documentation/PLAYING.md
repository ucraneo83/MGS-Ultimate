# PLAYING

Metal Gear Solid (1998, USA v1.0) running natively through `mgsone-recomp`. This is the
upstream alpha plus our fixes and optional HD characters.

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
F5 / F9 save and load a quick state. Buttons and keys can be changed under **Settings - Controls**.

**Settings** (launcher and pause menu): up/down moves, left/right changes, A opens, B goes back. What is changed is kept without saving.
Under **Accessibility** is **Reduced flashing**, off unless you switch it on: fast flashes of the whole picture become softer. It lowers the
risk for people who are sensitive to flashing light, it cannot rule it out. While the whole picture flickers fast, it nearly stands still for that moment.

**Save through the Codec (140.96), as in the original.** Quick states can stop loading in a later build.

## HD characters
The people of The Twin Snakes inside the original game. Switch them with **HD characters** under
**Settings - Game options** in the launcher (without the file it says so); it applies at the next start.

- Snake in all his outfits, Meryl, Otacon, Liquid, Ocelot, Mantis, Wolf, Raven, the Ninja, Baker, the DARPA chief, every
  kind of soldier, and the men in the submarine.
- Wolves, ravens, the tank, the helicopter, Metal Gear REX, the submarine, gun cameras and mice.
- Snake's weapons, his goggles and gas mask, the guards' rifles, Ocelot's revolver and the Ninja's sword.
- People who lie or sit (Meryl, Wolf, Liquid in the helicopter), the parked tanks, cameras, and the furniture in Mantis's
  and Otacon's rooms.
- Stealth camouflage and thermal goggles show the original bodies.
- This PC already has the file. On the Deck, put `builds\steam-deck\characters.mgshd` (and `rooms.mgshd`) in the same folder as the
  AppImage and keep its name; the old `snake.mgshd` can be deleted. **Always copy both files together:** the model file of 2026-12-24, late evening,
  needs Deck candidate 12 or later. It is game data from your own disc: do not share it.

## HD rooms
The rooms of The Twin Snakes in the light of the original, since Windows candidate 18 and Deck candidate 19. This PC has the file. On the Deck, put
`builds\steam-deck\rooms.mgshd` beside `characters.mgshd` and the AppImage. Without it the original rooms show. **HD characters** and **HD rooms** in the launcher are two switches of their own; PLAY takes them as they are shown.
Walls to bump into, guards and cameras are the original's, so here and there a crate looks lower than it is.

## Steam Deck
1. In Desktop Mode, copy `builds\steam-deck\MGS-Recomp-x86_64.AppImage` and the two folders
   `assets-local\mgs-psx\disc1` and `disc2` (a `.cue` and a `.bin` in each, 1.4 GB together) to the Deck.
2. Right-click the AppImage > Properties > Permissions > allow running as a program. **Again after every new copy**, or it will not start.
3. In Steam: Add a Non-Steam Game > browse to the AppImage. In its Properties, set the launch options to
   `--big-picture`, and pick the **Gamepad** controller layout.
4. Start it, import disc 1 and disc 2, set the resolution to **720p**, then **PLAY**.
5. The disc copies from step 1 can be deleted after the import; the game keeps its own.

If the AppImage does not start, the Windows ZIP can be tried through Proton in the same way.

### Deck checklist
- [ ] New on 2026-12-28, night (candidate 33, **only the AppImage is new**; allow running as a program again): the ride up in the lift: is the rail of the cage calm? Slats, gratings and railings anywhere: calmer than before? Is lettering still sharp enough? And **does it run as fast as before**? That could not be measured here.
- [ ] New on 2026-12-28, evening (candidate 32, **only `rooms.mgshd` is new**), all in the dock: the shot with the guard before the aisle to the lift: is the line across the picture gone? The crane from above: one plain beam without grey panels? By the lift door: nothing
  hanging above the wooden crates? The puddles by the lift and by the forklift: do they mirror the lamp and the lift's front? The forklift close up: is its frame calm enough?
- [ ] New on 2026-12-28, later still (candidate 31, **only `rooms.mgshd` is new**): the dock under water as Snake arrives: do the lamps in the pool's walls shine? And from the landing in play: do they glow under the water, and does the water look
  right to you without Twin Snakes' reflections?
- [ ] New on 2026-12-29, later (candidate 35, **only the AppImage is new**; allow running as a program again): the menus in the colours of the title screen: can they be read well on the Deck? Reduced flashing on: does anything look wrong in ordinary play (fades, doors, menus, cuts)?
- [ ] New on 2026-12-29 (candidate 34, **only the AppImage is new**; allow running as a program again): the new menus in the launcher and in the pause (right stick click): can everything be read on the Deck's screen, does the stick move through them well? Settings - Controls - Change the buttons:
  give one action another button and play. Reduced flashing on: does an explosion look calmer, does anything look wrong? Put the Deck to sleep in the middle of the game and wake it: do picture and sound go on?
- [ ] New on 2026-12-28, later (candidate 30, **only the AppImage is new**; allow running as a program again): the heliport, the helicopter with the guard in the blue coat before it: is the hull clear now, with the wind only on the ground?
  Does the same show anywhere else, with smoke or steam before a person or a machine?
- [ ] New on 2026-12-28, afternoon (candidate 29, **all three files are new**: AppImage, `characters.mgshd`, `rooms.mgshd`; allow running as a program again): the opening: does the small camera on the pod stay on its rail while
  it moves? Arriving under water at the dock: are the black shapes gone? The lift coming down with Liquid: does it still come through the shaft's wall? The gear Snake leaves at the lift: can it be seen well now?
  If the line in the middle of the pan over the dock is still there, a photo of that moment helps.
- [ ] New on 2026-12-28, morning (candidate 28, **AppImage and `rooms.mgshd` are new**, `characters.mgshd` stays; allow running as a program again): the dock: does the water move calmly, is the pipe by the landing whole, does the siren by the lift hang free, do
  containers keep their sides close up? The pod: smooth pictures instead of blocks? The lift film: the puddles. Do the two boxes HD characters and HD rooms work each on their own? Then wherever you get to: does something hang in the air, is something missing, does a film flash?
  The place and a photo help most. And the speed: the rooms hold up to a quarter more triangles.
- [ ] New on 2026-12-28 (candidate 27, **AppImage and `characters.mgshd` are new**, `rooms.mgshd` stays; allow running as a program again): the rooms of Twin Snakes from the dock on. Opening: the submarine, the round screen of the sailor's console,
  the camera on the vehicle's nose. Dock: the rings on the water, the guards' hands on their rifles. Do other films still flash? In the rooms: does Snake stand on the floor everywhere, does something hang in the air?
- [ ] New on 2026-12-27, late night (candidate 25, **only the AppImage is new**; allow running as a program again): the same as candidate 24 with a quicker first start. Does the first picture come quickly?
- [ ] New on 2026-12-27, night (candidate 24, **only the AppImage is new** if you already have candidate 23's `characters.mgshd` and `rooms.mgshd`; allow running as a program again): is the sound free of small ticks and crackles, and do voices
  fit the lips, also after a loading pause?
- [ ] New on 2026-12-27, evening (candidate 23, **replace all three files together**: AppImage, `characters.mgshd`, `rooms.mgshd`; an older AppImage refuses the new characters; allow running as a program again): do films still flash?
  Meryl's face, hair and shut eyes; Wolf's hair and her death in the snow, the trees there; Liquid on REX without the beam before him; the electrified floor before the laboratory; Snake's white dot in the middle of the radar, black all round the
  sniper scope; the climb down the tower. Is the speed still right now that the soft shading is there in every picture?
- [ ] New on 2026-12-27 (candidate 22, **copy all three files**: AppImage, `characters.mgshd`, `rooms.mgshd`, and allow running as a program again): the launcher must say 'HD characters and HD rooms found'. Is the dock in Twin Snakes' pictures? The soldier with Liquid at the lift, Wolf's last film, trees, fences and railings from all sides, Liquid on the balcony before REX, the film on REX's wreck. Is the speed still right at the heliport and in the snow?
- [ ] New on 2026-12-26, night (**only `rooms.mgshd` is new**; with candidate 21's AppImage): the walkway of tower A with the helicopter, the film with Meryl in the ladies' room, the cell with the dead DARPA chief, Otacon's films, Baker's film.
- [ ] New in candidate 21 (**copy the AppImage and `rooms.mgshd`**, `characters.mgshd` stays; allow running as a program again): no black slits beside closed doors. Go through
  every door you meet: does it slide open cleanly, and does nothing stand in the doorway? Otacon's locker, and the exits of both towers.
- [ ] New in candidate 20 (**copy all three files**: AppImage, `characters.mgshd`, `rooms.mgshd`, and allow running as a program again): waves under water, the light at the surface, the
  control room of the submarine, the shadow of the diving gear, the helicopter film, the helipad's searchlights. Lean on walls everywhere: is Snake always fully visible?
- [ ] New on 2026-12-25, late night (**only `rooms.mgshd` is new**; AppImage and `characters.mgshd` stay): stairs of both towers, the lift, the jeep chase, the roof of the
  helicopter fight. Do Snake's feet stand on the steps, all the way up? Does something flicker on the roof?
- [ ] New in candidate 19 (**the AppImage and the new file `rooms.mgshd`**; `characters.mgshd` stays): the rooms of The Twin Snakes. Is the speed still right? Does
  a surface flicker, hang in the air or hide Snake? Do you walk through something, or stop at nothing? The place and a photo help most.
- [ ] New in candidate 18 (**only the AppImage is new**): the helicopter film without standstills, soft lamps at the heliport, the red lamp beside the dock's lift,
  title without stripes, the Codec in its right shape from the first picture on. Do you still see holes in the helicopter? A photo would help.
- [ ] New in candidate 17: HD people go white with the picture in the flash of an explosion. The model file is the one of candidate 16.
- [ ] New in candidate 16 (**copy both files**): no grey-blue veil over films, no standstill when a name appears in a film, nobody stays invisible, no bright steps or dark squares around
  breath and smoke, dust under the helicopter, REX's laser, Meryl lying at the end of the REX fight.
- [ ] New in candidate 15: the game should run at its right speed now (30 pictures a second), most of all outside and with many people.
- [ ] New in candidate 14: soft flashes and cuts in films, no panes in the snow, explosions on the tank, Otacon switching his camouflage off.
- [ ] New in candidate 13: no blue-grey surfaces or flashes in the films, guards with normal hips. Is the speed right? If not, try without **ambient
  occlusion** in the settings, and send the newest `session-...log` from the `logs` folder: it holds the speed of every minute.
- [ ] New in candidate 12: music and effects at the right speed and pitch, Snake free in the pod, eyes of the guards, light on the submarine,
  screens that do not flicker, no old model for a moment.
Upstream has never tested on a real Deck, so each answer is new information.
- [ ] The launcher opens in Gaming Mode and can be used with the buttons only.
- [ ] Both discs import.
- [ ] The opening plays with sound, and speech matches the picture.
- [ ] Snake moves with the D-pad and the stick, and the camera follows.
- [ ] HD Snake: hood and goggles at the dock, he changes in the lift, and his arms, hands and gun look right.
- [ ] HD guards at the heliport, then every new person you meet: body, hands and weapon look right, no missing parts.
- [ ] New on 2026-12-24, evening: logo, title and subtitles in their true shape, no blue stripes or ghosts in the opening, Snake
  free in his capsule, mouths that move with the voices (does anyone move his lips at another one's line?).
- [ ] New on 2026-12-24: the inside of the pod in the opening, the dock lift, the helicopter film, the jeep wrecks in the ending,
  Snake's eyes behind his goggles, the glass of the helicopter, soft hair and lashes, Meryl's face.
- [ ] Speed feels right outdoors at the heliport. Note the FPS from the Steam overlay.
- [ ] The Codec opens and its text is readable.
- [ ] A Codec save survives closing and reopening the game.
- [ ] Sleep and wake: picture, sound and controls all return.

For any fault: where it happened, what you did just before, and a screenshot (Steam + R1).
The launcher's support menu can export a diagnostics file.

## Good to know
- The opening used to run slowly in its second half. This is fixed in the build of 2026-12-23 13:37 (Deck candidate 2,
  Windows candidate 3). An older AppImage still has it: replace the file, your saves and imported discs stay.
- Snow and smoke cost much less since Deck candidate 7 / Windows candidate 8: compare the heliport on the Deck.
- Gameplay at the dock runs at full speed at 720p and 1080p on the GTX 1650 PC.
- Close heavy programs before playing.
- On a GTX 1650 use 1080p. 4K is too heavy for it.

## Not confirmed to work
Upstream has not verified complete boss fights, the jeep chase or a full playthrough.

## Authorship and credits
Only what this project adds was built with Claude, from Anthropic, under the maintainer's supervision: the patches, the tools in `shared/`, `tests/` and `tools/`, and the documents.
It stands on the work of others:

- [mgsone-recomp](https://github.com/coccofresco/mgsone-recomp) (GPL-3.0): the native game itself. Our patches in `patches/mgsone-recomp/` change its code and stay under the
  GPL-3.0; some of our tools load its scripts. It names its own sources (PS1Recomp, SwanStation, Rex and others) in its README and `packaging/THIRD_PARTY_NOTICES.md`.
- [mgs_reversing](https://github.com/FoxdieTeam/mgs_reversing) by FoxdieTeam: the decompilation we read to learn how the original draws its effects, doors, sound and films.
- [mgs-snakes](https://github.com/gminustwo/mgs-snakes) (MIT): its notes describe the archives of The Twin Snakes, which `tts_extract.py` reads.
- [kmy2obj](https://github.com/gdkchan/kmy2obj) by gdkchan: first described parts of the model format which `tts_model.py` reads.

All of them keep their own authors and licences. The games and their data belong to their owners and are not included.
