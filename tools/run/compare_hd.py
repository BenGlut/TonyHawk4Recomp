#!/usr/bin/env python3
"""compare_hd.py: with GAME_HD=<pack folder> (run.sh): into the first level, the skater at rest, then the same place with the HD pictures and with the
disc's own, a few VBlanks apart -> logs/compare/hd.png and original.png, for the site."""
import os
from thps4 import *
os.makedirs(f'{W}/logs/compare', exist_ok=True)
def keep(name):
    r = call('screenshot_hires', path=f'{W}/logs/compare/{name}.png'); say(name, r.get('ok'), r.get('error', ''))
    if not r.get('ok'): fail(f'no picture {name}: {r}')
# from power-on to the place where the level starts, the skater not moved: the street and its buildings
reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100)
reach('loaded', lambda: u32(SKATER) >> 24 == 0x80 and not names(), keys='CROSS', patience=100)
reach('level', alive, keys='CROSS', patience=100); put(1); frames(400)
for turn in ('a', 'b'):
    keep(f'hd-{turn}'); r = call('hd_textures', replacements=0); say('off', r.get('ok')); frames(8); keep(f'original-{turn}'); call('hd_textures', replacements=1); frames(8)
    put(1, 'UP'); frames(60); put(1); frames(400)
report(); print('COMPARE OK')
