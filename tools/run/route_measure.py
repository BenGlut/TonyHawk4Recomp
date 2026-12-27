#!/usr/bin/env python3
"""route_measure.py: the four measures of a new game in the first level, with the program of `build.sh measure`: calls, GTE, texture uploads, pads.
Pads: every first byte sent to a port with its command; a multitap would be asked with `01 42 01` or with the addresses 02, 03 and 04."""
import collections, subprocess
from thps4 import *
into_level(); put(1, 'UP')
A = dict(vsync=0x800A87D4, wait_vblanks=0x8005273C, vblank_handler=0x800526C0)
subprocess.run([sys.executable, f'{W}/tools/run/measure.py', '10'] + [f'{k}={v:#x}' for k, v in A.items()]); put(1)
r = call('sio_trace', count=200); e = r.get('entries', []); print('sio keys', list(e[0]) if e else r); print('sio', [{k: x[k] for k in list(x)[:7]} for x in e[-40:]])
