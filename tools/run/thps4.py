"""thps4.py: what the game says about where it is, for the routes. DISC=1 (French), 2 (English) or 3 (American), as in env.sh.
The live code modules are a list (tools/study/modules.py): the menu on the screen is the module that is loaded."""
import os
from steps import *
DISC = int(os.environ.get('DISC', '1')); HEAD = {1: 0x800D6254, 2: 0x800D5774, 3: 0x800D54BC}[DISC]      # tools/study/two_programs.py
SKATER = {1: 0x800D9718, 2: 0x800D8CBC, 3: 0x800D8954}[DISC]     # pointer to the skater: 0 in the menus, set at the end of the loading
def name_hash(s):                                                                          # 0x80024D0C (Europe), 0x80024D00 (America): the same function
    h = 0xFFFFFFFF
    for c in s.encode():
        b = (c ^ h) & 0xFF
        for _ in range(8):
            h = (h << 1 | h >> 31) & 0xFFFFFFFF
            if b & 1: h ^= 0xEDB88320
            b >>= 1
    return h
NAMES = {name_hash(n): n for n in 'EdMod mainmenu playsel levelsel cresel creedit cresave statedit tricksel multisel handicap options equipsel carsel credits'.split()}
def modules():
    """[(name or id, base address)] of the modules in memory."""
    out = []; p = u32(HEAD)
    while p >> 24 == 0x80 and len(out) < 32: out.append((NAMES.get(u32(p + 8), f'{u32(p + 8):08x}'), u32(p + 4))); p = u32(p + 0x2C)
    return out
def names(): return [n for n, _ in modules()]
def keep(name):
    """The 2 MB of memory in logs/ram/<name>.bin (stays on this computer)."""
    os.makedirs(f'{W}/logs/ram', exist_ok=True)
    with open(f'{W}/logs/ram/{name}.bin', 'wb') as f:
        for a in range(0x80000000, 0x80200000, 0x4000): f.write(ram(a, 0x4000))
def changed(n=30):
    """How many of the skater's first 256 words change in n frames: 0 on the loading screen that waits for CROSS, where the skater already exists."""
    p = u32(SKATER)
    if p >> 24 != 0x80: return 0
    a = ram(p, 0x400); frames(n); b = ram(p, 0x400); return sum(a[i:i + 4] != b[i:i + 4] for i in range(0, 0x400, 4))
def alive():
    """The skater lives: his data change in each of three windows. One window is not enough, the end of the loading writes them once too."""
    for k in range(3):
        if k: frames(40)
        if names() or changed(20) < 5: return False
    return True
LEVELS = ['College', 'San Francisco', 'Alcatraz', 'The Sewers', 'Shipyard', 'Kona Skatepark', 'London', 'Little Big World']
def unlock_levels():
    """For a test, never in the program: the flag the level choice reads before the careers (French program, 0x800D958C, read by the module
    levelsel: not 0 = every level open)."""
    if DISC != 1: fail('the address is that of the French program')
    r = call('write_ram', addr=hex(0x800D958C), val='1')
    if not r.get('ok'): fail(f'no write: {r}')
def into_level():
    """From power-on into the first level, waiting on the memory: main menu (its module), the skater exists (its pointer), then the skater lives."""
    reach('mainmenu', lambda: 'mainmenu' in names(), keys='START', patience=100)
    reach('loaded', lambda: u32(SKATER) >> 24 == 0x80 and not names(), keys='CROSS', patience=100)
    reach('level', alive, keys='CROSS', patience=100)
    frames(200); shot('level-a'); put(1, 'UP'); n = changed(100); put(1); shot('level-b'); say(f'skater at {u32(SKATER):#x}, {n} of 256 words changed in 100 frames')
    if n < 10: fail('the skater does not move')
