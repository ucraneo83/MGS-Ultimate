# PERFORMANCE BASELINE

PC: Core i5-10300H, 16 GB, GTX 1650 (driver 561.09), Windows 11. Unmodified game logic, upstream
2ae09d4 plus our patch 0001. The game limits itself to 59.94 VBlanks a second.

| Scene | Setting | Result | Conditions |
|---|---|---|---|
| Dock, walking (18.4 s of game) | 1080p | full speed (19.9 s including start-up) | quiet PC, as played |
| Dock, walking | 720p | full speed (99.8%) | quiet PC, as played |
| Dock, average GPU time per frame | 720p / 1080p / 1440p | 4.5 / 8.9 / 13.2 ms | GPU timers on |
| Title to dock, average GPU time | 4K | 17.3 ms: too heavy for this card | GPU timers on |
| Second half of the opening | 720p and 1080p | about 1.65 x the processor work of the dock; under half speed | PC busy with other work |

**The opening has not been timed on a quiet PC yet.** It is limited by the processor, not the graphics
card: 720p, 1080p and ambient occlusion off all give nearly the same time. When it falls behind, the
sound breaks up (about 1,000 gaps of 5-60 ms in one busy recording). The first 25 s keep full speed.

## Measuring correctly
- `PS1_METRICS` and the GPU timers slow the game a lot (counters behind locks). Never time with them:
  use `tests/speed.py` or `launch_check.py --as-played`.
- Check what else is running. Repeat a known scene next to the one being measured.
- `shared/performance-tools/win_sampler.py` shows which functions the busy threads are in.
