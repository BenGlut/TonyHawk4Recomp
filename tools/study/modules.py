#!/usr/bin/env python3
"""modules.py [ram dump]: the relocatable code modules of CD.WAD (<name>.bin + <name>.rel), read from the disc in ISO/.
Read in SLES_039.56: 0x80024D80 loads a module on the heap, 0x80025088 relocates it (words offset|tag: 0 word, 1 HI16 + addend word, 2 LO16,
3 jump, end 0xFFFFFFFF: the engine's "counted" kinds); live modules are a list from 0x800D6254 (+0 exit, +4 base, +8 id, +0x2C next).
Without a dump: the modules. With one (tools/run/walk.py ram:<name>, or the running game with "live"): which module sits where."""
import glob, os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxfile import Disc
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); HEAD = 0x800D6254
NAMES = 'EdMod mainmenu playsel levelsel cresel creedit cresave statedit tricksel multisel handicap options equipsel carsel credits'.split()
def name_hash(s):
    """0x80024D0C: the key of a file in CD.HED ('mainmenu.bin') and of a live module ('mainmenu')."""
    h = 0xFFFFFFFF
    for c in s.encode():
        b = (c ^ h) & 0xFF
        for _ in range(8):
            h = (h << 1 | h >> 31) & 0xFFFFFFFF
            if b & 1: h ^= 0xEDB88320
            b >>= 1
    return h
FILES = {name_hash(n + '.bin'): n for n in NAMES}; LIVE = {name_hash(n): n for n in NAMES}
u32 = lambda b, o: struct.unpack_from('<I', b, o)[0]
def parse(r):
    v = struct.unpack(f'<{len(r) // 4}I', r[:len(r) & ~3]); out = []; i = 0
    while i < len(v) and v[i] != 0xFFFFFFFF:
        t = v[i] & 3; out.append((v[i] & ~3, t, v[i + 1] if t == 1 else 0)); i += 2 if t == 1 else 1
    return out if i < len(v) else None
def relocate(b, rel, base):
    b = bytearray(b)
    for o, t, add in rel:
        x = u32(b, o)
        if t == 0: x = x + base & 0xFFFFFFFF
        elif t == 1: x = x & 0xFFFF0000 | (base + add + 0x8000 & 0xFFFFFFFF) >> 16
        elif t == 2: x = x & 0xFFFF0000 | x + base & 0xFFFF
        else: x = x & 0xFC000000 | ((x & 0x3FFFFFF) + (base >> 2)) & 0x3FFFFFF
        struct.pack_into('<I', b, o, x)
    return bytes(b)
def modules():
    """[(name or hash, bytes, relocations)]: pairs of neighbours in CD.WAD, and pairs inside its .pre archives."""
    d = Disc(glob.glob(f'{W}/ISO/*.cue')[0]); f = {p: (l, s) for p, l, s, _ in d.files()}; h = d.read(*f['CD.HED']); w = d.read(*f['CD.WAD'])
    e = sorted(((o, k, s) for k, o, s in (struct.unpack_from('<III', h, i) for i in range(0, len(h) - 11, 12)) if s)); out = []
    sig = lambda b: b[:2] == b'\0\0' and b[2:4] == b'\x02\x3c'
    for (o, k, s), (o2, k2, s2) in zip(e, e[1:]):
        b = w[o:o + s]
        if sig(b) and u32(w, o2) == 1:
            r = parse(w[o2:o2 + s2]); r and all(x[0] + 4 <= s for x in r) and out.append((FILES.get(k, f'{k:08x}'), b, r))
        elif 0 < u32(b, 0) < 256 and b[4:20].rstrip(b'\0')[-4:] in (b'.bin', b'.rel'):              # .pre: count, then name (16), size, bytes
            p = 4; got = {}
            for _ in range(u32(b, 0)):
                if p + 20 > s: break
                name = b[p:p + 16].split(b'\0')[0].decode('latin1'); z = u32(b, p + 16); got[name] = b[p + 20:p + 20 + z]; p = (p + 20 + z + 3) & ~3
            for name in got:
                if name.endswith('.bin') and name[:-4] + '.rel' in got: out.append((name[:-4], got[name], parse(got[name[:-4] + '.rel'])))
    return out
if __name__ == '__main__':
    M = modules()
    if len(sys.argv) < 2:
        for n, b, r in M: print(f'{n:10s} {len(b):#8x} bytes {len(r):5d} relocations')
        print(len(M), 'modules'); sys.exit()
    ram = open(sys.argv[1], 'rb').read(); p = u32(ram, HEAD & 0x1FFFFF); seen = 0
    while p >> 24 == 0x80 and seen < 32:
        q = p & 0x1FFFFF; base = u32(ram, q + 4); a = base & 0x1FFFFF; seen += 1
        best = max(((sum(x == y for x, y in zip(relocate(b, r, base), ram[a:a + len(b)])) / len(b), n, len(b)) for n, b, r in M))
        print(f'{best[1]:10s} at {base:#x}..{base + best[2]:#x} id {LIVE.get(u32(ram, q + 8), hex(u32(ram, q + 8)))} same bytes {best[0]:.4f}'); p = u32(ram, q + 0x2C)
    print(seen, 'modules in memory')
