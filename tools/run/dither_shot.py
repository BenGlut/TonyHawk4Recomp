#!/usr/bin/env python3
"""dither_shot.py: in the built program, with HD Textures on: into the first level, the HD share and the composed textures of 10 s of skating, then
the pause screen with the console's dithering ("on") and with the fine one, two pictures of the same frozen street. Start it through player.sh look."""
from thps4 import *
def hd(): return call('hd_textures')
into_level()
a = hd(); t = time.time()
for i in range(10): put(1, 'UP'); frames(40); put(1, 'UP+CROSS'); frames(10)
put(1); b = hd(); d = time.time() - t
share = [b['applied_draws'] - a['applied_draws'], b['draw_queries'] - a['draw_queries']]
say(f'HD: {share[0]} of {share[1]} textured draws, {100 * share[0] / max(share[1], 1):.1f} %; pictures in the pack {b["replacement_count"]}; '
    f'composition_builds a second {(b.get("composition_builds", 0) - a.get("composition_builds", 0)) / d:.1f}')
if not share[0]: fail('nothing was drawn with HD')
press('START', after=100)
for mode, name in ((1, 'on'), (2, 'fine')):
    r = call('dithering', mode=mode); frames(20); say('dithering', name, r.get('mode')); shot(f'dither-{name}')
report(); print('LOOK OK')
