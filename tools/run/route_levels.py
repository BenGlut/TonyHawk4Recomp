#!/usr/bin/env python3
"""route_levels.py <level>: from power-on into free skate on one level (index in thps4.LEVELS), every level open (thps4.unlock_levels), then
30 s of skating with a picture every 5 s. With GAME_HD (run.sh), the share of the textured draws of those 30 s that took an HD
picture is printed and written to logs/hd-level.json. Fails if the level does not load, the skater stops living, or code nobody translated is called."""
import json, random, sys
from thps4 import *
CHOICE = 0x800DAC38                                                      # French program: the level highlighted on the level choice
want = int(sys.argv[1]); name = LEVELS[want]; rnd = random.Random(want)
reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); frames(100); unlock_levels()
for k in 'DOWN DOWN CROSS CROSS CROSS'.split(): press(k, after=100)
frames(600); shot('choice-first')
way = 'RIGHT DOWN'.split() if want == 5 else ['RIGHT'] * 3          # Kona: the walk by chance may miss it
for i in range(80):
    at = u32(CHOICE); say('choice', at)
    if at == want: break
    press(way[i] if i < len(way) else rnd.choice(['LEFT', 'RIGHT', 'UP', 'DOWN']), after=60)
else: fail(f'the choice never reached level {want}')
frames(60); shot('choice')
reach('loaded', lambda: u32(SKATER) >> 24 == 0x80 and not names(), keys='CROSS', patience=100)
reach('level', alive, keys='CROSS', patience=100); frames(200); shot('skate-0')
def hd():
    r = call('hd_textures'); return [r['applied_draws'], r['draw_queries']]
before = hd() if os.environ.get('GAME_HD') else None
for i in range(30):                                                      # 30 x 50 pictures = 30 s of the game
    turn = rnd.choice(['', '', '+LEFT', '+RIGHT'])
    put(1, 'UP' + turn); frames(20); put(1, 'CROSS' + turn); frames(20); put(1, 'UP'); frames(10)
    if i % 5 == 4: shot(f'skate-{(i + 1) // 5}')
put(1)
if before:
    a, d = (x - y for x, y in zip(hd(), before)); say(f'HD {name}: {a} of {d} textured draws, {100 * a / max(d, 1):.1f} %')
    json.dump({name: [a, d]}, open(f'{W}/logs/hd-level.json', 'w'))
    if not d or not a: fail('nothing was drawn with HD')
if names(): fail(f'the game left the level: {names()}')
put(1, 'UP'); n = changed(100); put(1); say(f'{name}: {n} of 256 words of the skater changed in 100 frames')
if n < 10: fail('the skater does not move')
report(); print('ROUTE OK', name)
