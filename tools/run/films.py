#!/usr/bin/env python3
"""films.py [first entry]: the game's films, played by the game itself. The film table (French program, 0x800C54AC, 36 bytes an entry: file name,
.., size, frames, ..) holds the four films of the start in entries 0 to 3 and the skaters' films, locked until the career earns them, in 16 to 32.
With a first entry, the four from there are copied over the four of the start, before the game plays them. Nothing is pressed: each film must run
to its end. For each: the sectors read (share of the file), the VBlanks it took against its length at 2x speed, three pictures.
Start: PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-release tools/run/films.py [16|20|24|28|29]   (French disc)"""
import struct, sys
from thps4 import *
TABLE, FIRST = 0x800C54AC, int(sys.argv[1]) if len(sys.argv) > 1 else 0
if DISC != 1: fail('the table address is that of the French program')
disc = open(__import__('glob').glob(f'{W}/ISO/*.bin')[0], 'rb')
def sector(n): disc.seek(n * 2352 + 24); return disc.read(2048)
files = []
def walk(lba, size):
    data = b''.join(sector(lba + i) for i in range((size + 2047) // 2048)); i = 0
    while i < len(data):
        n = data[i]
        if not n: i = (i // 2048 + 1) * 2048; continue
        r = data[i:i + n]; i += n; where, length = struct.unpack('<I', r[2:6])[0], struct.unpack('<I', r[10:14])[0]; who = r[33:33 + r[32]]
        if who in (b'\0', b'\1'): continue
        if r[25] & 2: walk(where, length)
        elif b'.STR' in who: files.append((where, (length + 2047) // 2048, who.decode().split(';')[0]))
root = sector(16)[156:190]; walk(struct.unpack('<I', root[2:6])[0], struct.unpack('<I', root[10:14])[0])
call('pause'); end = time.time() + 120
while u32(TABLE) != 0x800DA764 and time.time() < end: call('step', frames=2, wait=True)
if u32(TABLE) != 0x800DA764: fail('the film table did not come into memory')
if FIRST:
    for slot in range(4):
        e = ram(TABLE + 36 * min(FIRST + slot, 32), 36)
        for k, byte in enumerate(e): call('write_ram', addr=hex(TABLE + 36 * slot + k), val=hex(byte))     # one byte a command
def cstr(a): return ram(a, 24).split(b'\0')[0].decode('latin1')
want = [cstr(u32(TABLE + 36 * i)).strip('\\').split(';')[0].replace('\\', '/').split('/')[-1] for i in range(4)]
say('to be played:', ' '.join(want))
call('continue'); a0 = call('audio_stats')
def now():
    s = call('cdrom_state'); m, sec, f = s['read_msf']; lba = (m * 60 + sec) * 75 + f - 150
    if not s['reading']: return None
    for where, n, who in files:
        if where <= lba < where + n: return who, lba - where, n
seen, order, last = {}, [], None; end = time.time() + 900; quiet = frame()
while time.time() < end:
    t = now(); fr = frame()
    if t:
        who, at, n = t; quiet = fr
        if who not in seen: seen[who] = dict(start=fr, end=fr, at=at, n=n, shots=[]); order.append(who); say(who, 'starts')
        r = seen[who]; r['end'] = fr; r['at'] = max(r['at'], at)
        for p in (25, 50, 80):
            if at * 100 >= p * n and p not in r['shots']: r['shots'].append(p); shot(f'{who.split(".")[0]}-{p}')
    elif len(order) >= 4 and fr - quiet > 250: break
    elif len(order) and fr - quiet > 2500: break
    time.sleep(0.2)
bad = [w for w in want if w not in seen]
for who in order:
    r = seen[who]; took = r['end'] - r['start']; need = r['n'] / 150 * (60 if DISC == 3 else 50)
    say(f"{who:14s} read {100 * r['at'] / r['n']:5.1f} % of {r['n']} sectors, {took} VBlanks for {need:.0f} ({took / need:.2f}x), {len(r['shots'])} pictures")
    if r['at'] < 0.95 * r['n']: bad.append(who)
a1 = call('audio_stats'); o0, o1 = a0.get('out', {}), a1.get('out', {})
say('sound: underruns', o1.get('underruns', 0) - o0.get('underruns', 0), 'dropped', o1.get('overflow_drops', 0) - o0.get('overflow_drops', 0), 'mix', a1['taps'][0]['audible'] - a0['taps'][0]['audible'], 'samples heard')
d = call('dispatch_stats'); say('unknown dispatches', d['miss_total'])
shot('after')
if bad: fail('not played to the end: ' + ', '.join(sorted(set(bad))))
print('FILMS OK')
