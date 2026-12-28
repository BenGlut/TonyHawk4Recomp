#!/usr/bin/env python3
"""soak.py <minutes>: play at normal speed, without a pause and without help, for <minutes>: into the first level, then random moves and tricks.
When the run ends (the pause menu can end it), CROSS leads back into the level.
Every 30 seconds: VBlanks a second, sound gaps, unknown code, code run by the interpreter, the game's memory and the computer's state, so that a
gap can be tied to a cause or not. A change of the gap or dropped counter is written at once ("sound event"). Fails on a stop, a half minute
under 49 VBlanks a second (the European discs are PAL: 50; under 59 on the American one, NTSC: 59.8), a sound gap, unknown code, a run without sound, a skater that did not live in most half
minutes, or a device that did not take as much sound as the run lasted (steps.SOUND_FLOOR).
Start: tools/heavy_lock.sh thps4-soak tools/run/run.sh build-release tools/run/soak.py 30     (DISC=2 in front: the English edition, DISC=3: the American one)"""
import random, re, subprocess
from thps4 import *
from steps import SOUND_FLOOR, report, sound_count as sound
from dbg import LONGEST, PORT

MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 30; random.seed(2002)
into_level()
def memory():
    pid = subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]
    return int(subprocess.check_output(['ps', '-o', 'rss=', '-p', pid], text=True)) // 1024

def machine(before):
    """The computer's memory and load now; the swapped pages are those written since the line before. macOS only."""
    if sys.platform != 'darwin': return '', 0
    s = subprocess.check_output(['vm_stat'], text=True); page = int(re.search(r'page size of (\d+)', s).group(1))
    n = {k: int(v) for k, v in re.findall(r'^"?([^:"\n]+)"?:\s+(\d+)\.', s, re.M)}
    swap = re.search(r'used = ([\d.,]+)M', subprocess.check_output(['sysctl', '-n', 'vm.swapusage'], text=True)).group(1)
    mb = lambda *k: sum(n[x] for x in k) * page >> 20
    return (f'machine: free {mb("Pages free", "Pages speculative")} MB, compressed {mb("Pages occupied by compressor")} MB, swap {swap} MB, '
            f'swapped out +{(n["Swapouts"] - before) * page >> 20 if before else 0} MB, load {os.getloadavg()[0]:.1f}', n['Swapouts'])

# (buttons, frames, weight): pushing, turns, jumps, tricks in the air, grinds, the pause menu and out of it, and doing nothing
MOVES = [('UP', 60, 5), ('LEFT', 20, 4), ('RIGHT', 20, 4), ('CROSS', 30, 6), ('CROSS+UP', 40, 4), ('SQUARE+LEFT', 10, 3), ('CIRCLE+RIGHT', 25, 3),
         ('TRIANGLE', 40, 3), ('DOWN', 20, 1), ('START', 8, 1), ('', 60, 1)]
lived = 0
def output(): return call('audio_stats')['out']
_, swapped = machine(0); out0 = output(); lowest = 999.0; longest = 0.0; LONGEST[0] = 0.0
t0 = last = time.time(); f0 = f1 = frame(); s0 = s1 = sound(); bad = []; n = 0; slowest = 99; games = 1
while time.time() - t0 < MINUTES * 60:
    if names():
        put(1); games += 1; say('back in the menus', names(), 'run', games); reach('level', alive, keys='CROSS', patience=100)
    keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]
    put(1, keys); frames(int(long * random.uniform(.6, 1.6))); put(1); frames(8)
    if keys == 'START': press('TRIANGLE'); press('TRIANGLE')
    now = time.time(); o = output(); lowest = min(lowest, o['fill_ms']); longest = max(longest, LONGEST[0])
    if o['underruns'] != out0['underruns'] or o['overflow_drops'] != out0['overflow_drops']:
        print(f'sound event at {now - t0:6.1f} s, frame {frame()}, after "{keys}": gaps +{o["underruns"] - out0["underruns"]}, dropped '
              f'+{o["overflow_drops"] - out0["overflow_drops"]}, fill {o["fill_ms"]:.0f} of {o["target_ms"]:.0f} ms, correction {o["correction"]:+.4f}, '
              f'longest answer {LONGEST[0] * 1000:.0f} ms, run {games}', flush=True)
    out0 = o; LONGEST[0] = 0.0
    if now - last < 30: continue
    f, snd, d = frame(), sound(), call('dispatch_stats'); host, swapped = machine(swapped); v = (f - f1) / (now - last); slowest = min(slowest, v); n += 1
    print(f'{now - t0:6.0f} s  {v:5.2f} VBlanks a second  underruns {snd[0] - s1[0]}  dropped {snd[1] - s1[1]}  heard {(snd[2] - s1[2]) / 44100:5.1f} s  '
          f'unknown {d["miss_total"]}  interpreted {call("dirty_ram_stats").get("insns_run")}  {memory()} MB  run {games}  {host}  output: fill {o["fill_ms"]:.0f} ms, lowest {lowest:.0f}, correction {o["correction"]:+.4f}, '
          f'longest answer {longest * 1000:.0f} ms', flush=True)
    lowest = 999.0; longest = 0.0; lived += changed(10) > 0
    if v < (59 if DISC == 3 else 49): bad.append(f'{v:.1f} VBlanks a second at {now - t0:.0f} s')
    if snd[0] != s1[0]: bad.append(f'{snd[0] - s1[0]} sound underruns before {now - t0:.0f} s')
    if d['miss_total']: bad.append('unknown code')
    if n % 4 == 0: shot(f'soak-{n // 4:02d}')
    last, f1, s1 = now, f, snd
d = time.time() - t0; end = sound(); heard = (end[2] - s0[2]) / 44100; taken = end[3] - s0[3]
if lived < n * 0.7: bad.append(f'the skater lived in {lived} of {n} half minutes only')
if not heard: bad.append('no sound in the whole run')
if not SOUND_FLOOR <= taken / d <= 1.02: bad.append(f'the sound device took {taken:.0f} s of sound in {d:.0f} s: gaps cannot be told from this run')
out = call('audio_stats')['out']; print(f'sound output: active {out["active"]}, mode {out["mode"]}, took {taken / d:.3f} of the run')
print(f'{d / 60:.1f} minutes, {(frame() - f0) / d:.2f} VBlanks a second, slowest half minute {slowest:.2f}, {games} runs, skater alive in {lived} of {n} half minutes, sound heard {heard:.0f} s, taken by the device {taken:.0f} s of {d:.0f}')
report()
sys.exit('FAILED: ' + '; '.join(bad[:10]) if bad else 0)
