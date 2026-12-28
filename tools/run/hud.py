#!/usr/bin/env python3
"""hud.py: the score panel in 16:9. Into the first level, a jump with a trick, then 8 pictures one after the other with the game held still at each: the
picture, the engine's list of flat pieces (ws_ui_groups) and the 2 MB of memory with the drawing list. Start: WIDE=1 PSX_X_DEBUG_PAUSE=1 IR=4x run.sh ..."""
from thps4 import *
into_level(); press('UP', hold=60, after=0); press('CROSS+UP', hold=25, after=3); press('SQUARE+LEFT', hold=8, after=60)
for i in range(8):
    r = call('pause')
    if not r.get('ok'): fail(f'{r} (PSX_X_DEBUG_PAUSE=1 is missing)')
    with open(f'{OUT}/ram{i}.bin', 'wb') as f:
        for a in range(0x80000000, 0x80200000, 0x4000): f.write(ram(a, 0x4000))
    json.dump(call('ws_ui_groups'), open(f'{OUT}/groups{i}.json', 'w')); json.dump(call('gpu_state'), open(f'{OUT}/gpu{i}.json', 'w'))
    print(i, call('screenshot_wide_hires', path=f'{OUT}/wide{i}.png'), call('screenshot_hires', path=f'{OUT}/hires{i}.png'), flush=True)
    call('step', frames=2, wait=True)
call('continue')
