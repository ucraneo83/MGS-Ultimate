"""Work out how the mouths move in every film of MGS1, from the voices on the owner's discs.

    python3 mgs_speech.py <DEMO.DAT of disc 1> <DEMO.DAT of disc 2> <speech.bin> [picture folder]

Needs numpy and gcc (WSL). The films' sound is one stereo track with music and noise; voices are in the middle of it. So:
what both sides share, above the steady background, is taken as the voice; its strength opens the mouth, its colour makes
the lips wide (ee, s) or round (oo). speakers.py tells whose line it is, the subtitles when it is spoken.

speech.bin (little-endian): 'SPEECH01', u32 films, then per film: u32 frames, u32 hash of its actors, u32 size of its first
subtitle block, u32 runs; per run: u32 speaker (place in hd_face.SPEAKERS + 1), u32 first frame, u32 count, count x u8[3]
(open, wide, round; 255 is all), filled up with zeros to 4 bytes.
"""
import ctypes
import multiprocessing
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mgs_stream import actors, captions, streams
from speakers import LINES, speakers

SPEAKERS = 'SMDBOLCWRPN'  # as in hd_face.py
RATE, HOP, WINDOW = 33075, 276, 1024  # about 120 steps a second
STEP = RATE / HOP
CAPTION = 98.4375 / 4  # subtitles count quarters of the sound clock
FREQUENCY = np.arange(WINDOW // 2 + 1) * RATE / WINDOW


def decoder():
    out = Path(tempfile.gettempdir()) / f'adpcm-{os.getuid()}-{os.getpid()}.so'
    subprocess.check_call(['gcc', '-O2', '-shared', '-fPIC', '-o', str(out), str(Path(__file__).with_name('adpcm.c'))])
    lib = ctypes.CDLL(str(out))
    out.unlink()

    def decode(blocks):
        n = len(blocks) // 16
        pcm = np.empty(n * 28, np.int16)
        lib.decode(blocks, n, pcm.ctypes.data_as(ctypes.c_void_p), (ctypes.c_int * 2)())
        return pcm.astype(np.float32)
    return decode


def sound(data, chunks, decode):
    parts = [data[p:p + n] for kind, p, n in chunks if kind == 1]
    if next(data[p + 8] for kind, p, _ in chunks if kind == 2) == 1:
        one = decode(b''.join(parts))
        return one, one
    return tuple(decode(b''.join(x[len(x) // 2 * side:len(x) // 2 * (side + 1)] for x in parts)) for side in (0, 1))  # half and half


def spectrum(x):
    x = np.pad(x, (WINDOW // 2, WINDOW))
    n = (len(x) - WINDOW) // HOP
    frames = np.lib.stride_tricks.sliding_window_view(x, WINDOW)[::HOP][:n]
    return np.fft.rfft(frames * np.hanning(WINDOW).astype(np.float32), axis=1).astype(np.complex64)


def voice(left, right):
    a, b = spectrum(left), spectrum(right)
    v = np.maximum(np.abs(a + b) / 2 - 1.6 * np.abs(a - b) / 2, 0) * (FREQUENCY > 120)
    k = 24
    rows = [np.percentile(v[max(0, i - 90):i + 90 + k], 25, axis=0) for i in range(0, len(v), k)]
    return np.maximum(v - 1.8 * np.repeat(np.stack(rows), k, 0)[:len(v)], 0)


def band(v, low, high):
    use = (FREQUENCY >= low) & (FREQUENCY < high)
    return np.sqrt((v[:, use] ** 2).sum(1))


def follow(x, up=.045, down=.075):
    """A mouth opens faster than it shuts, and neither at once."""
    out, now = np.empty_like(x), 0.
    a, b = 1 - np.exp(-1 / (up * STEP)), 1 - np.exp(-1 / (down * STEP))
    for i, value in enumerate(x):
        now += (value - now) * (a if value > now else b)
        out[i] = now
    return out


def mouth(v):
    """Open, wide, round for each step of one line."""
    body = band(v, 220, 3400)
    top = np.percentile(body, 92) + 1
    if top < 900:  # nothing but noise under this subtitle
        return np.zeros((len(v), 3))
    strength = np.clip((body / top - .10) / .75, 0, 1) ** .7
    low, middle, ee, hiss = band(v, 200, 480), band(v, 520, 1150), band(v, 1750, 2900), band(v, 4200, 9000)
    total = low + middle + ee + 1
    vowel = np.clip((middle / total - .16) / .34, 0, 1)       # ah: much between 500 and 1200 Hz
    bright = np.clip((ee / total - .14) / .26, 0, 1)
    dark = np.clip((low / total - .52) / .25, 0, 1) * (1 - bright)
    sharp = np.clip((hiss / (body + hiss + 1) - .45) / .3, 0, 1)  # s, sh, t: teeth nearly shut, lips apart
    opened = strength * (.32 + .68 * vowel) * (1 - .8 * sharp) + .12 * sharp * (hiss > .15 * top)
    wide = strength * bright * .75 + .45 * sharp * (hiss > .15 * top)
    rounded = strength * dark * .85
    return np.stack([follow(opened), follow(wide, .06, .09), follow(rounded, .06, .09)], 1)


def cast_hash(ids):
    h = 2166136261
    for i in ids:
        h = ((h ^ i) * 16777619) & 0xFFFFFFFF
    return h


def film(job):
    path, disc, number, start = job
    with open(path, 'rb') as f:
        f.seek(start)
        data = f.read(24_000_000)
    _, chunks = next(streams(data))
    name = f'{disc}.{number}'
    lines = captions(data, chunks)
    frames, ids = actors(data, chunks)
    who = speakers(name, len(lines))
    first = next((n for kind, _, n in chunks if kind == 3), 0)
    runs, track = [], {}
    if set(who) - {'X'}:
        v = voice(*sound(data, chunks, decoder()))
        for i, (at, length, _) in enumerate(lines):
            if who[i] not in SPEAKERS:
                continue
            begin = at / CAPTION - .08
            end = (at + length) / CAPTION + .25
            if i + 1 < len(lines) and lines[i + 1][0] / CAPTION - .08 > begin:
                end = min(end, lines[i + 1][0] / CAPTION - .08)
            a, b = max(0, int(begin * STEP)), min(len(v), int(end * STEP))
            if b - a < 6:
                continue
            m = mouth(v[a:b])
            fade = min(9, len(m) // 3)  # shut at both ends
            m[-fade:] *= np.linspace(1, 0, fade)[:, None]
            row = track.setdefault(who[i], np.zeros((frames + 2, 3)))
            f0, f1 = int(np.ceil(a / STEP * 30)), min(frames + 1, int(b / STEP * 30))
            for f in range(f0, f1 + 1):
                row[f] = np.maximum(row[f], m[min(len(m) - 1, max(0, int(round(f / 30 * STEP)) - a))])
    for letter, row in track.items():
        q = np.clip(np.round(row * 255), 0, 255).astype(np.uint8)
        busy = q.max(1) > 5
        f = 0
        while f < len(q):
            if not busy[f]:
                f += 1
                continue
            e = f
            while e < len(q) and busy[e:e + 6].any():
                e += 1
            runs.append((SPEAKERS.index(letter) + 1, f, q[f:e]))
            f = e
    return name, frames, cast_hash(ids), first, runs


def main():
    jobs = []
    for disc, path in enumerate(sys.argv[1:3], 1):
        data = Path(path).read_bytes()
        jobs += [(path, disc, i, start) for i, (start, _) in enumerate(streams(data)) if f'{disc}.{i}' in LINES]
    with multiprocessing.get_context('fork').Pool(4) as pool:
        films = pool.map(film, jobs, 1)
    seen, out = set(), b''
    count = spoken = 0
    for name, frames, cast, first, runs in films:
        if not runs or (frames, cast, first) in seen:
            continue
        seen.add((frames, cast, first))
        count += 1
        out += struct.pack('<4I', frames, cast, first, len(runs))
        for who, start, q in runs:
            raw = q.tobytes()
            out += struct.pack('<3I', who, start, len(q)) + raw + b'\0' * (-len(raw) % 4)
            spoken += len(q)
    Path(sys.argv[3]).write_bytes(b'SPEECH01' + struct.pack('<I', count) + out)
    print(f'{count} films, {spoken / 30 / 60:.1f} minutes of speech, {len(out) / 1e3:.0f} kB')


if __name__ == '__main__':
    main()
