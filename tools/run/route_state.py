#!/usr/bin/env python3
"""route_state.py save|load: "save": into the first level, then a save state in slot 1; "load": from power-on, the state of slot 1 is loaded and the
skater has to live in it (an old state after an update)."""
import json
from thps4 import *
put(1)
if sys.argv[1] == 'save':
    into_level(); r = call('savestate', op='save', slot=1); say('save', r)
    if not r.get('ok'): fail(f'no state: {r}')
    frames(200); shot('state-saved')
else:
    reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); frames(100)
    r = call('savestate', op='load', slot=1); say('load', r)
    if not r.get('ok'): fail(f'no load: {r}')
    frames(300); shot('state-loaded')
    if not (u32(SKATER) >> 24 == 0x80 and not names()): fail('not in the level after the load')
    put(1, 'UP'); n = changed(100); put(1); shot('state-moved'); say(f'skater at {u32(SKATER):#x}, {n} of 256 words changed')
    if n < 10: fail('the skater does not move after the load')
report(); print('STATE', sys.argv[1], 'OK')
