#!/usr/bin/env python3
"""explore.py [seconds]: from power-on into the first level with START then CROSS, and says which module comes when. Two memory captures per module set."""
import collections
from thps4 import *
LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 110
seen = None; took = collections.Counter(); end = time.time() + LIMIT; t = frame(); places = set()
while time.time() < end:
    m = modules(); key = '+'.join(n for n, _ in m) or 'none'
    if m != seen: say('modules', ' '.join(f'{n}@{b:#x}' for n, b in m) or 'none'); seen = m; places.update(m)
    if frame() - t > 110:
        t = frame(); early = not places
        if not early:
            took[key] += 1
            if took[key] in (1, 3): keep(f'{DISC}-{key}-{took[key]}'); shot(f'{key}-{took[key]}')
        press('START' if early else 'CROSS', after=10)
    frames(5)
shot('end'); keep(f'{DISC}-end'); print('placements', sorted(places)); print(call('dispatch_stats')); print({k: v for k, v in call('dirty_ram_stats').items() if not isinstance(v, (list, dict))})
