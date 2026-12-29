#!/usr/bin/env python3
"""compare_packs.py <menus|park|college|1|3|6>: the same guest frame with three HD packs (folders work/cmp/pack, old, bare), pictured in logs/cmp11.
At a place a save state is made; for each pack it is loaded and the same frames are stepped (start it with PSX_X_DEBUG_PAUSE=1 HIRES=1
GAME_HD=work/cmp/pack through run.sh). new = the tool under test, old = the one before, bare = new without its index pictures (where it differs from
new, an index picture is on screen), again = new once more (must equal new)."""
import os, sys, time
sys.path.insert(0, 'tools/run')
from thps4 import *
CHOICE = 0x800DAC38; D = f'{W}/work/cmp'; O = f'{W}/logs/cmp11'; os.makedirs(O, exist_ok=True)
def step(n):
    r = call('step', frames=n, wait=True)
    if not r.get('ok'): fail(f'no step: {r}')
def state(op):
    r = call('savestate', slot=3, op=op)
    if not r.get('ok'): fail(f'state {op}: {r}')
    step(2); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.02)
def use(name):
    """The pack work/cmp/<name> takes the place of the one the game has open (work/cmp/pack); the one there goes back to its name."""
    if use.now != name: os.rename(f'{D}/pack', f'{D}/{use.now}'); os.rename(f'{D}/{name}', f'{D}/pack'); use.now = name
use.now = 'new'
def place(n):
    put(1); state('save')
    for label in ('new', 'old', 'bare', 'again'):
        use('new' if label == 'again' else label); state('load')
        r = call('hd_textures', reload=1)
        if not r.get('ok') or not r.get('replacement_count'): fail(f'reload failed: {r}')
        step(30); time.sleep(3); step(30)                       # the pictures over the preload cap are decoded on demand
        p = f'{O}/{n}-{label}.png'
        r = call('screenshot_hires', path=p)
        if not r.get('ok'): fail(f'no picture: {r}')
        step(2); end = time.time() + 15
        while not (os.path.exists(p) and open(p, 'rb').read()[-8:-4] == b'IEND'):
            if time.time() > end: fail(f'no picture {p}')
            time.sleep(0.05)
        say(n, label, 'taken')
    use('new'); state('load'); call('hd_textures', reload=1)
    d = [sum(1 for i in range(0, len(a) - 2, 3) if a[i:i + 3] != b[i:i + 3]) * 300 / max(len(a), 1) for a, b in
         ((pixels(f'{O}/{n}-new.png'), pixels(f'{O}/{n}-{x}.png')) for x in ('again', 'old', 'bare'))]
    say(f'{n}: dots that differ from new: again {d[0]:.2f} %, 0.3.0 {d[1]:.2f} %, without index pictures {d[2]:.2f} %')
    call('continue'); frames(30)
want = sys.argv[1]
reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100); frames(100)
def keys(text):
    for s in text.split():
        if s.isdigit(): frames(int(s))
        else: press(s, after=100)
if want == 'menus':
    place('01-mainmenu')
    keys('UP UP UP CROSS 400 CROSS 400 DOWN DOWN DOWN RIGHT DOWN RIGHT DOWN CROSS 400'); shot('looks'); place('02-looks')
    keys('RIGHT RIGHT DOWN RIGHT DOWN RIGHT RIGHT DOWN RIGHT RIGHT DOWN RIGHT DOWN RIGHT RIGHT DOWN RIGHT RIGHT DOWN RIGHT RIGHT 200'); place('03-looks-changed')
elif want == 'park':
    keys('UP UP CROSS 600'); place('04-park'); keys('CROSS 100 START 200'); place('05-park-menu')
elif want == 'college':
    reach('loaded', lambda: u32(SKATER) >> 24 == 0x80 and not names(), keys='CROSS', patience=100)
    reach('level', alive, keys='CROSS', patience=100); frames(300); place('06-college'); press('START', after=100); place('07-pause')
else:
    want = int(want); unlock_levels()
    keys('DOWN DOWN CROSS CROSS CROSS 600')
    import random; rnd = random.Random(want)
    for i in range(80):
        if u32(CHOICE) == want: break
        press('RIGHT' if i < 3 else rnd.choice(['LEFT', 'RIGHT', 'UP', 'DOWN']), after=60)
    else: fail(f'the choice never reached level {want}')
    reach('loaded', lambda: u32(SKATER) >> 24 == 0x80 and not names(), keys='CROSS', patience=100)
    reach('level', alive, keys='CROSS', patience=100); frames(300); place({1: '08-sanfrancisco', 3: '09-sewers', 6: '10-london'}[want])
report(); print('COMPARE OK')
