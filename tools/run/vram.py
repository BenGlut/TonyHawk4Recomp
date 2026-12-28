#!/usr/bin/env python3
"""vram.py: the video memory of the main menu and of the first level -> logs/ram/vram-<edition>-<place>.bin (1024 x 512 words, little-endian),
for tools/study/textures.py, which says which textures of the disc sit in it as they are on the disc. Never commit these files."""
import struct
from thps4 import *
def vram(name):
    b = bytearray(1024 * 512 * 2)
    for y in range(0, 512, 128):
        for x in range(0, 1024, 128):
            h = call('vram_peek', x=x, y=y, w=128, h=128)['hex']                          # each word is written with its high digit first
            v = [int(h[i:i + 4], 16) for i in range(0, 128 * 128 * 4, 4)]
            for r in range(128): struct.pack_into('<128H', b, ((y + r) * 1024 + x) * 2, *v[r * 128:r * 128 + 128])
    os.makedirs(f'{W}/logs/ram', exist_ok=True); open(f'{W}/logs/ram/vram-{os.environ.get("DISC", "1")}-{name}.bin', 'wb').write(b); shot('vram-' + name); say('video memory of', name)
put(1); reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); frames(300); vram('menu')
into_level(); vram('level')
print({k: v for k, v in call('hd_textures').items() if not isinstance(v, (dict, list))}); print(str(call('hd_uploads', x=640, y=0))[:600])
