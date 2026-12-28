#!/usr/bin/env python3
"""textures.py <video memory>...: which textures of the disc sit in the video memory as they are on the disc (files of tools/run/vram.py).
A texture's rows are searched on every word; its palette too."""
import collections, glob, os, sys
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); sys.path.insert(0, W + '/tools/assets')
import struct
from thps4_textures import Disc, textures
T = [t for t in textures(Disc(glob.glob(f'{W}/ISO/{"Europe/" if os.environ.get("DISC") == "2" else ""}*.cue')[0]))]
print(len(T), 'textures,', len({(t.words, t.h, t.data) for t in T}), 'different;', collections.Counter((t.bits, t.where.count('/')) for t in T))
for path in sys.argv[1:]:
    v = open(path, 'rb').read(); hit = {}; pals = set(); files = collections.Counter()
    for t in {(t.words, t.h, t.data): t for t in T}.values():
        n = t.words * 2; r = next((r for r in range(t.h) if len(set(t.data[r * n:r * n + n])) > 3), None)
        if r is None: continue                                                   # a plain colour: it would be found anywhere
        row = t.data[r * n:r * n + n]; p = v.find(row)
        while p >= 0:
            y, x = divmod(p, 2048); y -= r
            if not p & 1 and x + n <= 2048 and y >= 0 and y + t.h <= 512 and all(v[(y + k) * 2048 + x:(y + k) * 2048 + x + n] == t.data[k * n:k * n + n] for k in range(t.h)):
                hit[x // 2, y] = t; files[t.where] += 1; q = struct.pack('<%dH' % len(t.pal), *t.pal); at = v.find(q[2:]); pals.add((t.bits, 'palette as on the disc' if at >= 0 else 'palette changed')); break
            p = v.find(row, p + 1)
    words = sum(t.words * t.h for t in hit.values()); print(os.path.basename(path), len(hit), 'textures,', words, 'words of', 1024 * 512, sorted(pals)); print('   ', files.most_common(12))
