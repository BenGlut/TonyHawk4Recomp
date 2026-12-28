#!/usr/bin/env python3
"""menus.py <name> "<steps>": from power-on to the main menu, then the steps, a picture after each (logs/shots/<name>-NN-<step>.png).
Steps: a button (CROSS, DOWN, TRIANGLE...), with @2 for pad 2 (plugged in with the first such step), a number of frames to wait, or unlock (every level open)."""
import sys
from thps4 import *
name, steps = sys.argv[1], sys.argv[2].split()
if any(s.endswith('@2') for s in steps): put(2)
reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); frames(100)
for i, s in enumerate(steps):
    if s.isdigit(): frames(int(s))
    elif s == 'unlock': unlock_levels()
    else:
        b, _, p = s.partition('@'); press(b, port=int(p or 1), after=100)
    shot(f'{name}-{i:02d}-{s.replace("@", "p")}'); say(i, s, 'modules', ' '.join(names()) or 'none')
print('unknown dispatches', call('dispatch_stats')['miss_total'])
