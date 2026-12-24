"""Films and voices of MGS1 (DEMO.DAT, VOX.DAT): sound, subtitles, actors and movement frames.

A stream starts on a sector with a header chunk and is a run of chunks: type (1 byte), size with these 4 bytes (3 bytes), data.
    10 announces a kind of chunk   02 sound header   01 sound (PS1 ADPCM)   03/04 subtitles   05 film frames   F0 end
"""
import struct


def streams(data):
    """Offset and chunks of every stream in the file."""
    at = 0
    while at + 8 <= len(data):
        if data[at] != 0x10 or data[at + 1:at + 4] != b'\x08\0\0':
            at += 2048
            continue
        p, chunks = at, []
        while p + 4 <= len(data):
            kind, size = data[p], struct.unpack_from('<I', data, p)[0] >> 8
            if kind == 0 and size == 0:   # filler up to the next sector
                p = (p + 2048) // 2048 * 2048
                continue
            if size < 4 or kind not in (0x10, 1, 2, 3, 4, 5, 0xF0):
                break
            chunks.append((kind, p + 4, size - 4))
            p += size
            if kind == 0xF0:
                break
        yield at, chunks
        at = (p + 2047) // 2048 * 2048


def captions(data, chunks):
    """(first frame, frames, text) of every subtitle; a film runs at 30 frames a second."""
    out = []
    for kind, p, size in chunks:
        if kind != 3:
            continue
        at, end = p + struct.unpack_from('<H', data, p + 10)[0], p + size
        while at + 16 <= end:
            step, start, length = struct.unpack_from('<3I', data, at)
            stop = data.find(b'\0', at + 16)
            text = data[at + 16:stop].replace(b'\x80|', b' ').decode('latin-1')
            if text:
                out.append((start, length, text))
            if not step:
                break
            at += step
    return out


def actors(data, chunks):
    """Length in frames and the file ids of the models on stage, from the film's first frame record."""
    p = next(p for kind, p, _ in chunks if kind == 5)
    _, frames, _, models, _, first = struct.unpack_from('<6I', data, p)
    return frames, [struct.unpack_from('<I', data, p - 4 + first + i * 20 + 8)[0] & 0xFFFF for i in range(models)]
