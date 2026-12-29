# CHANGELOG

## 2026-12-29, later - Slower flicker is calmed too, menus in the title's colours (Windows candidate 33, Steam Deck candidate 35, patch 0030; only the AppImage is new for the Deck)
- **Reduced flashing calms slower flicker as well.** The limit on each step let 3 to 10 flashes a second through, because the steps add up between two turns (found by the owner's other projects). Now the turns of the brightness are counted, each colour by itself, and while there were five within a second
  the picture is nearly held. Own code; the step limit stays that of `recomp_flash_guard` (Matthew Stanley, MIT). The light is measured from the squares of the colour values, so that a bright flash on a quarter of the picture counts too.
- **Measured:** white and black at 3 to 10 flashes a second on a simulated graphics device: the old filter let the brightness swing by 39 to 130 of 255, the new one by 24 at most. As a calculation outside the game, 2 to 30 flashes a second and 120 irregular flickers: at most 3 flashes in the worst second (8.5 before). Fades, cuts, doors
  and slow sirens come out as before. In eight scenes of the real game nothing was taken for flicker, and the old filter, fed with the same pictures, gives the same result except for up to three pictures after a state is loaded. **Limits:** see `KNOWN_ISSUES.md`.
- **The launcher and the pause menu wear the colours of the title screen**, copper on dark brown (contrast 4.5 to 1 or more, rows that cannot be used included).
- **The packed programs no longer name the PC account they were built on.** Compilers write source paths into them; the packers blank these and refuse a package which still holds the name.
- Tests: two of the filter on a simulated graphics device (the new one fails with the old filter), 133 of the game, 27 of controllers and menu, 217 of the launcher and tools (8 skipped). The pause menu worked through by scripted keys. A real NEW GAME to the dock with the packed Windows version (HD rooms entered: 2); the AppImage starts under
  Linux on a simulated graphics device and shows the HD rooms (the HD characters are too large for that device, as before). With the switch off the new program differs from the old one no more than the old one from itself: the runs meet other moments of the film. **Not tested on a Deck.**
- Files: AppImage 93,317,624 bytes, CRC32 6D169A45, SHA-256 b7d54967...; Windows program CRC32 CB581443. `rooms.mgshd` and `characters.mgshd` as before.
- Proved: the upstream source and all 30 patches give the built source, 88 files compared.

## 2026-12-29 - Settings in pages, buttons to choose, reduced flashing, rooms read again (Windows candidate 32, Steam Deck candidate 34, patches 0028 and 0029; only the AppImage is new for the Deck)
- **One layout for the launcher and the paused game**, the one the owner's projects share: Settings with Picture, Accessibility, Volume, Mute, Controls, Game options, Save states, Resume and Quit. Own code; only the arrangement follows the shared layout. Left out: Widescreen (the picture is always 16:9) and
  Reset (the program has none). The launcher keeps what is changed as soon as Settings is left; there is no "Save settings" any more.
- **Reduced flashing** (Accessibility, off unless chosen): limits how far the brightness of the whole picture may move from one picture to the next. The method is that of `recomp_flash_guard` by Matthew Stanley (recomp-ui, MIT), written anew for the graphics card. Changed by us: a great change long after the last one counts as
  a cut; the original method fades it. Off, none of it runs. **Limits:** the first step of a flash is only softened over two pictures, small flashing parts of the picture are not found, and it was measured, not judged by anyone who is sensitive to light.
- **Buttons can be given other places** in the launcher and in the pause menu, the keys in the launcher. The cross, the stick and the right stick's click (menu) stay.
- **What is changed in the pause menu is kept** for the next start: volume, mute, full screen, reduced flashing.
- **Behind the pause menu the last finished picture stays.** The console's coarse one was shown there.
- **Rooms are read again** if their file cannot be read for a moment (up to about 6 seconds, in the background); damaged data is still refused, and the log tells the two apart. The answer to one start of three in which the rooms of `s08b` were called damaged; whether that was the cause is not known.
- **Patches 0019 to 0026 can be applied as written in the build instructions.** Their headers named the old file wrongly and `git apply` refused them. Only headers changed. Proved: the upstream source and all 29 patches give the built source, 87 files compared.
- Tests: rooms (fails on the old program, passes on the new one), 133 tests of the game, 27 of controllers and menu, 33 of the launcher. A strobe of black and white, 15 times a second, on a simulated graphics device: steps of more than 220 of 255 become 13 at most, and the picture settles exactly. In twelve scenes of the real game no picture
  below the limit was changed; the hardest step in the Ninja's film went from 202 to 44 of 255. No film tried flashes faster than twice a second. Switched off: five of seven pictures the same dot for dot as before, two at another moment of the film (the old program differs from itself as much). The pause menu was worked through by scripted keys in the running game. A real NEW GAME to the dock with the installed Windows version (HD rooms entered: 2) and a film with it, without errors; the AppImage starts under Linux on a simulated graphics device and shows the HD rooms (the HD characters are too large for that device, as before).
- Files: AppImage 93,321,720 bytes, CRC32 6B9A067E, SHA-256 725af083...; Windows program CRC32 5A8EE4D5. Packed for the first time as `MGS-Ultimate-SteamDeck.tar.gz` (it keeps the permission to run) and `MGS-Ultimate-Windows.zip`, each with a README, a list of what to try and the licences. `rooms.mgshd` and `characters.mgshd` as before.

## 2026-12-28 - No shimmer on fine edges: every drawn line counts, and edges are smoothed (Windows candidate 31, Steam Deck candidate 33, patch 0027; only the AppImage is new for the Deck)
- **"Texture flicker on the wall when climbing on the elevator"** (owner). The wall was steady; the rail of the lift's cage before it broke up into dots which jumped while it moved. Two surfaces in one place and the border of the rail's picture were looked at first and were not it.
- **Lines were dropped.** At 720p the scene is drawn with 896 lines and the screen shows 720; the last step took the nearest one and left out every fifth. Each line of the screen is the mean of what it covers now. This concerns the whole game, the picture's lettering too; compared before and after only in the lift.
- **Edges are smoothed** (new, the console and the game before had nothing of the kind): along an edge of the scene the dots are averaged, never across it; the idea is that of FXAA by Timothy Lottes, the code is our own. Letters, the radar, menus and the Codec are left out. What belongs to the scene is marked
  in the picture's unused fourth value, so that it also works below a light which covers the whole picture, as the red one in the lift does.
- Seen in the ride up, the same places before and after, dot by dot: the rail's lower edge is a steady line, with and without the red light. The last step to the screen takes 0.3 ms a picture on this PC, as before within the measurement's spread. **Not measured on a Steam Deck.**
- Tests: a real NEW GAME to the dock (HD rooms entered: 2) and the installed Windows version in a film and in play, without errors; title, menu, Codec, subtitles and radar looked at enlarged: sharp. The game program is unchanged (SHA-256 2e5f48c6...), six graphics programs are new. The AppImage's 33 graphics programs are the same bytes as the tested ones;
  it starts under Linux on a simulated graphics device and shows the HD rooms (the HD characters are too large for that device, as before).
- AppImage: 93,092,344 bytes, SHA-256 cf95004e...; `rooms.mgshd` (14c73cd9...) and `characters.mgshd` (bc6f22fc...) as before.

## 2026-12-28 - The dock: line, crane, floating box, puddles, forklift (Windows candidate 30, Steam Deck candidate 32; only `rooms.mgshd` is new)
What the owner saw in the dock, and what was found beside it. Each was traced to the surfaces which cause it; how it was looked at again stands under tests.
- **"Weird line at the center of the camera"**: in the shot in which a guard looks down the aisle to the lift. The camera glides along the railing round the pool, over a thick beam and into a gap which the original has in the middle. Twin Snakes' railing has no gap, and
  our rule for what stands before a film's camera had taken its front away and left the thin upper face: a line across the whole picture. In the film's stage (`d00a`) the railing is whole again and has the original's gap, with closed ends.
- **Grey panels in the crane's beam**: two cranes in one place. Twin Snakes' is a closed box beam; the original's lattice beam around it had been kept together with the stone vault. The lattice is gone in both stages. The beam is solid now, which the original's is not.
- **"Floating box" by the lift**: the original has containers of 1750 there, Twin Snakes wooden crates of 1000. The old lid and the side at the aisle still hung above them. Gone in both stages.
- **The opaque puddles**: the original's floor has holes there, and under it hang a mirrored lamp with its glow, walls and the front of the lift. Our floor went on below Twin Snakes' puddles and hid it. By the lift and by the forklift floor and water are one picture now, see-through
  where it is wet. What is mirrored is the original's; Snake is not, as on the console. The third puddle, by the pool, has nothing below it in the original and stays as it was.
- **Flicker**: a crate in the same shot, the wall beside the landing and a ledge under the vault lay 0 to 3 units from a new surface. They are moved apart. The crate was seen to flicker and is calm now; the other two were found by measuring.
- **The forklift's frame**: the bare cream spots of its worn edges are toned down.
- Tests: a real NEW GAME to the dock with the installed files (HD rooms entered: 2), the installed Windows version in a film and in play without errors. The film of the arrival and both puddles seen beside the console's pictures, the puddles from the game's own camera in play. The crates by the lift: in the game from above (the lid
  is gone), from the angle of the owner's photo only in a drawing of the finished room. The forklift's calmer frame: in the game only from right before it, whole only in a drawing. The programs are those of candidates 28 and 30.
- `rooms.mgshd`: 241,832,480 bytes, SHA-256 14c73cd9...; AppImage (2729bb76...) and `characters.mgshd` (bc6f22fc...) as before.

## 2026-12-28 - Correction: the walks round the dock of candidates 29 and 31 did not happen
- The test walk looks up Snake's place in memory once, at its first stop. In these two runs that was during the Codec call, and he never left the landing: every picture shows the landing. So the dock of those two versions was seen in play only there;
  the rest of it in the films of the arrival and the lift. A walk begun after the call (`WAIT=4600`) moves him; done so far for the corner with the forklift and the lift door, where the room looked right.

## 2026-12-28 - The lamps of the dock's pool shine under water (Windows candidate 29, Steam Deck candidate 31; only `rooms.mgshd` is new)
- **"The dim lamps under water"** (owner). They were not lamps. Between the quay and the water line Twin Snakes has no walls at all, only painted mirror images of the dock, its way of showing reflections on its own water. Seen from below in the
  film of the arrival they stood where the original has a tall wall with bright lamps, and the lamps painted on them are dark.
- Below the quay both stages of the dock are the original's now (`dry=-30` in `d00a` and `s00a`): the pool which the game waves, with its lamps, under the original's water. Seen beside the console's pictures: under water the lit wall is
  there; from above, in the film and in play, the lamps glow under the surface as on the console. The new pool of candidate 28, which waved itself, is gone with this; so are Twin Snakes' reflections of the dock in the water.
- Tests: a real NEW GAME to the dock with the installed files (rooms entered: 2), the installed Windows version in a film and in play without errors, the landing and the water beside it in play. The programs are those of candidate 28 and 30.
- `rooms.mgshd`: 240,529,628 bytes, SHA-256 0c24578f...; AppImage (2729bb76...) and `characters.mgshd` (bc6f22fc...) as before.

## 2026-12-28 - The rotor's wind no longer lies across the helicopter (Windows candidate 28, Steam Deck candidate 30, patch 0026; only the AppImage is new for the Deck)
- **"A particle makes the helicopter's texture behind it disappear"** (owner, at the heliport, with a photo). Found in the shot with the guard in the blue coat before the helicopter: white bands of the rotor's wind lay across the lower hull and over
  the guard. The wind rings are one of four effects that lie on the ground and are therefore not tested against what is before them, or the ground they lie on would hide them. So they were drawn over everything, the hull included. The console
  does the same, but there it reads as haze. They are tested now with a margin of 500 to 900 units: the ground does not hide them, a hull well before them does. Seen in the film, before and after: the hull and the guard are clear, the wind stays on
  the ground round them. The film of the helicopter at the tower's roof looks as before.
- Our earlier note that this was the original's own and unchanged is overtaken by this entry.
- Tests: a real NEW GAME to the dock with the installed files (rooms entered), the installed Windows version in a film and in play without errors; the AppImage's 33 graphics programs are the same bytes as the tested ones, its launcher finds
  the HD files. The game program itself is unchanged (SHA-256 2e5f48c6...); four graphics programs are new. Not repeated: the start of the AppImage under Linux (same program, passed for candidate 29).
- AppImage: 93,088,248 bytes, SHA-256 2729bb76...; `characters.mgshd` (bc6f22fc...) and `rooms.mgshd` (f8889378...) as in candidate 29.

## 2026-12-28 - What the owner saw in candidate 28: dock, pod, lift (Windows candidate 27, Steam Deck candidate 29, patch 0025, new `characters.mgshd` and `rooms.mgshd`)
The owner played candidate 28 on the Deck and sent faults with photos. Each was looked for in recordings with every second picture, ours beside the console's.
- **Black shapes flickering under water at the dock.** Our fault, from candidate 28: the new pool waves with the game's water, and in the film of the arrival the camera dives into it. Its dark floor rose in jagged spikes before the lens, another
  shape in every picture. In the film's stage (`d00a`) everything below the water line is the original's again (`dry`); the stage one plays in keeps the new pool. Seen in the film: the shapes are gone. Still unlike the original: the lamps in
  the pool's walls above the line are Twin Snakes' dim grilles (corrected in the entry of the lamps above).
- **The lift came through the wall of its shaft.** The dock's lift is the original's, 3000 deep and flush with the original's back wall; Twin Snakes' shaft is about 250 shallower. Its rails and two beams on the back wall stood inside the cage. They
  are left out (`LIFT`), in the film's stage and in play. Measured: nothing of the new room reaches into the lift's way any more; in the film the original's lamp tubes show again beside it.
- **The camera on the pod was askew after moving.** It went with the original's camera part, which swings up to 60 units before Twin Snakes' rounder nose and turns 29 degrees further than its place on the rail. It goes with the first of the
  original's three arms now, which turns about the rail's middle. Seen in the film: it stays on the rim and square to it.
- **The gear Snake leaves at the lift could hardly be seen.** Twin Snakes' fins, vest and goggles are nearly black and the new floor there is a dark grating; the original's lie on a light floor. Their pictures are 1.7 times brighter. Seen in the film.
- **Specks along the edges of the forklift's frame: not repaired by this** (corrected on the same day after a look close up). The forklift of the HD dock is Twin Snakes' own. Its frame is painted black with the paint worn down to cream along both
  edges, on a picture 32 dots wide; close up that looks torn. Patch 0025 does not touch it, and the frame looks the same with the old and the new enlarging. What patch 0025 does concerns pictures of the original only: the smooth enlarging of candidate 28 mixed every texel with its neighbours, and one of the original's pictures holds several pieces side by side: half a texel of the neighbour
  can show along an edge. Neighbours now come from the face's own piece. No place was found where this was seen as a fault.
- **Looked at and the original's own, no change:** the mist under the helicopter lies over its hull on the console too (changed after all in the entry above); the red light at the lift pulses about twice a second; white flashes in the Ninja's fight; Snake's head thrown about in the pod; the snow of the heliport lies where the original has it.
- **All films picture by picture again**, with the rooms, which the last full check did not have: 29 of 126 runs done when this was written, with the old files up to run 24. No flash of single pictures found that the console does not have too.
  `flick4.py` (new) looks for small places that jump only in ours.
- Not found: a line in the middle of the picture during the pan over the dock. Not done: the story played from start to end.
- Tests: launcher and tools 213 passed (8 skipped); a real NEW GAME to the dock with the installed files (rooms entered: 2); the installed Windows version in a film and in play without errors. The AppImage's 33 graphics programs are the same
  bytes as the tested ones. The game program itself is unchanged (SHA-256 2e5f48c6...), three graphics programs are new.
- AppImage: 93,088,248 bytes, SHA-256 5f28f309...; `characters.mgshd`: 149,678,396 bytes, SHA-256 bc6f22fc...; `rooms.mgshd`: 241,693,056 bytes, SHA-256 f8889378...

## 2026-12-28 - Every room toured, and the cameras of all films (Windows candidate 26, Steam Deck candidate 28, patches 0023 and 0024, new `rooms.mgshd`; `characters.mgshd` stays)
The owner played candidate 27 and found faults within minutes that our spot checks had missed. The check is another one now.
- **A tour of every area** (`tests/room-tools/tour.sh`): the test version takes Snake across the original's walkable fields, with the game's own camera, and lays our picture beside the console's. Films and Codec calls are waited for.
- **The cameras of all 119 films** are read from the owner's discs (`film_cameras.py`). For each the builder computes what a new wall puts before what the original shows; such walls and backs of walls go. `every_camera.py` checks it, `missing.py` looks for the
  opposite: things which got lost.
- **Dock:** the water. The game waves the corners of the pool's floor, and it went up and down through the new floor, which stood still. The new pool replaces it and waves itself. **The pipe** at the landing was half hidden: its corners were moved back to the
  wall, for one who leans there, and lay below the floor. **The siren** by the lift hangs before its post. **Containers** have all their sides: what the original has solid ground behind is seen from both sides now. The forklift is
  one vehicle, no longer half of each game's. Puddles have edges of their own, without a square of other concrete.
- **Things are taken whole from one game or the other**, and boxes which stand where one walks are left out.
- **Armoury:** the red beams were invisible in every version of ours: a soft edge meant for smoke removed them where they lie on the floor.
- **Found by the tours and the new checks, and never seen before by us:** the mirror image which Twin Snakes keeps below its shiny floors came through as black shards (cells); frames of ceiling lamps, tops of walls and lamps hung in the air as white
  lines and squares when the camera looks from above (cells, laboratory, armoury); grilles and panels on walls were cut in half; the block of the mast on the roof stood before the camera when the helicopter comes; a railing with a pane stood beside Snake at the water; bright triangles of the pool's floor shone through the water there; a hole in the snow of the ending; puddles without a floor below them; rocks before the snow (cave).
- **Films: one kind of flash.** The player's own Snake waits, unseen, where the camera of a film stands. For single pictures the inside of his suit lay across the picture as a dark beam (Otacon putting on the stealth suit). The console leaves out what touches
  the lens, and so do we now.
- `light.py` is a third check: light where the original is black, and the other way round. `every_camera.py` with `SKY=` finds what stands before the open sky.
- **A safety net.** Our own rules had taken things away and put nothing in their place: a tower of beams in the room where Baker is tied up, parts of a wall in the snipers' hallway, the plate of REX's back on which the last film stands, canvas of trucks. Now each room is
  looked at from its cameras once more when it is finished, and what the original shows there and the room has lost comes back as the original's surface. A thing with a new body a little aside is not lost: else scraps of the old crate stuck out of the new one.
- **Elsewhere:** splinters of old rock in the snow of the heliport, bright frames of lamps in the air (cells), a beam of the crane before the camera (tank hangar), rocks on the original's black lids (cave), a wall across a way and before a camera (blast furnace), a gate across
  the escape garage, too much frost on the tower's walkway.
- **The original's pictures are enlarged smoothly** where they stand in the scene (the pod, screens, what is left of the old rooms); menus and letters stay as they were.
- **Launcher:** Play takes the switches as they are shown, saved or not. Before, a change without "Save settings" did nothing. HD characters and HD rooms no longer depend on each other.
- Not done: the story played from start to end; the areas were looked at one by one, not through their doors and lifts.
- `mgs-runtime.exe`: SHA-256 2e5f48c6...; AppImage: SHA-256 38f32567...; `rooms.mgshd`: 241,882,812 bytes, SHA-256 3d8b2d88...

## 2026-12-28 - What the owner saw on the Deck: opening and dock (Windows candidate 25, Steam Deck candidate 27, patch 0022, new `characters.mgshd`; `rooms.mgshd` stays)
- **Submarine "very dark and plain":** Twin Snakes' hull was a black shape there, darkened by us to fit one measured spot, and pieces of it jumped from picture to picture against the moving light of the water, which the original has as a
  second skin. The original's submarine is back, in high resolution, with its textured hull and that light. The file has 186 bodies now.
- **Flashing beside the round screen of the sailor's console:** effects are placed with the camera of the moment they were moved. While it swings they stand 4.0 to 13 pixels off; our limit was 4, and what was over it jumped for a picture to
  the place of the console's narrower picture. The limit for effects is 32 now. It holds for every effect in every scene and may be the cause of other flashes seen in films; that was not checked one by one.
- **The camera on the delivery vehicle** runs round the nose on its rail again, as its sound says. Ours stood still in the middle.
- **Rings on the water** where Snake comes out: drawn from the game's own pieces. The complete ring made by the upstream program was white and swallowed the small rings at his feet.
- **Guards hold their rifles:** in seven figures (normal, armoured, gas, tower and snow guard, snow soldier, tank gunner) the hands stood 60 to 90 units beside the wrists. Their originals have the hands in one part with the forearm; our fit
  measured by the stump that is left at the wrist. Looked at in the film at the dock; in play only measured.
- **Launcher:** a switch of its own for the HD rooms (it goes with the HD characters), and it says when `rooms.mgshd` is not complete. Settings saved with it are refused by older versions.
- `mgs-runtime.exe`: SHA-256 b392a52b...; AppImage: SHA-256 57b28c9f...; `characters.mgshd`: 149,678,396 bytes, SHA-256 53e96f8f...

## 2026-12-28 - HD rooms in a game started with NEW GAME, and no standstill after a hold-up (Windows candidate 24, Steam Deck candidate 26, patches 0020 and 0021)
- **The HD rooms were never shown in a normally started game**, in no version since they exist (Windows candidate 18, Deck candidate 19). The owner had said so more than once. The game keeps the name of a place in eight letters; after the
  opening the last letter of "opening" stays behind every shorter name, and we compared all eight. Our tests jumped straight into places, where nothing is left over, so all of them showed the rooms. Statements about rooms in earlier entries
  hold for such test starts only. Now compared up to the end of the name; checked from saved games of a real start at the dock and the heliport, before and after. Meryl's shut eyes in Mantis's room hung on the same comparison.
- **A film's sound could stop for seconds.** Once in about 110 runs film 1.24 paused for 6 seconds. That moment was not caught again, but the same kind was provoked at will: with four busy cores and heavy writing on the same disk, up to
  3 seconds. When the machine holds the game up, the sound clock was paid all of that time afterwards, the disc drive only its last 0.05 seconds: the sound ran through the film's buffer and the film waited for the drive. At most 0.2 seconds
  are paid now. Holds of 0.3 to 2.5 seconds and the same load again: the sound goes on where it was, nothing is skipped.
- `mgs-runtime.exe`: SHA-256 22913178...; AppImage: SHA-256 23363353...

## 2026-12-27, late night - No half minute of standing still at the first start (Windows candidate 23, Steam Deck candidate 25, patch 0019; both model files stay)
- **Cause, measured:** at its first picture the program lets the graphics driver compile 32 programs, one after the other, ten of them for 2.5 to 4 seconds each: 27.9 of the 28 seconds. The driver (NVIDIA on this PC) remembers them by the
  name of the program file, so it hit the very first start, and changed graphics programs after an update.
- **Now they are kept in a file of our own** (`graphics.cache`, 2 MB, beside the saves) which stays valid over updates: 0.2 seconds instead of 28. A file which is damaged or comes from another graphics card is left aside and written anew.
- **And they are made side by side** on several cores: the very first start takes 9 to 12 seconds instead of 28 (measured while other work ran on the PC). The launcher says so before it. It comes again when the driver or the graphics
  programs themselves change. They are large because they are built without optimisation on purpose (upstream: optimised ones draw some surfaces wrongly).
- Same picture: where two runs were in step, old and new are identical to the pixel. Unit tests: 131 passed, 16 skipped (GPU); 35 of 35 for the sound; launcher tests pass. Tried through the launcher on Windows. Not tried on a real Deck, where the
  driver keeps such data itself and no freeze was reported.
- `mgs-runtime.exe`: SHA-256 f8240eb5...; AppImage: SHA-256 68da5bc6...

## 2026-12-27, night - Sound on its way to the sound card (Windows candidate 22, Steam Deck candidate 24, patch 0018; both model files stay)
- **All films at normal speed, sound compared with the disc's own stream** (released files of candidates 21 and 23, 96 runs of 17 to 60 seconds and five more, 118 of 119 films; of long films the first 35 seconds or so).
  In every film the sound the game makes has exactly the disc's speed and pitch (1.0000, no drift), begins within 0.2 seconds of the picture, has no holes and is never overdriven. The game ran at 99 to 100% of full speed.
- **Between the game and the sound card there was a fault.** The game hands its sound over when it gets to it: late in a busy scene, then more than usual, and the card takes it by a clock of its own. The queue between them had no reserve
  and nothing to even this out. It ran dry (a tick each time) or stayed nearly full: after any stop, such as loading, the sound stayed about 200 ms behind the picture, and what was too much was cut off hard (another tick).
- **Now the queue keeps a small reserve.** It is held by reading up to half a percent faster or slower and, when that is not enough, by leaving out or repeating a piece of 7 to 32 ms where the wave resembles itself. Breaks begin and end
  softly. After a stop the sound goes on in step with the picture. A machine which is often late gets a larger reserve for three minutes.
- **Measured on this PC's sound card**, muted, 48 seconds of a film and of play after loading: 1 break of 30 ms, sound on average 105 ms behind the game (longest 153). The old queue with the same deliveries: 185 to 206 ms behind, 16 hard cuts.
  Not measured on a real Deck, and judged by numbers only, not by ear. Pauses stay where the game itself stops for longer, mostly while it loads.
- Seven unit tests for the queue. Corrected: the film check below says 25 films which only the test switch reaches; one of them, 1.26, was never shown, 1.24 played in its place (see `KNOWN_ISSUES.md`).
- `mgs-runtime.exe`: SHA-256 81f1bb3c...; AppImage: SHA-256 242edb1c...; the model files are those of candidates 21 and 23.

## 2026-12-27, evening - Bodies as in Twin Snakes, Meryl's face, reflections, no flicker (Windows candidate 21, Steam Deck candidate 23, patch 0017, all files new, file mark `MGSHD007`)
**Program and `characters.mgshd` must be replaced together.** The program still reads files of the mark 006; older programs refuse 007.
- **Meryl** (owner: "still creeps me out"). Her fringe was missing: Twin Snakes keeps it as a model apart, hung on the head. Our recolouring had also taken the red from her lips and coloured ears and eye sockets,
  and a part of her hair at the back was a hole. All of it is put right, for her four outfits with open hair.
- **Eyes:** the lids of the film heads have bones of their own. Everyone who talks blinks now, and Meryl's eyes are shut while she lies unconscious in Mantis's room and on REX.
- **Hair and seams of the others:** when the film heads replaced the game's, pieces whose first corner hangs on the spine were left out. They are back on 17 bodies (Snake bare, Liquid, Ocelot, Wolf, Raven, ...).
  Wolf had a wig which was open at the back and mirrored; she wears the whole one now, the fringe over the same eye as in the original. Ocelot without his coat has his long hair, Liquid his dog tags.
- **Clothes which Twin Snakes keeps as models apart:** the tie of the DARPA chief, the empty sleeves and the lower part of the coat over Baker's shoulders (it had a hole at the arm and gaped at the back), the
  lower half of Liquid's coat (the original's stood in for it). Coats follow hips and thighs. All 72 people were looked at from the front, back and side beside the original, as pictures.
  Head and body are joined at the neck: a fine dark line showed there, and opened when the head turned. The inside of the lips no longer glows in light from behind.
- **Wolf's hair stood off as a long blade** whenever she was seen from the side or behind, in the released versions too (missed in the film check of 2026-12-26). The lower hair is an extension piece: the
  console draws it with the matrix of the head, its own stays empty, and ours read that. It goes with the head now; so do the same pieces of the Ninja without his visor.
- **Proportions:** bodies keep the shape of Twin Snakes. Elbows and knees have places of their own, worked out for every picture; hands and feet stay where the original's are.
- **Mirror in the ladies' room:** it showed the original Meryl and Snake. A reflection is a copy with one flag changed and was not recognised. The shattered mirror in Mantis's corridor shows Twin Snakes' glass.
- **Holes in floors, walls and ceilings:** where Twin Snakes has nothing the original's surface stays, now also a part of it. Before, a face of which only a corner was open was left out, and one looked into
  nothing there (last cubicle of the ladies' room and above it, the hall where Wolf waits, the pits in REX's hall). Walls and ceilings only under a roof, and only where nothing new is within 3000 units.
- **Things in splinters:** new corners which stand out before a wall of the original are sorted as if they lay on it, so that nobody who leans there stands in the wall. That was done corner by corner for small things
  too: a toilet broke into pieces, and over a door the black behind it came through. Things which the original has in the same place stay whole now, and what is out of a man's reach keeps its depth.
- **The pillar beside the door where Wolf catches Snake** stood before the last camera; it is as wide as the original's now. All 62 rooms are built again.
- **Cells:** the rod of the folding bed hung a hand's breadth before the camera which looks at Meryl; a black seat on the toilet stood before another one. The original has neither, they are gone.
- **Rooms:** walls of the lift shaft down to the lift, ceilings where the camera looks up (the corridor with the dead soldiers), wrecks of jeeps in the ending. Mantis's black and white memory keeps the HD bodies.
- Smaller: diving goggles as clear as in Twin Snakes, Meryl's shadow on REX is no black sheet any more.
- **Seen in the game with these files:** all 91 scenes and the 25 films which only the test switch reaches, beside the console's picture; 40 of them once more after the last corrections (shading, rooms). 41 stages in play for half a minute
  each, 8 runs from the film before a fight into the fight (tank, Ninja, Mantis, helicopter, Raven, REX twice, cell), nine weapons, cigarettes, gas mask, night and heat goggles. 157 of 188 bodies were drawn in these runs; the rest is listed
  in `KNOWN_ISSUES.md`. Not done: a playthrough, the real Deck, the sound of the films at normal speed (unchanged since candidate 22).
- **Second check of all films (2026-12-27)**, 91 scenes and 25 films which the test switch starts, beside the console's picture. Found and put right:
  - *A beam in front of Liquid on REX* (`s18a`, `d18a`): Twin Snakes has REX's railgun there twice. The second one is gone; the original's faces close the gap.
  - *Sparks behind the Ninja*: small sparks were drawn before the body they fly from.
  - *The left fireball* came through things which stand before it. An explosion is now hidden by what is nearer than its front.
  - *The Ninja's stealth* began too late: he counted as invisible only when almost all of him was.
  - *A light rectangle around Wolf*: her blood was drawn as a sheet above the snow. It lies on the new snow now.
  - *The grating under Snake in the duct* (`s02b`) was dark; the original's lights it.
  - *A guard's leg right before the camera* was wider than the original's and hid the picture; that shot keeps the original's.
  - *The electrified floor* (`s08a`): of its grating only a few bars were to be seen. The corners at the walls were pushed back into the depth, as is done for walls one can lean on, and the live plate below covered
    the rest. A floor which has a face for each side counts as a floor now. The same fault sat in 21 other rooms.
  - *Trees in the snow field* (`s12a` to `s12c`): the trunks hung in the air. Twin Snakes has a heap of snow at each tree but no trunk of its own; the heap counted as a replacement for the trunk's foot. The trunks,
    the original's, stay whole now.
  - *Snow under Wolf*: in shots from above the game hides the field and shows a piece of its own; it lies just below the new snow, so it is there when the field is not.
  - *Flicker in films*: the soft shading in corners came and went from picture to picture. It takes the lens from what was drawn, but knew only the console's own models, not ours; in a shot with nothing but ours one of the
    two picture pages had no lens, or that of the shot before. 36 of 105 films had this in a tenth of their pictures or more. Probably the "random flashes" the owner reported on 2026-12-24; to be confirmed on the Deck.
- **Found in play:** on a wide screen Snake's white dot (and those of others) stood outside the radar, and left and right of the black of the sniper scope one saw the room.
  - *The tower wall Snake climbs down* (`s11d`): Twin Snakes has frames with struts and hoses standing out of it, and he passed through them. They are gone, the original's wall is bare.
  - *The lift hall* (`s14e`): grey shreds stood in the black of the shaft. The original has the shaft twice, as a wall and as a layer of pure shadow which belongs to another model, and single new triangles went to that layer.
- 131 unit tests of the game's part pass, 16 need a graphics card and are skipped; three are new (own joints, eyelids, reflections). The original code with all 17 patches gives the working copy, file by file.

- `characters.mgshd`: 188 bodies, 152.3 MB, SHA-256 5904fbb5...; `rooms.mgshd`: 234.0 MB, SHA-256 213484c0...; AppImage: SHA-256 481de4de...; `mgs-runtime.exe`: SHA-256 9b49f9c8...
- The Windows program ran a film and a fight with its own files. The AppImage was started in WSL with software graphics: the launcher finds both files, the new rooms are drawn; the characters cannot be shown there (more than 128 MB in one
  piece, as before). The Deck itself is the owner's to test.

## 2026-12-27 - The films past two minutes, HD files found (Steam Deck candidate 22, new `rooms.mgshd` and `characters.mgshd`)
The parts of the films which the check of 2026-12-26 had left out, beside the console's picture: 25 long films from the second minute on, the ends of five films which follow one another, and 27 films which no
test had reached before (started by the test switch). The Windows program stays candidate 20 with a new launcher.
- **The Deck showed the original rooms although `rooms.mgshd` lay beside the AppImage** (owner's photos). The launcher preferred a `characters.mgshd` in its own data folder and looked for the rooms
  only beside that one. Now what lies beside the AppImage comes first, each file is looked for on its own, and the launcher says which it found (patch 0016). That an old file lay
  in the Deck's data folder is what fits the photos; it is not confirmed yet.
- **The dock:** the railing which stood before Snake when the game begins is gone, and the stone vault above, which Twin Snakes does not have, is the original's (`s00a`, `d00a`).
- **Snow soldiers and guards:** their trousers came through the back of the coat when they bent (seen beside Liquid at the lift). They lie deeper under it now. In the same shot
  they are as wide as the original.
- **Wolf's last film** (`s12a`): a heap of snow which only Twin Snakes has stood right before the camera and hid Snake and Wolf. It is gone.
- **Trees as thin slivers** there, and railings, gratings and fences which vanished when seen from behind: the new rooms were drawn from the front only, both games draw what has holes from both sides.
  Such surfaces have a back now, in all rooms.
- **Liquid hidden behind the balcony before REX** (`d16e`): closed panels in Twin Snakes, open bars in the original. The original's stand there now.
- **REX's wreck** (`d18a`, `s18a`) is longer at two ends in Twin Snakes. One hid the first three seconds of a film and Liquid up to the waist, the other hid Meryl as she climbs
  down and the two of them seen from above ("It's started"). Both ends are pulled back to the original's line.
- **A red tree** in the snow field: far from everything in the original the light was a guess. Such trees have the field's usual tint now.
- Looked at and right: the rock which falls before the door in the last film, white and black pictures at cuts, trails of light. With the test switch Wolf lies there twice, on the console's side as well.
- Not checked: film scene `s07a`, story 112 (black in the test on both sides), the real Deck.
- `thru.py` finds closed surfaces where the original's have holes; `gss.sh` and `one.sh` run a film which the switch starts.
- All 62 rooms were built again; all 173 doors measured: no new gap. The changed scenes and 27 films or parts of them ran beside the console's picture with the new rooms, the other films were not run again. In the dock and
  the snow field the game keeps its normal speed on the PC.
- `rooms.mgshd`: 215.3 MB, SHA-256 d88e6204...; `characters.mgshd`: SHA-256 387e6a59...; AppImage: SHA-256 d1eebc1e...

## 2026-12-26, night - The walkway of tower A (only `rooms.mgshd` is new)
From checking nearly two minutes of each of 76 film scenes beside the console's picture (before: 20 seconds). The programs stay: Windows candidate 20, Steam Deck candidate 21.
- **Railings hid Snake and the helicopter** (`s11b`, `s11g`): those of Twin Snakes are a third higher and stood beside the original's in places. Only the original's stand there now.
- **Boxes hung in the air** there: six lamp heads without a mast and a metal box. They are gone, and so is the edge of the hut's roof which stood before the helicopter.
- Every other film scene shows what the console shows, but for lamps, posters, carpets and trees which Twin Snakes made differently. One scene (`s07a`, story 112) stayed black in the
  test, on the console's side as well, so it is not checked. Films longer than two minutes are checked only so far.
- `odd.py` measures how alike both pictures are, `full.sh` runs the films and keeps the least alike moments; `flo.py` finds pieces which hang in the air.
- `rooms.mgshd`: 214.1 MB, SHA-256 eab8238b...

## 2026-12-26, evening - People hidden in films (only `rooms.mgshd` is new)
Found while checking the doors in the running game. The programs stay: Windows candidate 20, Steam Deck candidate 21.
- **The dead DARPA chief was missing** in the cell (`s03c`): his body is part of the original's room, and only slivers of it were left. It is whole again (the original's model).
- **Meryl was hidden in the ladies' room** (`s07c`): Twin Snakes has narrower cubicles, one wall of them between the camera and her, and a soldier sitting in one. The original's cubicles
  stand there now, also in play (`s07a`), where Snake bumps into them.
- **Otacon was hidden** when he hears music (`s08b`): a cabinet which only Twin Snakes has, right under the camera. **Ocelot was hidden** at the end of Baker's film (`s04b`): two pipes.
- New checks: `block.py` (parts of our picture which are plain where the console shows detail) over the first 20 seconds of 76 film scenes, four moments of each beside the console's by eye, and `xs.py`
  (new pieces where the original has nothing, and its objects which the new rooms lost) in all rooms but the towers and the tunnel. Nothing else was found; later parts of the films are not checked this way.
- **Doors in the running game:** the moved door of `s07a` from both sides and the dock's door (`s02a`) stand open where the console has them. All 35 doors of the changed rooms measured again.
  Not seen in the game: the exit of tower B; my test states do not show that part of the tower.
- The plain grey picture noted earlier did not come back in these runs.
- `rooms.mgshd`: 214.4 MB, SHA-256 66bfa97e...

## 2026-12-26 - Doors (Windows candidate 20, Steam Deck candidate 21, new `rooms.mgshd` and program; `characters.mgshd` stays)
Asked for by the owner: the black slits beside closed doors.
- **Gaps beside and above doors:** Twin Snakes has wider doorways than the original in many rooms, so one looked past the closed door into the dark. The new wall
  now goes on up to the game's own door, with its own pictures and light. `slits.py` measures all 173 doors in the 44 stages whose saved state has doors: no gap is left.
- **A door behind a wall** (`s07a`, `s07c`): the door at (5500, 0, 7500) stands 1000 units further along its wall in Twin Snakes. Snake walked through a wall
  and an open doorway led nowhere. The two stretches of wall change places.
- **Doors built into the new rooms** which would stay shut when the game's door opens: the locker in Otacon's lab (`s08b`, `s08br`) and the exit of tower B (`s11c`), where
  door and wall are one painted picture. The locker's are gone; the tower's wall has a doorway of the right size.
- **Far walls smeared in some films** (seen in `s03a`, after the cell): the original softens what is out of focus by laying the picture over itself two pixels to the side. The
  recompiler had made a lens blur of up to 7.5 pixels of it. Now 2 pixels at most (patch 0015).
- **Black squares and panes** (seen from above in the Ninja's fight, `s08b`): where Twin Snakes has nothing in the place of a lamp's glow, a pane or a painted shadow, the original's
  own face stays, but it was drawn solid. 19 stages had such faces, 373 together. They add, halve or subtract again, as their pictures say.
- Tools: `slits.py`, `hid2.py`, `dview.py`, `wv.py`, `tv.py` in `tests/room-tools`.
- Checked beside the console's picture: 12 films, in the cells (`s03a` twice, `s03d`, `d03a`), Baker's room, Mantis's corridor, Otacon's lab (three, with the Ninja's fight), tower B,
  `s15a` and REX's control room. The moved door of `s07a` and the exit of tower B were compared in the room files only, not in the game.
  Unit tests: 1,399 passed, 0 failed; mgsController 25 of 25. Not checked: opening every door in play, the real Deck.
- SHA-256: Windows runtime b6e17bc9..., AppImage dcf471d0..., `rooms.mgshd` 03f317f9... (215.0 MB); `characters.mgshd` f89e48ad... as before.

## 2026-12-25, 23:00 - Water, walls and lights (Windows candidate 19, Steam Deck candidate 20, patch 0015, both model files new)
From the owner's play test of Deck candidate 19: the opening, the dock and the helicopter film.
- **The waves under water are back** (submarine, leaving the pod, the swim up). The original takes every row of the picture from up to four rows above or below, by a sine
  which rolls on once a second. The recompiler had put a still version in its place, which moved by less than one pixel and darkened the picture. Now the
  original's own movement at full resolution, and its colours: the console rounds dark water down by 13 of 255 steps, bright water not at all.
- **The light at the surface** was a flat pale wedge because of the same darkening. It glows as on the console.
- The submarine's hull is as dark as the original's (it was twice as light, hidden by the darkening); so are the crew's blue uniforms, which popped up in the fade.
- **The garbled picture in the submarine's control room** was the big map screen, seen from inside as the camera flies through it. The original hides that behind a white
  flash, which its trail adds up to full white within a quarter of the fade. Ours stayed half clear. Now it covers the screen, too.
- **Snake disappeared in walls** (found beside the dock's lift). Twin Snakes has thicker pillars and walls in many places, and the game lets one lean on the
  original's wall inside them: 2 to 30% of the walls of a room. Such walls now count as far away as the original's when it is decided what is in
  front; where they are in the picture does not change. One spare byte for each corner in `rooms.mgshd`; older programs ignore it.
- **The blue rag** beside Snake's diving gear, and a black corner beside his fins, were their shadows, drawn as solid pictures. Soft shadows now.
- **The see-through helicopter:** the picture before was mixed in at half strength whenever the camera shook hard. Now only when the whole view becomes lighter or darker at once.
- **Square edges in the helipad's searchlights:** the light did not fall on parts of the painted H and circle, and its rim was made of steps. Paint is cut along the slabs it lies
  on and drawn with them; the rim is soft.
- Checked beside the console's picture: the opening, the dock's lift from Snake's place, taking off the gear, the helicopter film, both searchlights.
  Unit tests: 1,399 passed, 0 failed; mgsController 25 of 25. Not checked: the real Deck, leaning on walls in every room.
- SHA-256: Windows runtime b6e17bc9..., AppImage 5f63d71f..., `characters.mgshd` f89e48ad..., `rooms.mgshd` eb538990... (214.9 MB). **Copy all three files.**

## 2026-12-25, late night - The last rooms: tower stairs, lift, jeep tunnel, helicopter roof (only `rooms.mgshd` is new)
Asked for by the owner. 62 stages now have the new rooms. The program is the same: Windows candidate 18 and Steam Deck candidate 19 read the new file.
- `rooms.mgshd`: 211.8 MB, SHA-256 2cd7f3fa..., still at most 13 MB of pictures at a time.
- **Stairs of both towers** (`s11a`, `s11c`, film `d11c`): built of storeys which repeat. Twin Snakes' flights go the same way with steps as high as the
  original's, but 250 deep instead of 350. They are stretched to the original's steps, so feet stand on them. In tower B one flight is blown up in Twin
  Snakes; there the whole one of the storeys without the lift's shaft is used.
- **Lift** (`s11e`): cage and shaft. **Jeep tunnel** (`s19b`): all 13 pieces, under the same names in both games.
- **Roof of the helicopter fight** (`s11h`): Twin Snakes has other holes in the floor. The floor keeps the original's shape, with Twin Snakes' concrete and plates on it;
  hut, walls, pillars and most rails are Twin Snakes'. The hut's door wall and the duct stay original: the door is elsewhere there, the duct is broken. So do
  gratings, tanks, fallen beams, the shed's stairs and the second tower.
- Checked in the game beside the console's picture: 8 places on the stairs, 9 on the roof, the lift before and in its fight, the drive up to the first check point, and
  the films `d11c` and `s11h`: no holes. Nearly no surfaces in the same place twice (roof 1.2%, else at most 1.7% in a piece). Four older rooms made again are the same.
- Speed on this PC with and without: roof 29.9 and 29.3, tower 30.0 and 30.0 pictures a second. The Deck's program drew roof and tower on this PC.
- Not checked: walking the stairs from bottom to top, the whole drive, the fight to its end, the real Deck.

## 2026-12-25, night - Branch C dropped
The owner dropped The Twin Snakes, Faithful Edition. No work had begun on it. The project is Branch B, the original game with HD models and rooms.

## 2026-12-25, evening - The rooms of The Twin Snakes (Windows candidate 18, Steam Deck candidate 19, patch 0014, new file `rooms.mgshd`)
Asked for by the owner. 56 stages have the new rooms: every area with a room of its own but the helicopter fight, the stairs of the two towers,
the lift between them and the jeep chase. Five film stages and the ending are among them. The originals show wherever there is no new room.
- **A second file,** `rooms.mgshd` (194.7 MB, SHA-256 d1776109...), beside `characters.mgshd`. Only the rooms of the current stage are kept, at most
  13 MB of pictures; they are read beside the game while it loads its own. A damaged file or stage leaves the originals. `PS1_MGS_HD_ROOMS` names
  another file.
- **Where they lie:** found by comparing the shape of every room of both games. Most lie at the very same place, the others are moved as a whole.
  In 15 of 17 stages measured 85 to 97% of the original's floor has a new floor at the same height (dock and cave base: less, by water and beams).
- **Light and mood are the original's,** read from the memory of the game in each stage and carried over by region.
- Left out on purpose: Twin Snakes' second, black drawing of shining surfaces; plain volumes in which something happens; tops of ceilings which hide the floor from
  the original's camera; the built-in copies of the lifts, which would stay behind when the lift moves. The dead soldiers and the blood of the
  corridor before the Ninja are part of the original's room and stay.
- See-through paint, snow and glass are mixed softly. Surfaces beside the picture are not sent to the graphics card.
- Drawn in the game's own order from far to near, slot by slot, with the offsets of the original's parts. Smoke, lava and such have no depth of their own and
  count on being painted over by what is nearer; drawn at once, the room let them shine through walls and floors.
- Where the original keeps the same floor in several models, one for each zone, each of them gets the new one: the game shows only one of them.
- Checked: nearly every room as pictures from eight places beside the original, about 20 stages and 14 films in the game beside the console's picture, both goggles, gas mask, sniper
  rifle. Not checked: a playthrough, every film, the real Deck.
- Speed on this PC, in turns with and without: heliport 30 of 30 pictures a second, hangar 26.8 both ways; about 1 ms more work for each picture. 1,397 unit tests pass.
- Twin Snakes disc 2: a complete copy came from the owner. Rooms, models and films are the same as on the damaged one, only sounds were missing there.

## 2026-12-25, afternoon - Play test of Deck candidate 17: stutter, lamps, title, Codec (Windows candidate 17, Steam Deck candidate 18, patch 0013 grown)
All from the owner's play test. `characters.mgshd` is unchanged (e4b1aeab...).
- **Films stood still for up to a second at a time** (seen: the helicopter film at the heliport). The game's drive library asks for the time while it waits
  for the drive. Each question delivered the due 1/60 second, whose handler gives the turn to the game; with a busy game that was one question per
  picture, and "seek, then read" took 0.8 seconds instead of milliseconds. The sound ran dry and the game paused itself to read on, again and again.
  Now the drive is served first and the tick waits, for one tick at most. Seek to read: 800 -> 80 ms.
- **Less work per picture:** surfaces of a room which are behind the camera or beside the picture are no longer prepared; after a Codec call the console's
  hidden picture was drawn on for 30 seconds, now 4. Same film, versions in turns on a busy PC: 14.5 -> 24-27 new pictures a second, longest
  standstill 1.1 -> 0.1-0.2 s.
- **Bright squares with sharp edges around the heliport's lamps.** The lamps of a room reach over a box and light only the corners of its surfaces; between
  them the console blends. We had worked them out for every pixel, which cut the light off at the box. Now rooms have the game's own corner
  light, blended without the crease along the diagonal. Compared in five other areas: 4 to 5 of 255 steps brighter than the console's on average.
- **The red beam of the lift's warning lamp** was cut off by walls and the lift with sharp edges. It ends softly in front of them.
- **Stripes at both sides of the title,** and **the Codec wide for some pictures when it opens:** both faults of candidate 14/15, which leaves surfaces out of
  the console's hidden picture. The title's border was judged by that picture; and an effect left out for want of it was not accounted for, so the
  whole picture was replaced by the console's, stretched and without the room. That could also show as a flash elsewhere.
- Looked for and not found: holes in the helicopter. Its HD hull is closed, and the cockpit can be seen through on the console as well.
- Studied: the rooms of The Twin Snakes. See `documentation/ROADMAP.md`.

## 2026-12-25, later - HD people in the flash of an explosion (Windows candidate 16, Steam Deck candidate 17, patch 0013 grown)
- When an explosion or a stun grenade bleaches the picture for one moment, the HD people and machines go white with everything else. The game sets every
  colour of its palettes to one; HD pictures have none and are told by the palette of the original they stand for. Compared with the console in REX's end.
- **Red and yellow patches on people while a white flash fades** (a fault of candidate 15/16 of the same day: the picture before was judged colour by
  colour where it was burnt out). While a white fade runs nothing is mixed any more: the fade is soft by itself. Where the console mixes as well, our
  flash ends three to five pictures earlier.
- Looked at again: the grey haze at the side in Raven's ice store is on the console too. No fault.
- `characters.mgshd` is unchanged (e4b1aeab...). 1,394 unit tests pass.

## 2026-12-25, day - The rest of the film audit (Windows candidate 15, Steam Deck candidate 16, patch 0013 grown, new `characters.mgshd`)
All films of both discs which the game can start were played picture by picture and compared with the console's own picture. Fixed:
- **Standstill for minutes** at a name shown over a film (seen: "Liquid Snake (James Flinders)", 3 of 5 runs). The game hangs the caption's box into the
  drawing list twice, which closes a loop; the console draws on, ours went round 100,000 times per picture. Now a loop is left at once.
- **Someone stays invisible, a fade or a text does not come:** after a stall the film skips pictures, and with them their orders. The makers repeat each
  for five pictures, so a stall of a sixth of a second or more could lose one for good (seen: the Ninja camouflaged for a whole film). Late orders are
  carried out now. Checked with a stall forced at that place (`PS1_MGS_FILM_STALL=<film picture>:<ms>`): invisible before, right now.
- **Grey-blue veil over whole films, nearly twice as strong as on the console** (seen: Liquid starting REX, 28 seconds). Our softening of cuts took a
  veil, which is laid over the picture last, for a cut and added it up from picture to picture. It now knows that light. White flashes fade as on the
  console as well.
- **Bright steps and dark squares around breath, smoke and glows:** such a sprite wiped out the depth of the scene behind it, and with it the shading of
  corners, in its whole outline. They hand the depth on now. No cost found on the graphics card.
- **Washed-out pictures and jumping blocks under the helicopter:** dust up to 1000 pixels high, which the console's chip refuses. Now ours does too.
- **Flicker of the electrified floor's grating:** surfaces in one plane follow the order which the game gives them.
- **REX's laser beam** was missing, in his fight as well.
- **Meryl lying at REX's feet** faced the wrong way and hid the view for 14 seconds.
- **The look into REX's cockpit** (5 shots) was blocked by the HD model's other shape: the original is shown there. The same for
  Ocelot, who stood right at the lens for a moment in the torture room.
- 23 films with all kinds of effects were played once more with the final version; white flashes and black cuts now have the console's brightness from
  picture to picture. 1,393 unit tests pass.
- **Glaring bar at the bottom of Sniper Wolf's death scene:** ground behind the camera, which the console leaves out.
- SHA-256 of `characters.mgshd`: e4b1aeab... (only the lying Meryl differs). **Copy both files.**

## 2026-12-25, morning - The game thread needs 40% less time (Windows candidate 14, Steam Deck candidate 15, patch 0013 grown)
The owner found the Deck "slightly slower than intended". The clock was right all the time (that is all the earlier measurements looked at), but the game
could not finish its 30 pictures a second: its thread was busy all the time. New pictures a second on the PC, medians of four alternating runs:

| | candidate 13 | now |
|---|---|---|
| heliport | 26.4 | 29.9 |
| helicopter fight | 23.7 | 29.6 |

- The lists of a scene's surfaces keep their memory from picture to picture and are filled in place (a quarter of the thread's time went into copying
  and into the heap).
- The console's own picture, drawn by the processor and never shown, leaves out the 3D surfaces while nobody needs it. Effects which read it, the photo
  camera, copies out of it and pictures which the new renderer refuses bring it back for some seconds. `PS1_MGS_NATIVE_PICTURE=1`: always complete.
  Three films with stealth, visions and explosions compared with and without it: no difference found but their timing.
- The speed line in the log also tells the time for drawing a picture and the wait for the screen.
- Correction: "not measurably faster or slower" in the entry of 2026-12-24, night, came from a test which was capped at 250 ticks a second.
- `characters.mgshd` is unchanged (3cb0e05e...).

## 2026-12-25 - First results of the film audit (Windows candidate 13, Steam Deck candidate 14, patch 0013 grown)
40 of 59 runs with their true story values, every picture searched for flashes and compared with the console's own. Fixed:
- **Cyan flashes at explosions, hard cuts:** the console bleaches all colours for one frame but mixes in the picture before. That mixing had been
  left out in films against double outlines. It is back where the whole view changes at once (flash, cut), not where things only move.
- **Grey-blue see-through panes in snow:** a flake right before the lens grew without limit. One or two pixels at most now, as on the console.
- **Explosions inside a tank** burst out of the armour, by up to their own radius; tanks and REX are drawn before them.
- **Otacon's camouflage:** the HD body stays until half of it is covered; the rest of the old model no longer shows for a few frames.
- Checked and right: the shaking head in the pod, white fades, Mantis's visions, one DARPA chief in the cell.
- Not looked at yet: 19 runs from their story values (mostly disc 2) and 35 films which the test has to start by itself.
- SHA-256 of `characters.mgshd`: 3cb0e05e...

## 2026-12-24, night - Blue-grey surfaces and flashes, the guards' shape (Steam Deck candidate 13, patch 0013 grown)
From the owner's second test on the Deck ("bluish, grayish textures appear", "their butts are too big", "slightly slower").
- **A blurry blue-grey surface over the whole picture** in the film of the lift to the heliport: the camera stands behind a wall of the HD lift. The
  originals never draw a face from behind, the HD models did. The lift and 61 closed machines and objects now show their outside only,
  chosen by a test from 26 sides (`shared/model-validator/one_sided.py`: at most 3% of them would be missing).
- **Flashes of one frame over the whole picture:** a lamp's glow right beside the camera. The console's graphics chip refuses triangles wider than 1023
  or higher than 511 pixels; now the new renderer does too. A surface with one uncertain corner keeps its depth instead of lying on top.
- **Guards:** hips and thighs follow the width and depth of the originals; the coat of the snow guards reaches to the thighs again (it had been pushed up).
- **Sound chip at half the cost** with the same result to the last bit (checked with synthetic scenes, sweeps, noise, modulation and interrupts).
  On the PC the game is not measurably faster or slower by it; whether it was the cause on the Deck is open.
- **New: the session's log tells the speed** once a minute (`[Speed] 60 s: 99.8% of full speed, ...`), with lost ticks and the wait for the graphics card.
- SHA-256 of `characters.mgshd`: b16a7f2f...

## 2026-12-24, late evening - Sound at full speed, faults of the first Deck test (Steam Deck candidate 12, patches 0012 and 0013)
From the owner's play test on the Steam Deck. **Test build: the audit of all films is still going on.** The Windows version follows with the next one.
- **Music and effects ran too slowly** (two thirds of their speed at the heliport, 91% before our own speed patches). The sound chip was only
  served once per picture. Now all time which is due is paid: 100% measured at the heliport, the dock, the lift and the helicopter fight.
- The sound chip follows the documented one more closely: envelopes, volumes, noise, pitch modulation, smooth interpolation and reverb.
- **Single coarse frames (patch 0012):** one corner without an exact position made the renderer give up the whole frame.
- **All guards have their eyes.** Twin Snakes keeps the eyes of 11 bodies in separate models which had been missed.
- **The pod** uses the original's cabin and hatch again; pipe, water and door no longer go through Snake.
- **Light of the water on the submarine** is back, on the HD hull and without the second outline. Hull plates no longer smeared.
- **Swimming to the dock:** the soft trail under water is back, without the ghost.
- **Screens and other flat pictures lying on each other** no longer flicker.
- **A camera inside someone's head** no longer shows the head from inside (seen in the DARPA chief's cell).
- `characters.mgshd` changes too (SHA-256 7fdca405...). Copy both files together.

## 2026-12-24 - Helicopter fight (new `characters.mgshd`, same programs)
- The rotor blades no longer flash white in the distance. They are a strip 4 pixels wide in a picture shared with white parts, and the
  smaller copies used from afar mixed both. They have a plain picture of their own now.
- In the fight the cockpit was an empty hole: there the original has its glass painted on the hull. The HD hull now has dark panes in the
  shape of Twin Snakes' glass. In the films the real glass with Liquid and the pilot behind it is unchanged.
- Seen for the first time, next to the original at the same moments: the film before the fight, the flying helicopter with its gun, the missile attack,
  the last hit and the crash. These were test starts (story value 185; the last hit was set in memory), not a played fight.
- Corrected: the 24 packed originals noted as helicopter parts without HD body are rooms of the tower and the lift. All parts of the helicopter
  had their HD bodies already.
- SHA-256 d277a328...; still `MGSHD006`, works with Windows candidate 12 and Steam Deck candidate 11.

## 2026-12-24 - Talking faces, true proportions, cleaner opening (Windows candidate 12, Steam Deck candidate 11, patch 0011)
**From the owner's play test of the opening:**
- Logo, title and texts are no longer pulled wide. Menus, subtitles, radar and life bar keep their 4:3 shape on a wide screen.
  Title and difficulty screens are shown whole in 4:3 and their pattern goes on to both sides, mirrored; the white of the Konami
  logo goes on to the edges; options and other menus fade out at the sides; video clips have black sides.
- The lighter blue stripes at both sides of every underwater shot are gone: the colour of the water faded out there together
  with its ripples.
- No more double pictures of the submarine and in the capsule. Two causes:
  1. Films of the original mix in the picture before, in two ways: a soft trail at 320 pixels but a ghost at 1080p. The plain trail
     is left out in films, zooming blurs now use the current picture only. `PS1_MGS_FILM_BLUR=1` brings the old way back.
  2. The original's hull wears a see-through skin for the light of the water. It stood off the HD hull as a second outline
     with jagged edges and a second pair of fins. It is left out on the HD submarine, whose hull no longer shimmers.
- Snake fits into his capsule: 16 fittings moved outwards, just as far as he needs in the film, 6 small ones left out.

**Talking faces:**
- In the films the mouths move with the voices: open, wide and round, worked out beforehand from the sound on the owner's discs
  for 94 films (77 minutes of speech). Each line has its speaker, so only the one who talks moves his lips.
- Snake, Meryl, Otacon, Liquid, Ocelot, Wolf, Raven, Baker, the DARPA chief, unmasked Mantis and the unmasked Ninja have the heads of
  Twin Snakes' films, with teeth and tongue. Masks, guards and voices over the Codec do not move.
- Raven has his HD body in his fight and his last scene too (wounded there). The drum on his back is the original's. The program had not
  recognised him: models packed several to a file get a mark from the loader.
- File mark `MGSHD006`, 190 bodies, SHA-256 9f04ffce...: **older programs refuse this file, copy both together.**
- 1,380 unit tests pass (3 new); 31 are skipped, they need special hardware or data. Speed: 100% at the dock, before Raven's fight and in the ending (15.08 s for 15.05 s), two runs each, old and new; the first start after the update takes a few seconds longer.

## 2026-12-24 - Snake's hair cleaned up (new `characters.mgshd`, same programs)
- The small black specks in Snake's hair are gone. They were a dark blob in the scalp's picture, repeated round the head and seen through the
  gaps between hard-cut strands. The strands now have soft edges and a solid middle.
- The lock of hair that lay flat on the front of the bandana and looked like a stain is removed (four triangles of the Twin Snakes model).
- Every outfit with that hair is rebuilt, and the night-vision goggles and the gas mask, which carry a copy of his head.
- Seen in the game in the ending, in the dock film and bare-chested in the cell; tuxedo, wounded, goggles and gas mask only as pictures.
- Works with Windows candidate 11 and Steam Deck candidate 10. SHA-256 5bd6d357...

## 2026-12-24 - Meryl's hair is red again (new `characters.mgshd`, same programs)
- Meryl has the red hair of the original in every outfit, at the owner's wish: the original's own colour (90, 41, 24), with the light and
  shade of the Twin Snakes hair. The cut stays that of Twin Snakes. Eyes, lashes, skin and clothes are untouched.
- Her face in the cell scene without trousers had been missed by the skin fix: it has it now.
- Seen in the game under the jeep and in the ending; the other outfits as pictures beside the original.
- Works with Windows candidate 11 and Steam Deck candidate 10. SHA-256 bf78fe51...

## 2026-12-24 - See-through glass, soft hair and lashes, Meryl's face (Windows candidate 11, Steam Deck candidate 10)
- HD models can be see-through. New: the helicopter's canopy with frame and wipers, the snowmobile's windshield, the jeep's
  windscreen (whole and shattered), Snake's diving goggles (his eyes show), visors of the gas and tower soldiers, lenses of Mantis's mask.
- Hair ends and eyelashes are soft for everybody. Before, everything under half strength was cut off, and lashes broke into black dots.
- **Meryl's face (reported by the owner):** those dots around her eyes are gone, and the skin of her face, paler and colder than her
  own arms, now has their colour.
- Fixed on every model: at the border of a picture the opposite border no longer shines in (dotted lines along seams).
- Program (`0010`): glass has a pipeline of its own: tested against the depth of the scene, mixed by the picture's alpha, no depth
  written; hair is drawn twice, first what is solid, then its edges. File mark `MGSHD005`: **replace program and file together.**
- 186 bodies; two full builds were not compared this time. All 1,402 unit tests pass (one is new). Speed 100% at the dock, in the pod
  and at the jeep, two runs each, against the previous file. SHA-256 25c51531...; 148.9 MB.

## 2026-12-24 - The models I had called missing, found through the films (Windows candidate 10, Steam Deck candidate 9)
- 36 more HD models (184 in all). The note of this morning that neither disc had a match for most of them was **wrong**: the search
  went by shape. The new `film_cast.py` reads which models every film in `demo.dat` puts on stage.
- New: the inside of the pod in the opening and its lids; the helicopter's pilot and wheels; the wrecked jeeps after the
  chase and the parked one before it; Liquid's reaching hand (four stages); the hands of the DARPA chief and of Meryl with
  their cards, and the cards; the empty uniform (two rooms); burst drums; the dock lift; the tank's tracks; REX's open
  cockpit and its dome (whole, shot off); the peeled mask; Snake's suit on the floor; ration, handkerchief and drum;
  Meryl's bandana and Otacon's stealth device in the endings.
- New `hd_limbs.py`: bends hands finger by finger (the film bodies have 17 finger bones each) and lays out empty clothes.
- Program (`0009`): an HD body can replace only some parts of an original (the jeeps are part of the room), and can be
  one-sided (the film camera looks through the pod's near wall). File mark `MGSHD004`: **older programs refuse this file
  and show the original models, so replace both together.**
- The reader for Twin Snakes models now also reads rooms: 54 models could not be read before and were skipped silently.
  Checked: all models of both discs load, and those which read before are unchanged (four half-read room pieces are now whole).
- Taken out again: the submarine's bow; the launch shot is built around the original's torpedo tubes.
- A graphics device which cannot hold the textures in one piece (fewer than 141 MB; seen only with the software driver of our
  Linux check) now starts with the original models instead of not starting. Checked with the full file; HD itself ran there with fewer models.
- Three new unit tests; all 1,401 pass. Speed is unchanged: 100% at the dock, in the pod and at the jeep, against the previous file.
  SHA-256 of `characters.mgshd` b54f1037...; 148.8 MB.

## 2026-12-24 - Models from Twin Snakes disc 2, and wrong textures repaired (new `characters.mgshd`, same programs)
- 13 more HD models (148 in all): the jeep, its wheels and machine gun, the fuel drums, the ending's snowmobile (three
  versions), stag and young deer, the crane and its hook in the blast furnace, the barrels of Raven's gun, and Liquid at REX's controls.
- **Fixed, wrong since the first HD model:** Twin Snakes leaves out a list of texture coordinates when it equals the list
  of positions; we read it as "all the same point". 1,271 of 258,904 triangles on 106 of the 135 older models had one flat
  colour (trophy, missiles, camera arms, soles, small spots on people). Missing normals follow the same rule. No shape moved.
- The screens of the monitors in Otacon's laboratory were blank because of it: they show the main menu of the GameCube.
- Liquid's face now turns together with his hair in REX's cockpit.
- New `rvz_to_iso.py` unpacks Dolphin's RVZ images. `launch_check.py --disc2` starts with the second disc, which the last films need.
- Speed is unchanged: 100% in three places (dock, jeep chase, ending), two runs each, against the previous file.
- Two full builds gave the same file (one model was finished after them). SHA-256 905522ef...; 125.6 MB. Works with Steam Deck candidates 6-8 and Windows candidates 7-9.

## 2026-12-24 - The remaining people, machines and objects in HD (new `characters.mgshd`, same programs)
- 38 more HD models (135 in all): Meryl and Wolf lying wounded, Liquid in the helicopter and in REX's cockpit, the body
  and Johnny in the cells, the Ninja's cut-off arm, the parked tanks' hulls, helicopter missiles, REX's missile and cockpit,
  the pod in the distance, security cameras with their arms, the torture machine, red crate, bomb, busts, trophy, chairs,
  book, monitors, ketchup, handset, Mantis's mask, the two pistols which float in his room, and Snake's diving gear.
- New `hd_pose.py`: bends a standing HD body, joint by joint, onto an original which only exists in one fixed pose.
- `hd_cast.py` uses one maths thread per worker: a full build now takes about 8 minutes, and gives the same file each time.
- Speed is unchanged: 100% in three places, two runs each, against the previous file.
- SHA-256 2edbf551...; 118.5 MB. Works with Steam Deck candidates 6-8 and Windows candidates 7-9.

## 2026-12-23 - No more rare error while closing on Windows (Windows candidate 9, Steam Deck candidate 8)
- Fixed (`0008`): now and then the Windows version ended with an error after "Quit". Nothing was lost: it happened after
  everything had been saved and closed.
- Cause: NVIDIA's driver sometimes leaves its message hook on the game's thread. The driver was unloaded, and the next
  window which closed called code that was gone. The drivers' files now stay in memory until the program has ended.
- Proof, the same program with the fix on and off, in turns, 8 copies at once: 0 errors in 356 closings with it, 21 in 355
  without it. The packaged version against the previous one: 0 in 271 and 18 in 271. On a quiet PC the error is much rarer.
- New `tests/close_check.py` opens and closes the game many times and can compare two programs.
- The Steam Deck version behaves as before (the change is for Windows only); it was rebuilt to keep both alike.
- `characters.mgshd` has not changed.
- AppImage SHA-256 8912965c...ec00d8; Windows runtime f4deac2e...eccaf6.

## 2026-12-23 - HD weapons and gear, hands repaired (new `characters.mgshd`, same programs)
- 20 new HD models: SOCOM (with and without silencer), FAMAS, PSG1, Nikita, Stinger, both missiles, grenades, claymore, C4
  (hand and floor), Meryl's pistol, the Ninja's sword, Baker's cane, Ocelot's cut-off hand, the cigarette, and Snake's
  head with goggles and with the gas mask.
- The Ninja, Ocelot and Baker now hold the HD sword, revolver and cane instead of the original ones.
- **Fixed, wrong since the first HD characters:** on the film models with separate fingers (Liquid, Mantis, Baker, dying
  DARPA chief, one-handed Ocelot, the Ninja unmasked and with the gun arm) most of the fingers were tied to the hips and
  were torn off or stretched when the arm moved. The gun-arm Ninja also had a second, loose right hand.
- Only `characters.mgshd` changed (97 bodies, 95.4 MB, SHA-256 80a4d1d4...2c7846d). It works with Steam Deck candidates
  6 and 7 and Windows candidates 7 and 8.

## 2026-12-23 - Snow, smoke and other effects at full speed (Steam Deck candidate 7, Windows candidate 8)
- The helicopter film on the tower roof ran at 33-60% speed on this PC; it now holds 100% (`0007`). The heliport and
  other places with snow, smoke or breath draw faster too.
- Cause: each group of such effects needs a copy of the scene behind it, and the *whole* screen was copied, about 80
  times per picture in that film. Now only the small areas which the effects really read are copied (about 25 times less).
- Pictures are identical to the old way: 9 places, 140 pictures, all equal. One new unit test.
- `characters.mgshd` has not changed.
- AppImage SHA-256 71731a5c...fff6b5; Windows runtime 3ea0d5a3...e0186f.

## 2026-12-23 - HD animals and machines (Steam Deck candidate 6, Windows candidate 7)
- 19 more HD bodies: wolves, ravens, mice, gun cameras, the tank (fight and hangar), the helicopter, Metal Gear REX, the
  submarine and its pod, Raven's gun, and three people who only lie or sit (DARPA chief, Johnny, Baker).
- **Program and `characters.mgshd` belong together:** this version reads older files, but an older program ignores the new
  file and shows the original bodies (new file mark `MGSHD003`, because machines need larger numbers).
- Fixed: with the gas mask or goggles, HD Snake showed two heads at once.
- Fixed: one special face (such as a wolf's glowing eye) no longer switches the whole body back to the original.
- The helicopter's hull is drawn before its crew and glass, so Liquid stays visible inside.
- AppImage SHA-256 de06e58d...d9c06c; Windows runtime a980e442...f10db5.

## 2026-12-23 - HD characters (Steam Deck candidate 5, Windows candidate 6)
- 58 HD bodies for 81 original models: Snake (also bare-chested, wounded and in the tuxedo), Meryl, Otacon, Liquid,
  Ocelot, Mantis, Wolf, Raven, the Ninja, Baker, the DARPA chief, all soldiers and the two men of the opening.
- One file, `characters.mgshd`. The older `snake.mgshd` still works and gives Snake only. Launcher box: "HD characters".
- `hd_cast.py` replaces `fit_snake.py`: it fits any character by itself and keeps swords, guns and coat tails which
  Twin Snakes keeps elsewhere. The reader now handles models without normals and the transparency flag.
- `tests/stage_jump.py`: start a test in any stage, to look at later characters and films.
- AppImage SHA-256 df50bbf5...e0fded; Windows runtime 36e49d3d...755aac.

## 2026-12-23 - HD Snake in his diving gear (Steam Deck candidate 4, Windows candidate 5)
- Six outfits instead of one: under water, arriving, playable at the dock, two stages of the lift film, sneaking suit.
- One model file holds them all. The new `snake.mgshd` needs this version; an older one ignores it and shows the original.
- AppImage SHA-256 6df7cd38...b0196c; Windows runtime b31c1eb6...334f79.
- The model reader now also reads rigid props. One more unit test.

## 2026-12-23 - HD Snake (Steam Deck candidate 3, Windows candidate 4)
- The Twin Snakes Snake replaces the original sneaking-suit Snake, moved by the original animation (`0006`).
- Launcher box "HD Snake"; it appears once the locally made model file is in place.
- Full reader for Twin Snakes models, bone weights and textures; fitting tool for the original skeleton.
- With HD off, pictures are identical to candidate 3 (14 of 14). Two new unit tests.
- AppImage SHA-256 3433b9d7...f64ac2; Windows runtime fd76bd54...9886d7.
- First input-only run from the title through the dock and the lift to the heliport.

## 2026-12-23 - Steam Deck candidate 2, Windows candidate 3
- The second half of the opening runs at full speed with clean sound (`0005`): texture tiles are merged and the game
  clock no longer waits for drawing. Two new unit tests; pictures identical to the old version (10 of 10).
- New tests: `scene_time.py`, `stalls.py`, `compare_pictures.py`, `desktop_refresh.py`.
- AppImage SHA-256 9235687c...1b9da3; Windows runtime 5602f6ef...b6468f.

## 2026-12-23 - Steam Deck candidate 1, Windows candidate 2
- Native AppImage for the Steam Deck, SHA-256 5ad48e07...c9c086.
- Fixed the AppImage crash at start (`0004`); added catch-up pacing (`0003`) with unit tests.
- Windows package brought to the same version.

## 2026-12-23 - Windows candidate 1
- Built `mgsone-recomp` for Windows from the owner's discs.
- Fixed HD rendering at 1080p and 1440p (`patches/mgsone-recomp/0001`).
- Fixed the launcher showing a black window (`0002`).
- Added play guide, launch, speed and sound tests, and a sampling profiler.

## 2026-12-23 - Assets verified
- MGS1 US discs and Twin Snakes disc 1 verified and logged.
- Added `list_characters.py`, `render_kmd.py`, `gc_list.py`, `tts_extract.py`.
- Replaced the disc-repack plan for HD models with a renderer-side override; corrected the WSL tool list.

## 2026‑12‑23 — Phase 0
- Verified all seven candidate repos against their live GitHub pages (RESEARCH.md).
- Captured dev‑environment baseline (DEPENDENCIES.md).
- Created project tree + `.gitignore` (assets/discs/binaries excluded).
- Owner dropped Branch A (PSX); project refocused on Branch B (Native HD) + Branch C (Twin Snakes).
- Confirmed lawful sources: Master Collection (ref), Twin Snakes GC (dumping), MGS1 US SLUS + Integral.
- Authored scope, feasibility matrix, roadmap, provenance, and stubs for the rest.
