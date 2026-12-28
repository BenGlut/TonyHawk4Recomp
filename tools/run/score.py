#!/usr/bin/env python3
"""score.py: into the first level, then five jumps with a trick: after each one a picture and the 2 MB of memory (logs/shots, kept by run.sh), to find where
the game holds the score, the combo and the place of the skater. The pictures say the figures, tools/study compares the dumps."""
from thps4 import *
into_level()
def dump(name):
    with open(f'{OUT}/{name}.bin', 'wb') as f:
        for a in range(0x80000000, 0x80200000, 0x4000): f.write(ram(a, 0x4000))
    print(name, 'skater', hex(u32(SKATER)), flush=True)
dump('0'); shot('0')
for i, trick in enumerate(('SQUARE+LEFT', 'SQUARE+RIGHT', 'CIRCLE+LEFT', 'SQUARE+UP', 'CIRCLE+RIGHT'), 1):
    press('UP', hold=60, after=0); press('CROSS+UP', hold=25, after=3); press(trick, hold=8 if trick[0] == 'S' else 18, after=0)
    shot(f'{i}-air'); frames(110); dump(str(i)); shot(f'{i}')
