#!/usr/bin/env python3
"""frame_step.py: in a level, how many VBlanks the game takes for one picture, and who asks for the pads. Start it with PSX_X_DEBUG_PAUSE=1 in front of run.sh.
Steps one VBlank at a time and reads the game's own VBlank counter (0x800D9ACC French) and the pointer to the picture being drawn (0x800D9B2C)."""
import collections
from thps4 import *
VBL, PIC = {1: (0x800D9ACC, 0x800D9B2C), 2: (0x800D9070, 0x800D90D0), 3: (0x800D8D08, 0x800D8D68)}[DISC]
def measure(name, n=300):
    if not call('pause').get('paused'): fail('no pause: put PSX_X_DEBUG_PAUSE=1 in front')
    v0 = u32(VBL); old = u32(PIC); gaps = []; last = 0
    for i in range(1, n + 1):
        r = call('step', frames=1, wait=True)
        if not r.get('ok'): fail(r)
        p = u32(PIC)
        if p != old: gaps.append(i - last); last = i; old = p
    v = u32(VBL) - v0; call('continue')
    print(f'{name}: {v} VBlanks counted by the game in {n} steps, {len(gaps)} pictures; VBlanks a picture: {dict(collections.Counter(gaps[1:]))}', flush=True)
    if v < n * 0.9 or not gaps: fail(f'{name}: the counters do not move: wrong address?')
