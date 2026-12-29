# KNOWN ISSUES

- **Reduced flashing lowers a risk, it does not rule it out.** It knows the brightness of the whole picture only: a small part that flashes is not found. The first two or three flashes of a flicker still come through. Cuts between light and dark pictures stay. While a fast flicker lasts the
  picture nearly stands still, on purpose. Measured with made-up flicker and in films of the game, not judged by anyone who is sensitive to light.
- **Not tested on a Deck: sleep and wake in the middle of the game**, and the speed since candidate 33.
- **The Steam Deck program needs glibc 2.38**, because it is linked against Steam Runtime 4. Earlier candidates, built the same way, start on the owner's Deck; an older Linux may refuse it.

- **Fixed by us (patch 0018): ticks in the sound, and sound behind the picture after loading.** Measured on this PC, not on a Deck. See `CHANGELOG.md`.
- **Fixed by us (patch 0021): HD rooms were missing in every game started with NEW GAME.** Many rooms have been seen only from test starts, not while playing through.
- **Fixed by us (patch 0020): a film's sound could stop for seconds** after the machine had held the game up. What remains: while something else blocks the disk or all cores, the film itself waits for that time.
- **Open after the owner's play of candidate 28 (2026-12-28):** below the quay the dock is the original's (pool, lamps, water) since candidate 31: Twin Snakes has only painted
  mirror images there. At the heliport the walkway has Twin Snakes' open railing where the original has a solid wall, so the film from there shows the helicopter's lit underside, which the original hides. Fine slats and gratings
  should shimmer less since candidate 33 (patch 0027), seen so far in the lift only; what is thinner than a dot can still flicker a little. The torn-looking edges of the forklift's
  frame are Twin Snakes' painted wear on a very small picture (32 dots wide), not a fault of the enlarging.
- **Changed against the original on purpose (patch 0026):** the rotor's wind at the heliport is hidden by what stands well before it; on the console it lies over the helicopter. Smoke of other kinds was tested against what is before it already; three
  effects that lie on the ground (footprints, shadows, rings on water) still are not.
- **Checked on 2026-12-28 and the original's own, not faults:** the red light at the dock's lift pulses about twice a second; white flashes in the Ninja's fight; Snake's head is
  thrown about in the pod for single pictures; the snow of the heliport lies where the original has it.
- **Not checked:** film 1.26 (25 seconds, a sister of 1.24 with the DARPA chief's cell). The test switch cannot start it: the game plays 1.24 or nothing. Neither its picture nor its sound was seen by us.
- **Fixed by us (patch 0019): the first start stood still for half a minute.** What remains: about 10 seconds, once on every PC, and again when the graphics driver changes. See `CHANGELOG.md`.

- **Fixed by us (patch 0001): 1080p and 1440p were not HD.** Upstream's renderer accepted only 720p and 4K and
  silently showed original PlayStation pixels at the other two sizes offered in its menu.
- **Fixed by us (patch 0002): black launcher window.** SDL's default Direct3D 9 drawing stayed black on this PC
  (Intel UHD Graphics 27.20.100.8280). The launcher now asks for Direct3D 11.
- **Fixed by us (patch 0004): the AppImage crashed at start** ("Failed loading SDL3 library"). The packager left out
  SDL3, which today's SDL2 loads while running. System libraries now come first and ours fill the gaps.
- **HD rooms:** where Twin Snakes moved or changed something, what one sees and what one bumps into differ a little (crates, some rails). Walls which stand out are drawn
  behind Snake since Windows candidate 19 and Deck candidate 20, so he can seem to stand before a pillar he leans on. Still
  original: parts of the helicopter fight's roof (gratings, tanks, beams, duct, door wall), the lift's cage as it arrives in tower B, and two pieces of the
  film stage `d11c` which were not in the state it was made from. Lamps which pass by do not light the new rooms (lift shaft). Pictures which
  change on the original's walls (some screens, water inside the room model) stand still. With night-vision goggles the new rooms are a little darker.
  A wide pipe can hide more than on the console (blast furnace); a small part of its lower floor may flicker. Lamps in some ceilings are not lit.
- The game window itself is fine on Windows. Earlier black captures were of a dark part of the intro.
- **Fixed by us (patch 0005): the second half of the opening ran at about 73% speed.** Two causes:
  1. The game recorded about 7,000 single 8x8 texture tiles per picture, and each was copied, checked and moved several
     times. Neighbouring tiles are now recorded as one rectangle (about 200 per picture).
  2. The game clock waited whenever the game was drawing. It now keeps running, and the picture is taken as the drawing
     ends. `PS1_MGS_MERGE_TILES=0` and `PS1_MGS_DEFER_LATCH=0` switch the two parts off.
- In that scene the game draws about 21-24 pictures a second on this PC (measured while the PC was busy); its goal is
  about 30. Speed and sound are right, but motion is a little less smooth than it could be.
- **Open:** the fix was timed with a hidden window only. A visible-window check was impossible because the screen was
  asleep (Windows then refreshes 3.5 times a second, which stalls any game window). Not timed on a Deck either.
- Patch 0003 (catch-up pacing) gave no measurable gain on its own; patch 0005 builds on it.
  `PS1_MGS_CATCH_UP=0` switches both clock changes off.
- One upstream Python test (`test_mgs_shutdown`) fails at random: it reads a file before it is written.

- **mgsone-recomp is alpha/UNTESTED:** no certified full campaign; full fights, jeep combat, and a
  continuous playthrough still need work. (Upstream, not ours.)
- **mgs-snakes locks 60 FPS** (logic tied to frame rate); disc 2 under‑tested; Windows build needs AVX2.
- **HD characters, what was seen in the game:** all of these in real scenes, most of them by jumping to the stage
  (`tests/stage_jump.py`), not by playing there: Snake (five outfits), bare-chested Snake, Meryl, disguised Meryl, Meryl in
  the jeep, Otacon, Liquid (coat, wounded), Mantis (coat, fight, dying), Ocelot (coat, revolver), Baker, DARPA chief,
  Ninja, snow, hangar, gas and jeep-chase soldiers, both men of the opening.
- **Only checked as still pictures beside the original, not in the game:** Wolf (all three), tank gunner, tower
  soldiers, bandaged Ocelot, unmasked Mantis, Liquid unwounded, Ninja with gun arm, unmasked or red, Snake in the
  tuxedo, wounded Snake, Meryl's bandages, and Meryl without her trousers (cell area and `s07c`).
- **Not drawn in any run of 2026-12-27** (31 of 188; all compared with the original as still pictures): Snake in the wet suit's vest and in the tuxedo, tank gunner, tower soldier, the Ninja's gun arm and his red versions, cut-off arm, Raven's gun
  apart, fins and diving gear apart, helicopter missile, Johnny kneeling, broken bust, REX's open cockpit, missile and Liquid at the controls, snowmobile from afar, Baker sitting, gold card, drums of the tank fight and burst ones, Stinger lying
  about, body in the cell, empty uniform, Meryl handing the card over, light of the submarine. The blood in the snow and the live floor were seen apart from the count.
- Not checked: first-person view, ladders, a complete playthrough.
- Colours and faces are those of Twin Snakes: the Ninja is greyer, the gas suits lighter.
- When the Ninja fades in from stealth, the original body shows until the effect ends, then the HD body replaces it.
- **Animals and machines seen in the game:** wolves, raven, tank (film, hangar), helicopter (films, fight, crash), REX (fight start),
  submarine and pod, Raven's gun, Johnny, Baker sitting. Not seen in the game: mouse, gun camera, the dead DARPA chief,
  damage states of the tank and REX.
- Still original: the submarine's
  bow in the launch shot, flashing lights, the white raven (a see-through effect), vase, optical disc, small box in `s03b`.
- **Glass seen in the game:** canopy, snowmobile, broken jeep windscreen, diving goggles. Drawn there but not seen up close: visors of
  the gas soldiers, Mantis's lenses, the jeep's whole windscreen; tower soldiers only as models. Glass does not mirror its surroundings.
- Hair does not swing: fringe, wigs and Liquid's dog tags are fixed to the head or chest, Twin Snakes moves them by a simulation.
- Over the door where Wolf catches Snake a narrow dark gap shows left of the door's head in one shot. The guard room before the cells lacks the bright monitor which the console shows in the foreground.
- Once in 22 runs Meryl's ending film stood still at the snowmobile (test start by stage jump, busy PC). Not seen again; cause unknown.
- On an overloaded PC the program can take over 2 seconds to stop and then ends with code 45, older versions too.
- **Found through the films, seen in the game:** inside of the pod, dock lift, overturned jeep, Liquid's reaching hand,
  Meryl's bandana, helicopter with its pilot (from afar). Only drawn beside the original: parked jeep, hands with cards, cards,
  empty uniform, burst drums, tracks, open cockpit, dome, mask, suit on the floor, ration, handkerchief, stealth device.
- Twin Snakes has no burst drum: it is the HD drum, torn open by us. The pilot is Twin Snakes' armoured soldier, seated.
- Test states saved without graphics in the middle of the first helicopter film show a white picture when loaded; played
  through from the radio call the film is right. Not tried with a player's own save state made there.
- **From disc 2, seen in the game** (jumps to `s19b` and `ending`): jeep, wheels, machine gun, drums, snowmobile, both deer.
  Only drawn beside the original: the snowmobile of Otacon's ending, crane and hook, barrels of Raven's gun, Liquid at the controls.
- The HD jeep has no radio boxes at the back; its shadow is a solid dark shape.
- Still original on purpose: rooms, doors, beams, containers; item boxes and cardboard boxes (their colours and labels
  tell what is inside); identity cards and pictures (flat); REX standing in the hangar (it is part of the room).
- **Objects seen in the game:** Meryl lying, bomb, parked tanks, bust, chairs. Loaded without trouble but not seen up close:
  Wolf lying, Liquid in the helicopter, cameras, torture machine, red crate, monitors, trophy, book, missiles. Only
  drawn beside the original: REX's cockpit, its missile, the bodies in the cells, cut-off arm, mask, ketchup,
  handset, floating pistols, diving gear, the pod in the distance.
- The HD monitors show the GameCube's main menu, as in Twin Snakes; the original showed text.
- The game has one model for chaff and stun grenades: both show Twin Snakes' chaff grenade. Night vision and thermal
  goggles also share one model.
- **Weapons seen in the game:** all of Snake's ten in his hand, planted, thrown or fired; silencer, cigarette, gas mask, a
  guard's FAMAS, Meryl's pistol, Ocelot's revolver and cut-off hand, floor C4. Not seen there, only drawn: the
  Ninja's loose sword, Baker's cane from close by, the Stinger missile and the goggles from outside (the screen is tinted then).
- Johnny wears white shorts, as in Twin Snakes.
- **Fixed by us (patch 0007): the helicopter film on the tower roof (`s11g`) ran at half speed.** Snow, smoke, breath and
  light beams read the scene behind them; the whole screen was copied for each group of them. Now only the parts they
  read are copied. `PS1_MGS_SMALL_SNAPSHOTS=0` brings the old way back.
- That film still draws about 25-30 pictures a second with a few 40-48 ms gaps: the game's own work, not the graphics card.
- **Fixed by us (patch 0008): a rare error while the Windows version closes** (0xC0000005 or 0xC000041D). NVIDIA's driver
  left a message hook behind and was unloaded before the last windows closed.
- **Talking faces:** only in the films streamed from the disc. In-game remarks, the briefing and the Codec's portraits are as before. The
  mouth follows the sound, not the letters; under loud music or noise it can open a little wrongly. Speakers were assigned from the script
  and checked against the voices (90% agreement by voice alone; the rest judged by the text), so a single line may have the wrong mouth.
  Eyelids blink since patch 0017; eyes and brows do not move yet. Seen in the game: Meryl and Snake in the ending and under the jeep, Raven before his fight.
- Doorways of the new rooms fit the game's doors since Windows candidate 20 and Deck candidate 21 (all 173 doors measured). Opening each of them in play is not checked.
- **Open:** once in 14 runs the film which begins in Otacon's lab showed one picture in plain grey while the sliding door passed close to the camera; it did not come back, so its cause is not known.
- **Open after the tours of 2026-12-28:** in the cave a lit rock face stands in the dark where the original is black (since the first HD rooms). In the helicopter film on the roof a thin white wedge shows at the right edge for a moment while one shot fades into the next.
  In the blast furnace two dark shapes stand at the lower edge of the picture at two places. Three of the five versions of the tank hangar (`s02a`, `s02c`, `s02e`) can still show a lit band outside the walls; in `s02b` and `s02d` it is gone.
- **Dock, on purpose:** the crane's beam is Twin Snakes' closed one, where the original has a lattice one sees through (candidate 32). The puddles there mirror what the original's do: walls, the lamp, the lift's front, not Snake.
- **Seen once (2026-12-28), cause not known:** in one of three starts of the AppImage under Linux, while the disk was busy, reading a room from `rooms.mgshd` failed, and the original's room was shown ("the rooms of stage s08b are damaged" in the log). The file is sound. The program does not try a second time; it should.
- **Not done:** the story played from start to end through its doors and lifts; the speed of the new rooms on a Steam Deck (they hold up to a quarter more triangles).
- **Test starts of REX's hall need story value 253.** At 252, which the game never brings there, the script goes to `select`, a menu of the developers left on the disc. It is not translated (nor are the other test menus and the
  VR stages on the disc), so the program stops with "unmapped call to 0x800C5BDC". Every constructor in the tables of the 73 translated stages has its code (checked 2026-12-27).
- **Flat layer in 4:3:** radar, life bar and item windows now stand further in from the edges. Seen since: sniper scope, night and heat goggles, gas mask. Not seen yet: pause menu, camera,
  disc change, results, a video clip inside a film.
- The 24 original models packed several to a file in `s11a`, `s11c` and `s14e` are rooms, not parts of the helicopter as noted here before: 18 floors
  of the communication tower's stairwell and 6 versions of the big lift platform. They are new since 2026-12-25.
- **Fixed by us (patch 0012): single coarse frames** in the helicopter fight and elsewhere.
- **Fixed by us (patch 0013): music and effects too slow** in busy scenes. The owner found the Deck slightly slow at 720p (candidate 12). Most likely cause found and worked on in candidate 15: the game thread had no time left. Not confirmed on the Deck.
- **Fixed by us (patch 0013): films standing still for up to a second** while the game waited for its own drive commands. Not confirmed on the Deck.
- The HD dock lift looks darker from above than the original, whose roof is lit.
- **Fixed by us (patch 0013): bright steps and dark squares** beside breath, smoke and glows. The sprites wiped out the depth of the scene behind them.
- With several games running at once the program can need more than its 2 seconds to close and then ends itself with code 45. Alone it closes in under 0.1 s.
- **Audit of all 119 films, finished 2026-12-25** (every picture of every film; the opening, which disc 2 holds once more, on disc 1). A film must be entered at its true story value and stage, or the test shows
  people the game has already sent away (two DARPA chiefs, two Wolves: only in the test). Left as they are:
  - REX's HD head has another shape than the original's; it covers more in some shots from below.
- HD pictures are shared by many small parts, so very thin parts can take on neighbouring colours from afar. Fixed for the rotor blades; no other
  case is known.
- See-through effects inside his own depth range (breath, smoke touching him) can be hidden behind the HD body.
- Our copy of Twin Snakes disc 2 has a gap of 14,657,162 zero bytes from byte 864,303,432 (exactly two thirds of the file).
  It hits two music banks and the sound streams 0001, 0003 and 0004, not the models. A complete copy is here since 2026-12-25.
- Licenses absent on `kmy2obj` and `mgs_compilation_tools`; treat as read‑only reference until clarified.
