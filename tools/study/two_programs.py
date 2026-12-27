#!/usr/bin/env python3
"""two_programs.py <program A> <program B> [address in A]...: the same functions in the two editions (SLES_039.56 French, SLES_039.54 English).
Functions are cut at 'jr ra' and paired in order; "shape" = same instructions and registers, addresses left out. With addresses: where they are in B
(code: by its function; data: by the instructions that use it, with the number of uses that agree)."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from psxfile import Exe
if len(sys.argv) < 3: raise SystemExit(__doc__)
A, B = Exe(sys.argv[1], None), Exe(sys.argv[2], None)
def funcs(e):
    out = []; s = 0; w = list(e.words)
    for i, x in enumerate(w):
        if x == 0x03E00008 and i + 2 <= len(w): out.append((s, w[s:i + 2])); s = i + 2
    return out
def shape(ws): return [x >> 26 if x >> 26 in (2, 3) else x & 0xFFFF0000 if x >> 26 >= 8 else x for x in ws]
FA, FB = funcs(A), funcs(B)
if len(FA) != len(FB): raise SystemExit(f'{len(FA)} functions in A, {len(FB)} in B: not paired by order')
same = [shape(a) == shape(b) for (_, a), (_, b) in zip(FA, FB)]
def refs(e, s, ws):
    up = {28: None}; r = {}
    for i, x in enumerate(ws):
        op, rs, rt, im = x >> 26, x >> 21 & 31, x >> 16 & 31, x & 0xFFFF; sg = im - 0x10000 if im & 0x8000 else im
        if op == 15: up[rt] = im << 16
        elif op >= 32 or op == 9:
            if rs == 28: r[i] = ('gp', sg)
            elif up.get(rs) is not None: r[i] = ('abs', up[rs] + sg & 0xFFFFFFFF)
    return r
def gp(e): w = list(e.words); return next((((w[i] & 0xFFFF) << 16) + ((w[i + 1] & 0xFFFF) ^ 0x8000) - 0x8000 for i in range(len(w) - 1) if w[i] >> 16 == 0x3C1C and w[i + 1] >> 16 == 0x279C), 0)
GA, GB = gp(A), gp(B); data = collections.defaultdict(collections.Counter)
for (s, a), (t, b), ok in zip(FA, FB, same):
    if not ok: continue
    ra, rb = refs(A, s, a), refs(B, t, b)
    for i in ra:
        if i in rb: data[(GA + ra[i][1]) if ra[i][0] == 'gp' else ra[i][1]][(GB + rb[i][1]) if rb[i][0] == 'gp' else rb[i][1]] += 1
print(f'{len(FA)} functions in each, {sum(same)} of the same shape; gp {GA:#x} / {GB:#x}')
if len(sys.argv) == 3:
    for (s, a), (t, b), ok in zip(FA, FB, same):
        if not ok: print(f'differs: {A.base + 4 * s:#x} ({len(a)} words) / {B.base + 4 * t:#x} ({len(b)} words)')
for q in sys.argv[3:]:
    v = int(q, 16); i = (v - A.base) // 4; hit = next((k for k, (s, a) in enumerate(FA) if s <= i < s + len(a)), None)
    if hit is not None: print(f'{v:#x} -> {B.base + 4 * (FB[hit][0] + i - FA[hit][0]):#x}', 'code' if same[hit] else 'code, the function differs: check')
    else: print(f'{v:#x} ->', ', '.join(f'{x:#x} ({n})' for x, n in data[v].most_common(3)) or 'no use found')
