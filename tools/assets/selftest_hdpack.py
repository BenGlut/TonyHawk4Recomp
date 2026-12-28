#!/usr/bin/env python3
"""selftest_hdpack.py: make a small disc image with made-up pictures (no game data), run thps4_hdpack.py on it as the launcher does, and check
the pack. Used by the kit tests. With --ai it also downloads Real-ESRGAN and runs pass 2; without a usable graphics card it must keep pass 1."""
import os, random, re, struct, subprocess, sys, tempfile, time, zlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.dont_write_bytecode = True
import thps4_hdpack as tool, thps4_textures as t, dualpass as d
TOOL = os.path.join(here, 'thps4_hdpack.py'); cpp = os.path.join(here, '..', '..', 'mods', 'plugins', 'thps4_hd_textures.cpp')
if os.path.isfile(cpp):
    v = int(re.search(r'kToolVersion = (\d+)', open(cpp, encoding='utf-8').read()).group(1))
    assert v == tool.VERSION, 'kToolVersion (%d) and VERSION (%d) differ: the launcher would make the pack at every start' % (v, tool.VERSION)
IMAGES = 'thps4-texture-replacements'; rnd = random.Random(1); u32 = lambda *v: struct.pack('<%dI' % len(v), *v); up = lambda b: b + bytes(-len(b) % 4)
MANY = 2000; GREY = [i * 2 * 0x421 for i in range(16)]; DISC = [GREY[3], *GREY[1:3], t.KEY, *GREY[4:]]
BALL = [[(3 if x < 16 else 9) if (x - 15.5) ** 2 + (y - 15.5) ** 2 < 225 else 0 for x in range(32)] for y in range(32)]
four = lambda rows: b''.join(bytes(a | b << 4 for a, b in zip(r[::2], r[1::2])) for r in rows)

def model():
    """a .psx file: no object, one mesh, many textures of 16 colours that share a palette, whose hole is entry 3"""
    noise = [[[rnd.randrange(1, 16) for _ in range(16)] for _ in range(4)] for _ in range(MANY)]
    data = [(32, 32, four([[{0: 3, 3: 0}.get(v, v) for v in r] for r in BALL]))] + [(16, 4, four(n)) for n in noise]
    head = b'\4\0\2\0' + u32(16, 0, 1); body = u32(0xFFFFFFFF, 7, 0) + u32(1, 99) + struct.pack('<16H', *DISC) + u32(0)
    at = len(head) + len(body) + 4 + 4 * len(data); offsets = []; tail = b''
    for i, (w, h, px) in enumerate(data): offsets.append(at + len(tail)); tail += u32(0, 16, 99, i) + struct.pack('<HH', w, h) + px
    return head + body + u32(len(data), *offsets) + tail

def bitmap(w, h, colours):
    """a bitmap of 256 colours, its last row first; fewer colours: a short palette"""
    pal = b''.join(bytes((i, i, i, 0)) if i else bytes((255, 0, 255, 0)) for i in range(colours)); at = 54 + len(pal)
    rows = [bytes(1 + (x + y) % (colours - 1) for x in range(w)) for y in range(h)]
    return b'BM' + u32(0, 0, at) + u32(40, w, h) + struct.pack('<HH', 1, 8) + u32(0, 0, 0, 0, colours, 0) + pal + b''.join(up(r) for r in reversed(rows)), rows

def font():
    letters = [(3, 7 + i % 2, 9, 11) for i in range(59)]
    return u32(59) + b''.join(u32(*g) for g in letters) + struct.pack('<16H', *[0x8000 | i * 2 * 0x421 for i in range(15)], 0) + b''.join(up(bytes(rnd.randrange(256) for _ in range(g[0] * 2 * g[1]))) for g in letters)

def image(path):
    """a raw disc image with CD.HED and CD.WAD"""
    wide, rows = bitmap(512, 40, 256); small, _ = bitmap(21, 12, 40)
    pre = u32(2) + up(b's2small.bmp\0') + u32(len(small)) + up(small) + up(b'letters.fnt\0') + u32(len(font())) + up(font())
    files = [model(), wide, pre]; wad = hed = b''
    for i, b in enumerate(files): hed += u32(0x100 + i, len(wad), len(b)); wad += b.ljust((len(b) + 2047) // 2048 * 2048, b'\0')
    def item(name, lba, size, folder):
        n = name.encode(); r = struct.pack('<BBIIII7sBBBHHB', 0, 0, lba, 0, size, 0, b'\0' * 7, 2 if folder else 0, 0, 0, 1, 0, len(n)) + n
        r += b'\0' * (len(r) & 1); return bytes([len(r)]) + r[1:]
    sec = {21: hed}; sec.update({22 + i // 2048: wad[i:i + 2048] for i in range(0, len(wad), 2048)})
    sec[20] = b''.join(item(*i) for i in [('\0', 20, 2048, True), ('\1', 20, 2048, True), ('CD.HED;1', 21, len(hed), False), ('CD.WAD;1', 22, len(wad), False)])
    sec[16] = b'\1CD001\1\0' + b'\0' * 148 + item('\0', 20, 2048, True); head = b'\0' + b'\xff' * 10 + b'\0\0\0\0\2' + bytes(8)      # raw sectors of 2352 bytes, mode 2
    with open(path, 'wb') as f:
        for n in range(22 + len(wad) // 2048): f.write(head + sec.get(n, b'').ljust(2048, b'\0') + bytes(280))
    return rows

def launch(disc, out, *more):                          # the launcher keeps stdin open until the player cancels
    return subprocess.Popen([sys.executable, '-I', '-B', TOOL, disc, '--out', out, '--jobs', '2', '--launcher', *more], stdin=subprocess.PIPE, stdout=subprocess.PIPE)

def main():
    with tempfile.TemporaryDirectory() as folder:
        disc = os.path.join(folder, 'disc.bin'); rows = image(disc); found = list(t.textures(t.Disc(disc))); assert len(found) == 1 + MANY + 3 + 1 + 59, 'the reader found %d textures' % len(found)
        assert found[0].pal == (0, *(c | 0x8000 for c in GREY[1:])) and found[0].data == four(BALL), 'the hole is not exchanged with the first entry'
        found = [found[0], *found[-63:]]
        assert [f.words for f in found[1:4]] == [127, 127, 2] and found[2].data[:254] == rows[0][254:508], 'a wide picture is not cut as the game does'
        assert found[4].words == 12 and found[4].data[21:24] == bytes(3) and found[4].part[3], 'the end of a row, or a short palette, is not seen'
        out = os.path.join(folder, 'pack'); t0 = time.time(); p = launch(disc, out, *sys.argv[1:]); lines = p.stdout.read().splitlines()
        assert p.wait(900) == 0 and lines[-1].startswith(b'@1.000 '), lines[-3:]
        made = os.path.join(out, IMAGES); names = set(os.listdir(made)); print('whole run: %d pictures, %.1f s, last %r' % (len(names), time.time() - t0, lines[-1]))
        for f in found: assert any(n.startswith('%08x' % zlib.crc32(f.data)) or n.startswith('%08X' % zlib.crc32(f.data)) for n in names), 'no picture for ' + f.where
        assert os.path.isfile(os.path.join(out, 'Hashes.ini')) and os.path.isfile(os.path.join(out, 'status.txt'))
        ball = next(n for n in names if n.lower().startswith('%08x-' % zlib.crc32(found[0].data)))      # pass 1 alone: the index picture, red = entry of the palette
        w, h, c, b = d.read_png(os.path.join(made, ball)); assert (w, h) == (128, 128), 'the picture is not 4 times larger'
        ink = {sum(b[(y * w + x) * c + (0 if 'index' in ball else 3)] != 0 for x in range(w)) for y in range(h)}; assert len(ink) > 16, 'the outline of a round picture is not rounded'
        gone = os.path.join(folder, 'cancel'); p = launch(disc, gone); p.stdout.readline(); p.stdin.close(); p.stdout.read(); rc = p.wait(60)
        rest = os.path.isdir(gone) and os.listdir(gone); assert rc != 0 and not rest, 'cancel: rc %d, left behind %r' % (rc, rest); print('cancel: rc %d, nothing left' % rc)
        if '--ai' in sys.argv: assert b'pass 2 (AI)' in lines[-1] or b'Pass 2 left out' in lines[-1], lines[-1]
    print('thps4_hdpack self test: OK')
if __name__ == '__main__': main()
