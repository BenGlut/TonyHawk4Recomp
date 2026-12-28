#!/usr/bin/env python3
"""route_load.py: from power-on, with a career saved on card 1 (route_end.py "START UP CROSS UP UP CROSS CROSS CROSS CROSS CROSS CROSS"):
career menu, "load the career" (third line), and CROSS with a picture after each press, then into the level. Look at the pictures: the save is listed by its name."""
from thps4 import *
put(1)
reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); frames(400); shot('mainmenu-later')
for i, k in enumerate((sys.argv[1] if len(sys.argv) > 1 else 'CROSS DOWN DOWN CROSS CROSS CROSS CROSS CROSS').split()):
    press(k, after=60 if k != 'CROSS' else 200); say(f'{i:02d} {k}', names()); shot(f'{i:02d}-{k}')
print(call('dispatch_stats'))
