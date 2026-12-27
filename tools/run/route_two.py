#!/usr/bin/env python3
"""route_two.py: main menu with a pad in each port, then "two players" (fourth line) and CROSS: a picture after each press."""
from thps4 import *
put(1); put(2)
reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); frames(400); shot('menu-two-pads')
for i, k in enumerate('DOWN DOWN DOWN CROSS CROSS CROSS CROSS CROSS CROSS CROSS CROSS CROSS CROSS CROSS CROSS'.split()):
    press(k, after=110 if k == 'CROSS' else 30); put(2, 'CROSS' if k == 'CROSS' and i % 2 else ''); frames(8); put(2); frames(60); say(f'{i:02d} {k}', names()); shot(f'{i:02d}-{k}')
print(call('dispatch_stats'))
