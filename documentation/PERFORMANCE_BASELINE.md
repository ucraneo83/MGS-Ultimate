# PERFORMANCE BASELINE

PC: Core i5-10300H, 16 GB, GTX 1650 (driver 561.09), Windows 11. Unmodified game logic, upstream
2ae09d4 plus our patch 0001. The game limits itself to 59.94 VBlanks a second.

| Scene | Setting | Result | Conditions |
|---|---|---|---|
| Dock, walking (18.4 s of game) | 1080p | full speed (19.9 s including start-up) | quiet PC, as played |
| Dock, walking | 720p | full speed (99.8%) | quiet PC, as played |
| Dock, average GPU time per frame | 720p / 1080p / 1440p | 4.5 / 8.9 / 13.2 ms | GPU timers on |
| Title to dock, average GPU time | 4K | 17.3 ms: too heavy for this card | GPU timers on |
| Opening, 1080p and 720p | 73% of full speed | quiet PC (3-7% load), as played |
| Linux build, first 50 s of the game, no graphics | 50.01 s: exact speed | Ubuntu (WSL) |

The opening is not limited by the graphics card's resolution. When it falls behind, the sound breaks up.
Short runs mislead here: start-up varies by seconds, so compare runs of at least 900 frames.

## Measuring correctly
- `PS1_METRICS` and the GPU timers slow the game a lot (counters behind locks). Never time with them:
  use `tests/speed.py` or `launch_check.py --as-played`.
- Check what else is running. Repeat a known scene next to the one being measured.
- `shared/performance-tools/win_sampler.py` shows which functions the busy threads are in.
