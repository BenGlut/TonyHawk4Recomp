#!/usr/bin/env python3
"""hd_count.py: with GAME_HD=<pack folder> (run.sh): scene by scene, the engine's own count of textured draws that were drawn with an HD picture
(applied_draws of draw_queries), and every live upload that the pack does not hold, by its checksum -> logs/hd-count.json. A draw may take the
pack's index picture, which has no AI pass: run it again on a copy of the pack without the *-index.png files to know what has colours of its own."""
import json
from thps4 import *
rows = {}; old = [0, 0]
def read():
    r = call('hd_textures')
    if not r.get('replacements') or not r.get('replacement_count'): fail(f'no HD pack is loaded: {r}')
    return [r['applied_draws'], r['draw_queries']]
def scene(name):
    global old
    now = read(); d = [a - b for a, b in zip(now, old)]; miss = {}
    for y in range(4, 512, 8):
        for x in range(4, 1024, 16):
            for u in call('hd_uploads', x=x, y=y).get('uploads', []):
                if not u['in_pack'] and u['h'] > 1: miss[u['hash']] = [u['w'], u['h'], u['rect']]
    rows[name] = dict(applied=d[0], draws=d[1], not_in_pack=miss); say(name, d, f'{100 * d[0] / max(d[1], 1):.1f} % with HD,', len(miss), 'live uploads not in the pack'); shot('hd-' + name); old = read()
put(1); reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); scene('start'); frames(300); scene('main-menu')
for k, name in (('CROSS', 'career-menu'), ('DOWN', None), ('CROSS', 'skater-choice'), ('CROSS', 'level-choice')):
    press(k, after=200 if k == 'CROSS' else 40)
    if name: scene(name)
reach('loaded', lambda: u32(SKATER) >> 24 == 0x80 and not names(), keys='CROSS', patience=100); scene('loading')
reach('level', alive, keys='CROSS', patience=100); frames(100); read(); old = read()
put(1, 'UP'); frames(300); scene('level')
put(1, 'UP+RIGHT'); frames(150); put(1, 'UP'); frames(300); press('CROSS', hold=20, after=60); scene('level-2')
put(1); press('START', after=100); scene('pause')
json.dump(rows, open(f'{W}/logs/hd-count.json', 'w'), indent=1); print({k: v for k, v in call('hd_textures').items() if k in ('replacement_count', 'diagnostic', 'format')}); report(); print('HD COUNT OK')
