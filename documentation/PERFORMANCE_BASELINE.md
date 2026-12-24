# PERFORMANCE BASELINE

PC: Core i5-10300H, 16 GB, GTX 1650 (driver 561.09), Windows 11. Unmodified game logic, upstream
2ae09d4 plus our patch 0001. The game limits itself to 59.94 VBlanks a second.

| Scene | Setting | Result | Conditions |
|---|---|---|---|
| Dock, walking (18.4 s of game) | 1080p | full speed (19.9 s including start-up) | quiet PC, as played |
| Dock, walking | 720p | full speed (99.8%) | quiet PC, as played |
| Dock, average GPU time per frame | 720p / 1080p / 1440p | 4.5 / 8.9 / 13.2 ms | GPU timers on |
| Title to dock, average GPU time | 4K | 17.3 ms: too heavy for this card | GPU timers on |
| Opening before patch 0005, 1080p and 720p | 73% of full speed | quiet PC (3-7% load), as played |
| Opening, 99 s without a break, 1080p | **100%**, every 100-tick stretch 99-101% | patch 0005, busy PC, hidden window |
| Linux build, first 50 s of the game, no graphics | 50.01 s: exact speed | Ubuntu (WSL) |

Heliport, 9 s, 1080p, hidden window: 100% speed and about 30 pictures a second, with and without HD Snake (two runs
each). One picture on the main thread: 10.7-11.4 ms without, 7.3-7.9 ms with HD, because 5 draws replace 341.

HD characters, 9 s each, 1080p, hidden window, two runs each. Average time to draw one picture:

| Scene | Speed off / on | Original bodies | HD bodies |
|---|---|---|---|
| Heliport | 100% / 100% | 9.8-9.9 ms | 8.7-8.8 ms |
| Ocelot and Baker (`s04b`) | 100% / 100% | 5.7-5.9 ms | 4.3 ms |
| Corridor of fallen gas soldiers (`s08c`) | 100% / 100% | 13.6-13.7 ms | 9.8-10.2 ms |
| REX (`s17a`) | 100% / 100% | 9.6-10.5 ms | 6.1-6.5 ms |
| Tank film (`s05a`) | 100% / 100% | 4.8 ms | 4.0-4.2 ms |
| Helicopter film (`s11g`) | **49-51% / 50-52%** | 50 ms | 48-50 ms |

The same scenes with patch 0007 (small scene copies), HD on, two runs each:

| Scene | Speed | One picture, before | One picture, now |
|---|---|---|---|
| Helicopter film (`s11g`), 15 s | 100% (slowest stretch before: 33%) | 48-50 ms, at worst 101 ms | 11-12 ms |
| Heliport (snow) | 100% | 8.7-8.8 ms | 5.2-5.3 ms |
| Ocelot and Baker (`s04b`) | 100% | 4.3 ms | 4.1-4.8 ms |
| Opening, first 30 s | 100% | not measured | 5.6-6.3 ms |

Slow opening scene, 10 s of game, same busy PC, runs back to back within each build:

| Version | Speed | One picture on the main thread | Tile uploads per picture |
|---|---|---|---|
| Single tiles | 38% | 49 ms | 6,994 |
| Merged tiles | 73% | 16 ms | 200 |
| Next build, merged tiles, clock waits | 83% | 14 ms | 167 |
| Next build, merged tiles, clock keeps running | 100% | 10 ms | 120 |

Short runs mislead here: start-up varies by seconds, so compare runs of at least 900 frames.

## Measuring correctly
- `PS1_METRICS` and the GPU timers slow the game a lot (counters behind locks). Never time with them:
  use `tests/speed.py` or `launch_check.py --as-played`.
- `PS1_TIMELINE=<file>` (patch 0005) records named spans without locks. `tests/scene_time.py` runs the slow scene and
  prints where the time goes; `tests/stalls.py` lists the longest pauses.
- Before timing a **visible** window, run `tests/desktop_refresh.py`: below about 50 a second the screen is asleep and
  the result means nothing.
- To compare pictures, slow the clock (`PS1_VBLANK_PERIOD_US=100000`) so no version lags, then use
  `tests/compare_pictures.py`.
- Check what else is running. Repeat a known scene next to the one being measured.
- `shared/performance-tools/win_sampler.py` shows which functions the busy threads are in.
