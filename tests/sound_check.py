"""Check a sound recording made by launch_check.py --record-audio: loudness, clipping and dropouts.

    py -3 sound_check.py <audio.raw>      (44.1 kHz, 16-bit, stereo)
"""
import array
import math
import sys

a = array.array('h', open(sys.argv[1], 'rb').read())
r = 88200
print('seconds', round(len(a) / r, 1), 'peak', max(a), min(a), 'clipped samples', sum(1 for v in a if abs(v) >= 32767))
print('loudness per second:', *(int(math.sqrt(sum(v * v for v in a[i:i + r:7]) / len(a[i:i + r:7]))) for i in range(0, len(a), r)))
zero, gaps = 0, []
for i in range(0, len(a) - 1, 2):
    if a[i] == 0 and a[i + 1] == 0:
        zero += 1
    else:
        if 220 <= zero <= 11025 and i // 2 > zero:
            gaps.append((round((i // 2 - zero) / 44100, 2), round(zero / 44.1)))
        zero = 0
print('silences of 5-250 ms (at second, length ms):', len(gaps), gaps[:20])
