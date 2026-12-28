"""steps.py: what every route needs, any game. A route says what its memory must hold; the way there is pressed by itself.
  from steps import *            connects to the running game
  reach('title', lambda: u32(MENU) == MAIN, keys='START CROSS')   press the keys in turn until the memory says yes, or fail with a picture
reach() presses as soon as the picture was the same three times (a legal screen, a menu that waits), and every `patience` frames at the latest
(a moving picture that waits). A pulsing word or a small sprite counts as the same picture. Fails loudly: exit 1, picture <name>-failed.png."""
import os, struct, sys, time, zlib, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
OUT = f'{W}/logs/shots'; os.makedirs(OUT, exist_ok=True)
BIT = dict(SELECT=0, START=3, UP=4, RIGHT=5, DOWN=6, LEFT=7, L2=8, R2=9, L1=10, R1=11, TRIANGLE=12, CIRCLE=13, CROSS=14, SQUARE=15)
NONE = 0xFFFF; T0 = time.time(); _n = 0

def ram(a, n):
    for _ in range(20):
        try: return bytes.fromhex(call('read_ram', addr=hex(a), len=n)['hex'])
        except (KeyError, ValueError): time.sleep(0.2)
    sys.exit('FAILED: the debug server does not give the memory')
def u32(a): return int.from_bytes(ram(a, 4), 'little')
def u16(a): return int.from_bytes(ram(a, 2), 'little')
def u8(a): return ram(a, 1)[0]
def frame(): return call('frame')['frame']
def say(*a): print(f'{time.time() - T0:6.1f}s frame {frame()}', *a, flush=True)
def shot(name):
    global _n; _n += 1; p = f'{OUT}/{_n:03d}-{name}.png'
    if os.path.exists(p): os.remove(p)
    if not (os.environ.get('HIRES') and name != 'look' and call('screenshot_hires', path=p).get('ok')): picture(p)   # HIRES=1: at the internal resolution, for the screenshots
    end = time.time() + 5; asked = None                                      # the game writes it with its next picture
    while time.time() < end:
        if os.path.exists(p) and open(p, 'rb').read()[-8:-4] == b'IEND': return p
        # The window does not draw again a screen that does not change, so no window picture comes: take the game's video memory instead.
        if asked is None and time.time() > end - 3:
            asked = frame(); call('screenshot_file', path=p)
            say(f'the window drew no new picture: {name} is taken from the video memory')
        time.sleep(0.02)
    sys.exit(f'FAILED: no picture {p}')
def sound_count():
    """Sound gaps, dropped samples, what the game's mix carried (samples) and the seconds of sound the device took. Fails when the count
    cannot be trusted: the output must run and pull the sound ("legacy-push" counts frames that no device takes)."""
    a = call('audio_stats'); o = a.get('out', {}); mix, host = a['taps'][0], a['taps'][-1]      # "spu_out": the game's mix; "host": the device
    if o.get('active') != 1 or o.get('mode') != 'bridge-pull': fail(f'the sound output cannot be counted: {o}')
    return o.get('underruns', 0), o.get('overflow_drops', 0), mix['audible'], host['frames'] / host['rate']
SOUND_FLOOR = 0.97 if os.environ.get('SOUND') == 'real' else 0.95      # share of the run's seconds the device must have taken; the mini's dummy: about 0.95
def fail(why):
    try: shot('failed'); print(call('dispatch_stats'))
    except (OSError, ValueError, SystemExit) as e: print('no answer from the game:', e)
    sys.exit(f'FAILED: {why}')
def put(port, keys=''):
    """Hold these buttons ('UP+CROSS'; '' = none). The pad stays plugged in."""
    b = NONE
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    r = call('set_input', port=port, buttons=hex(b), connected=1)
    if not r.get('ok'): fail(f'pad {port}: {r}')
def press(keys, port=1, hold=6, after=20): put(port, keys); frames(hold); put(port); frames(after)

def pixels(path):
    """Every 97th pixel of a PNG, as bytes. Only what the debug server writes: 8 bits, RGB or RGBA, not interlaced."""
    d = open(path, 'rb').read(); i, z = 8, b''
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8]); c = d[i + 8:i + 8 + n]; i += 12 + n
        if k == b'IHDR': w, h, depth, kind = struct.unpack('>IIBB', c[:10])
        elif k == b'IDAT': z += c
    if depth != 8 or kind not in (2, 6): raise ValueError(f'{path}: depth {depth}, kind {kind}')
    q = 4 if kind == 6 else 3; raw = zlib.decompress(z); line = w * q; old = bytearray(line); out = bytearray()
    for y in range(h):
        t = raw[y * (line + 1)]; r = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        if t:
            for x in range(line):
                a = r[x - q] if x >= q else 0; b = old[x]; c = old[x - q] if x >= q else 0
                if t == 1: p = a
                elif t == 2: p = b
                elif t == 3: p = (a + b) // 2
                else: p = min((abs(b - c), 0, a), (abs(a - c), 1, b), (abs(a + b - 2 * c), 2, c))[2]
                r[x] = (r[x] + p) & 255
        old = r
        for x in range(y * 31 % 97, w, 97): out += r[x * q:x * q + 3]
    return bytes(out)
def same(a, b, much=0.05):
    """True when at most `much` of the pixels changed clearly."""
    if a is None or b is None or len(a) != len(b): return False
    n = len(a) // 3; return sum(max(abs(a[i + j] - b[i + j]) for j in range(3)) > 40 for i in range(0, 3 * n, 3)) <= much * n

def reach(name, there, keys='START CROSS', limit=150, port=1, every=40, patience=400):
    """Press `keys` (in turn, 'UP+CROSS' = together) until there() is true."""
    end = time.time() + limit; keys = keys.split(); k = 0; old = None; still = 1; last = frame()
    while time.time() < end:
        if there(): say(name, 'reached after', k, 'presses'); shot(name); return
        new = pixels(shot('look')); global _n; _n -= 1                                  # one file for all the looks
        still = still + 1 if same(old, new) else 1; old = new
        if still >= 3 or frame() - last > patience:
            if there(): continue
            os.replace(f'{OUT}/{_n + 1:03d}-look.png', f'{OUT}/{_n + 1:03d}-to-{name}-{keys[k % len(keys)]}.png'); _n += 1
            press(keys[k % len(keys)], port); k += 1; still = 1; last = frame()
        else: frames(every)
    fail(f'{name} never came in {limit} s and {k} presses')
def keep_interpreted():
    """The addresses the interpreter ran in this run, added to logs/interp-disc<n>.json (tools/run/interp_list.py reads them)."""
    path = f'{W}/logs/interp-disc{os.environ.get("DISC", "1")}.json'; all_ = json.load(open(path)) if os.path.exists(path) else {}
    skip = 0
    while True:
        r = call('dirty_ram_stats', skip=skip); rows = r.get('per_pc', [])
        for e in rows: all_[e['pc']] = max(all_.get(e['pc'], 0), e['insns'])
        skip += len(rows)
        if not rows or skip >= r.get('per_pc_matching', 0): break
    json.dump(all_, open(path, 'w'))
    print('interpreted addresses kept:', len(all_), '->', os.path.relpath(path, W))
def report():
    """The three figures every route ends with. Fails on code that nobody translated."""
    m = call('dispatch_stats'); print('unknown dispatches:', m); print('interpreter:', call('dirty_ram_stats').get('insns_run'), 'instructions')
    keep_interpreted()
    a = call('audio_stats'); o = a.get('out', {}); print('sound:', [(t['name'], t['audible'], t['peak']) for t in a['taps']], 'underruns', o.get('underruns'))
    if m.get('miss_total') != 0: fail('code was called that nobody translated')

for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
