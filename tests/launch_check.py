"""Launch the packaged Windows build on the real GPU, without a visible window, and report what it did.

    <package>\\python\\python.exe -X utf8 launch_check.py <package> <output> [--frames N] [--height H]
                                  [--capture-every N] [--input FILE] [--fast]

Uses the player's imported discs but its own memory cards and states, so the player's saves are
never touched. --fast shortens the emulated frame period: useful to reach a scene, not to time it.
"""
import argparse
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import time
import zlib
from pathlib import Path


def png(ppm):
    data = ppm.read_bytes()
    fields, at = [], 0
    while len(fields) < 4:
        end = min(i for i in (data.find(b' ', at), data.find(b'\n', at)) if i >= 0)
        if end > at:
            fields.append(data[at:end])
        at = end + 1
    w, h = int(fields[1]), int(fields[2])
    px = data[at:]
    rows = b''.join(b'\0' + px[y * w * 3:(y + 1) * w * 3] for y in range(h))
    def chunk(tag, body):
        return struct.pack('>I', len(body)) + tag + body + struct.pack('>I', zlib.crc32(tag + body))
    ppm.with_suffix('.png').write_bytes(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 2, 0, 0, 0))
                                        + chunk(b'IDAT', zlib.compress(rows, 1)) + chunk(b'IEND', b''))
    ppm.unlink()
    sample = px[::997]
    return w, h, sum(v > 16 for v in sample) / max(1, len(sample))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('package', type=Path)
    p.add_argument('output', type=Path)
    p.add_argument('--frames', type=int, default=3000, help='VBlanks; 60 are one second')
    p.add_argument('--height', type=int, default=1080)
    p.add_argument('--capture-every', type=int, default=600, help='0 disables captures')
    p.add_argument('--input', type=Path, help='lines of: first_vblank last_vblank button')
    p.add_argument('--fast', action='store_true')
    p.add_argument('--high-priority', action='store_true', help='for timing while the PC does other work')
    p.add_argument('--as-played', action='store_true', help='no counters or GPU timers: they cost a lot of speed')
    p.add_argument('--muted-card', action='store_true', help='give the sound to the real sound card, at volume zero: for the clock of the card')
    p.add_argument('--record-audio', action='store_true', help='write the sound to audio.raw instead of the speakers')
    p.add_argument('--no-ao', action='store_true', help='ambient occlusion off')
    p.add_argument('--runtime', type=Path, help='another mgs-runtime.exe in the package bin folder')
    p.add_argument('--catch-up', help='late VBlanks the game may repay (patch 0003); 0 is the old pacing')
    p.add_argument('--visible', action='store_true', help='show the window: Windows 11 slows the timers of hidden ones')
    p.add_argument('--vsync', choices=('on', 'off'), help='override how pictures are handed to the screen')
    p.add_argument('--env', action='append', default=[], metavar='NAME=VALUE', help='extra variable for the game')
    p.add_argument('--save-at', type=int, help='write a state at this VBlank and exit (runs without graphics)')
    p.add_argument('--load', type=Path, help='output folder of an earlier --save-at run, to start from its state')
    p.add_argument('--disc2', action='store_true', help='start with the second disc in the drive: films after the lift to REX')
    a = p.parse_args()
    root, out = a.package.resolve(), a.output.resolve()
    out.mkdir(parents=True, exist_ok=False)
    sys.path.insert(0, str(root / 'scripts'))
    import mgs_alpha as m
    paths = m.user_paths(override=root / 'userdata')
    media, _ = m.installed(paths)
    options = dict(m.settings(paths), presentation_height=a.height, fullscreen=False)
    if a.no_ao:
        options['ambient_occlusion'] = False
    text = m.runtime_config(paths, media, options)
    for key, name in (('memory_cards', 'cards'), ('savestates', 'states')):
        (out / name).mkdir()
        text = text.replace((paths.data / key).as_posix(), (out / name).as_posix())
    if a.disc2:
        text = text.replace('disc1.cue', 'disc?.cue').replace('disc2.cue', 'disc1.cue').replace('disc?.cue', 'disc2.cue')
    if a.muted_card:
        text = re.sub(r'(?m)^mute = \w+', 'mute = true', text)
        assert 'mute = true' in text
    if a.vsync:
        text = re.sub(r'(?m)^vsync = \w+', f"vsync = {'true' if a.vsync == 'on' else 'false'}", text)
    (out / 'runtime.toml').write_text(text, encoding='utf-8')
    env = {k: v for k, v in os.environ.items() if not k.startswith(('PS1_', 'VK_', 'SDL_'))}
    env.update(PS1_MGS_MESH_REPLAY='1', PS1_MGS_ASSET_CACHE=str(media / 'assets.mgsc'), PS1_PRESENT_WINDOWED='1',
               PS1RECOMP_VULKAN_SHADER_DIR=str(root / 'bin/shaders'), PS1_VULKAN_HIDDEN_WINDOW='1',
               PS1_VULKAN_REQUIRE_HARDWARE='1', PS1_VULKAN_GPU_TIMINGS='1', SDL_AUDIODRIVER='dummy',
               PS1_EXIT_VBLANK=str(a.frames), PS1_METRICS=str(out / 'metrics.json'),
               PS1_DIAGNOSTIC_SAVESTATE_DIR=str(out / 'states'))
    if a.fast:
        env['PS1_VBLANK_PERIOD_US'] = '4000'
    if a.load:
        for f in (a.load / 'states').glob('*.ps1s'):
            shutil.copy2(f, out / 'states' / f.name)
        # The loaded state brings its own VBlank counter, so the limit counts from the load.
        env.pop('PS1_EXIT_VBLANK')
        env.update(PS1_AUTOLOAD_VBLANK='1', PS1_EXIT_AFTER_LOAD_VBLANKS=str(a.frames))
    if a.save_at:
        env.update(PS1_AUTOSAVE_VBLANK=str(a.save_at), PS1_EXIT_AFTER_AUTOSAVE='1', PS1_DIAGNOSTIC_HEADLESS='1',
                   PS1_VBLANK_PERIOD_US='1000', SDL_VIDEODRIVER='dummy')
    if a.input:
        env['PS1_INPUT_SCRIPT'] = str(a.input.resolve())
    if a.capture_every:
        env.update(PS1_VULKAN_REPLAY_READBACK='all', PS1_VULKAN_REPLAY_READBACK_INTERVAL=str(a.capture_every),
                   PS1_VULKAN_REPLAY_READBACK_DUMP_DIRECTORY=str(out / 'gpu'))
    if a.catch_up:
        env['PS1_MGS_CATCH_UP'] = a.catch_up
    if a.visible:
        env.pop('PS1_VULKAN_HIDDEN_WINDOW')
    if a.record_audio:
        env.update(SDL_AUDIODRIVER='disk', SDL_DISKAUDIOFILE=str(out / 'audio.raw'))
    if a.muted_card:
        env.pop('SDL_AUDIODRIVER')
    if a.as_played:
        for key in ('PS1_METRICS', 'PS1_VULKAN_GPU_TIMINGS'):
            env.pop(key)
    env.update(e.split('=', 1) for e in a.env)
    start = time.monotonic()
    with (out / 'runtime.log').open('wb') as log:
        try:
            code = subprocess.run([str(a.runtime.resolve() if a.runtime else root / 'bin/mgs-runtime.exe'), '--config', str(out / 'runtime.toml')], cwd=root,
                                  env=env, stdout=log, creationflags=subprocess.HIGH_PRIORITY_CLASS if a.high_priority else 0, stderr=subprocess.STDOUT, timeout=a.frames / 60 * 2 + 60).returncode
        except subprocess.TimeoutExpired:
            code = 'timeout'
    seconds = time.monotonic() - start
    if a.save_at:
        print(f'exit={code} wall={seconds:.1f}s states:', [f.name for f in (out / 'states').rglob('*') if f.is_file()])
        return code
    if a.as_played:
        print(f'exit={code} wall={seconds:.3f}')
        return code if isinstance(code, int) else 1
    metrics = json.loads((out / 'metrics.json').read_text()) if (out / 'metrics.json').exists() else {}
    counters, state = metrics.get('counters', {}), metrics.get('state', {})
    print(f'exit={code} wall={seconds:.1f}s vblanks={counters.get("timing.vblank")} of {a.frames}')
    print('interpreter fallbacks:', {k: v for k, v in counters.items() if k.startswith('mips.') and v} or 'none')
    for source in (state, counters):
        for k in sorted(source):
            if any(s in k for s in ('device', 'elapsed', 'gpu.', 'vulkan_gpu', 'present', 'complete_instance', 'missing')):
                print(f'  {k} = {source[k]}')
    for ppm in sorted((out / 'gpu').rglob('*.ppm')):
        w, h, lit = png(ppm)
        print(f'  capture {ppm.stem}: {w}x{h}, {lit:.0%} not black')
    return 0 if code == 0 and (counters.get('timing.vblank') or 0) >= a.frames else 1


if __name__ == '__main__':
    sys.exit(main())
