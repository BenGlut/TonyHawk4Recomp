"""thps4_textures.py: the textures of Tony Hawk's Pro Skater 4 (PS1, French or English disc). Python 3, standard library only; reads only.

Everything sits in CD.WAD, listed by CD.HED (hash of the name, offset, size). Two kinds of picture:
  .psx  models and their textures. After the models: tags up to 0xFFFFFFFF, one name a mesh, the names of the textures, palettes of 16 then of 256
        colours (hash, colours), textures (see-through or not, size of the palette, hash of the palette, name, w, h, the bytes, rows of whole words)
  .bmp  Windows bitmaps of 16 or 256 colours, the last row first: menus, loading screens
  .fnt  the letters of the menus and of the score
Some of them are inside .pre archives: count, then name (ended by 0, up to a multiple of 4), size, the bytes, up to a multiple of 4."""
import collections, os, re, struct
Tex = collections.namedtuple('Tex', 'words h bits data pal see where part', defaults=(None,))
# data: the rows as the video memory wants them; w in texels = words * 16 / bits. see: 0 or 1 for a texture of a model, None for the others.
# part: for a bitmap (its rows of dots, x and y of this piece, True when its palette is shorter than what the game puts: the end is then unknown)
u32 = lambda b, o: struct.unpack_from('<I', b, o)[0]

class Disc:
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            m = re.search(r'FILE\s+"([^"]+)"', open(path, encoding='utf-8', errors='replace').read())
            if not m: raise ValueError('no FILE line in ' + path)
            path = os.path.join(os.path.dirname(path), m[1])
        self.f = open(path, 'rb'); r = self.sector(16)
        if r[1:6] != b'CD001': raise ValueError(path + ' is not a raw disc image (2352 bytes a sector)')
        root = self.read(u32(r, 158), u32(r, 166)); self.files = {}; p = 0
        while p < len(root):
            n = root[p]
            if not n: p = (p // 2048 + 1) * 2048; continue
            self.files[root[p + 33:p + 33 + root[p + 32]].decode('latin1').split(';')[0]] = u32(root, p + 2), u32(root, p + 10); p += n
    def sector(self, n): self.f.seek(n * 2352); s = self.f.read(2352); return s[24:2072] if len(s) == 2352 and s[15] == 2 else s[16:2064]
    def read(self, lba, size): return b''.join(self.sector(lba + i) for i in range((size + 2047) // 2048))[:size]

def members(disc):
    """(name or hash, bytes) of each file of CD.WAD, those inside archives too"""
    if not {'CD.HED', 'CD.WAD'} <= set(disc.files): raise ValueError("no CD.WAD on this disc: is this Tony Hawk's Pro Skater 4?")
    h, w = disc.read(*disc.files['CD.HED']), disc.read(*disc.files['CD.WAD'])
    for k, o, s in sorted((struct.unpack_from('<III', h, i) for i in range(0, len(h) - 11, 12)), key=lambda e: e[1]):
        if not s: continue
        b = w[o:o + s]; yield '%08x' % k, b
        if s > 24 and 0 < u32(b, 0) < 256 and re.match(rb'[\w\-. ]+\.\w{2,3}\0', b[4:40]):
            p = 4
            for _ in range(u32(b, 0)):
                e = b.find(b'\0', p); q = (e + 4) & ~3
                if e < 0 or q + 4 > s: break
                z = u32(b, q); yield '%08x/%s' % (k, b[p:e].decode('latin1')), b[q + 4:q + 4 + z]; p = (q + 4 + z + 3) & ~3

KEY = 0x7C1F        # the colour that stands for a hole
def shown(pal):
    """a palette as the game puts it into the video memory (compared there): the hole is 0, every other colour has bit 15"""
    return tuple(0 if c & 0x7FFF == KEY else c | 0x8000 for c in pal)

def first(pal, data, bits):
    """a texture of a model whose hole is not the first entry: the game exchanges the two, in the palette and in the picture"""
    k = next((i for i, c in enumerate(pal) if c & 0x7FFF == KEY), 0)
    if not k: return shown(pal), data
    swap = {0: k, k: 0}; pal = shown(pal); pal = (pal[k], *pal[1:k], pal[0], *pal[k + 1:])
    if bits == 8: return pal, data.translate(bytes(swap.get(i, i) for i in range(256)))
    return pal, data.translate(bytes(swap.get(i & 15, i & 15) | swap.get(i >> 4, i >> 4) << 4 for i in range(256)))

def psx(b, name):
    """the textures of a .psx file"""
    p = u32(b, 4)
    while u32(b, p) != 0xFFFFFFFF: p += 8 + u32(b, p + 4)
    p += 4 + 4 * u32(b, 12 + 36 * u32(b, 8)); p += 4 + 4 * u32(b, p); pal = {}
    for n in (16, 256):
        c = u32(b, p); p += 4
        if c > 4096: raise ValueError(name + ': not the expected list of palettes')
        for _ in range(c): pal[u32(b, p)] = struct.unpack_from('<%dH' % n, b, p + 4); p += 4 + 2 * n
    for q in struct.unpack_from('<%dI' % u32(b, p), b, p + 4):
        see, n, key, _, w, h = struct.unpack_from('<IIIIHH', b, q); bits = 4 if n == 16 else 8; words = (w * bits + 15) // 16
        colours, data = first(pal[key], b[q + 20:q + 20 + words * 2 * h], bits); yield Tex(words, h, bits, data, colours, see, name)

def bmp(b, name):
    """a bitmap: its rows turned the right way up, its colours in 15 bits. The game puts whole rows of the file (a multiple of 4 bytes, the end filled with
    the entry of the hole), a wide picture in pieces of 254 dots, and the backgrounds of some menus in tiles of 64 x 64 (all compared with the uploads)"""
    at, w, h, bits = u32(b, 10), *struct.unpack_from('<iixxH', b, 18)
    if bits not in (4, 8) or w <= 0 or h <= 0: return
    n = min(1 << bits, (at - 14 - u32(b, 14)) // 4); o = 14 + u32(b, 14)
    pal = shown(tuple(b[o + 4 * i + 2] >> 3 | b[o + 4 * i + 1] >> 3 << 5 | b[o + 4 * i] >> 3 << 10 for i in range(n)) + (0,) * ((1 << bits) - n))
    step = (w * bits + 31) // 32 * 4; hole = next((i for i in range(n) if not pal[i]), 0); rows = []
    for r in range(h - 1, -1, -1):
        v = b[at + r * step:at + r * step + step]; dots = v if bits == 8 else bytes(d for c in v for d in (c >> 4, c & 15))
        rows.append(dots[:w] + bytes([hole]) * (len(dots) - w))
    full = len(rows[0]); cuts = [(x, 0, 254, h) for x in range(0, full, 254)] if full > 256 else [(0, 0, full, h)]
    if (w, h) == (512, 240): cuts += [(x, y, 64, 64) for y in range(0, h, 64) for x in range(0, w, 64)]
    if name.endswith('s2blood.bmp'): cuts += [(0, y, w, 32) for y in range(0, h, 32)]
    for x, y, cw, ch in cuts:
        cut = [r[x:x + cw] for r in rows[y:y + ch]]; words = len(cut[0]) * bits // 16
        yield Tex(words, len(cut), bits, b''.join(cut if bits == 8 else (bytes(l | m << 4 for l, m in zip(r[::2], r[1::2])) for r in cut)), pal, None, name, (rows, x, y, n < 1 << bits))   # the left dot is the low half

def fnt(b, name):
    """a font: count, then for each letter its width in words, height, a height of the line and width in dots; one palette of 16 as it is shown; the letters
    in 4 bits, each up to a multiple of 4 bytes. Each letter is a picture of its own"""
    n = u32(b, 0); p = 4 + 16 * n; pal = struct.unpack_from('<16H', b, p); p += 32
    for i in range(n):
        words, h = struct.unpack_from('<2I', b, 4 + 16 * i); z = words * 2 * h
        yield Tex(words, h, 4, b[p:p + z], pal, None, name); p = p + z + 3 & ~3

def textures(disc):
    for name, b in members(disc):
        if b[:4] == b'\4\0\2\0': yield from psx(b, name)
        elif b[:2] == b'BM' and len(b) > 54: yield from bmp(b, name)
        elif b[:4] == b'\x3b\0\0\0' and len(b) > 980: yield from fnt(b, name)
