#!/usr/bin/env python3
"""route_level.py: from power-on into the first level (thps4.into_level). With PSX_X_DEBUG_PAUSE=1 it measures the frame step there too."""
from thps4 import *
into_level()
if os.environ.get('PSX_X_DEBUG_PAUSE') == '1':
    from frame_step import measure
    measure('level, skating')
s = call('dispatch_stats'); print('unknown dispatches', s['miss_total'], 'of', s['static_hits'] + s['miss_total'])
print('pads', {k: call('pad_status')[k] for k in ('slot0', 'slot1')})
if s['miss_total']: fail('code was called that nobody translated')
print('ROUTE OK')
