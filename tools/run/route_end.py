#!/usr/bin/env python3
"""route_end.py ["<keys>"]: into the first level, then the keys given, a picture after each: to learn what the pause menu, the end of a run and
the save ask. Default: START, up to the last line of the pause menu (end the run), and CROSS until the menus."""
from thps4 import *
KEYS = (sys.argv[1] if len(sys.argv) > 1 else 'START UP CROSS CROSS CROSS CROSS CROSS CROSS CROSS').split()
into_level()
for i, k in enumerate(KEYS):
    press(k, after=110); say(f'{i:02d} {k}', names(), 'skater' if u32(SKATER) else 'no skater'); shot(f'{i:02d}-{k}')
print(call('dispatch_stats'))
