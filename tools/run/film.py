#!/usr/bin/env python3
"""film.py <folder> [seed]: film 30 seconds of skating in the first level (model: Spyro's film.py): every guest picture (frames/f0000.png and up),
the game's sound (sound.wav), inputs.txt, take.txt. The same moves are played from the same save state twice: picture by picture, then at a stretch
for the sound; the two must end alike. Another seed is another run.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 [GAME_HD=<pack>] tools/run/run.sh build-measure tools/run/film.py <folder> [seed]
(build-measure: a player build records no sound)"""
import random, sys
from thps4 import *

OUT = os.path.abspath(sys.argv[1]); FRAMES = f'{OUT}/frames'; os.makedirs(FRAMES, exist_ok=True)
SEED = int(sys.argv[2]) if len(sys.argv) > 2 else 4; EVERY = int(os.environ.get('EVERY', '1'))   # EVERY=100: a quick look at a seed, not a film
NEED = 30 * 50; random.seed(SEED)
MOVES = [  # one move: (buttons, pictures) after one another
    [('UP', 60)], [('CROSS+UP', 35), ('UP', 25)], [('CROSS', 30), ('SQUARE+LEFT', 8), ('', 30)], [('CROSS', 30), ('CIRCLE+RIGHT', 20), ('', 30)],
    [('CROSS', 30), ('TRIANGLE', 50), ('UP', 10)], [('LEFT', 18), ('UP', 20)], [('RIGHT', 18), ('UP', 20)], [('CROSS+UP', 40), ('SQUARE+UP', 8), ('UP', 30)]]
runs = [('UP', 100)]
while sum(n for _, n in runs) < NEED: runs += random.choices(MOVES, [3, 4, 4, 3, 3, 2, 2, 2])[0]
over = sum(n for _, n in runs) - NEED
while over > 0:                                              # the last moves are cut until the run is NEED pictures long
    k, n = runs.pop(); cut = min(n, over); over -= cut
    if n > cut: runs.append((k, n - cut))

def step(n):
    r = call('step', frames=n, wait=True)
    if not r.get('ok'): fail(f'no step: {r}')
def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'): fail(f'state {op}: {r}')
    step(2); end = time.time() + 20
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.02)
def tap(): return call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
def play(pictures, into=FRAMES):
    """the run from the save state -> how it ends, the sound samples from its first picture to its last"""
    state('load'); at = 0; a = tap()
    for keys, n in runs:
        put(1, keys)
        if pictures:
            for _ in range(n):
                step(1)
                if at % EVERY == 0 and not call('screenshot_hires', path=f'{into}/f{at:04d}.png').get('ok'): fail('no picture')
                at += 1
        else: step(n)
    b = tap(); p = u32(SKATER); end = ram(p, 0x40).hex(), tuple(names()); put(1); return end, a, b

into_level()
r = call('pause')
if not r.get('ok'): fail(f'{r} (PSX_X_DEBUG_PAUSE=1 is missing)')
step(100); state('save'); state('load'); step(100)      # the first load of a run of the program does not replay the same
seen, _, _ = play(True)
if os.environ.get('COMPARE') == '1':        # the same instants a second time, with the disc's own textures (GAME_HD=<pack> first)
    os.makedirs(f'{OUT}/original', exist_ok=True)
    if not call('hd_textures', replacements=0).get('ok'): fail('HD textures cannot be turned off')
    plain = play(True, f'{OUT}/original')[0]
    call('hd_textures', replacements=1)
    if plain != seen: fail('the pictures with the original textures are not of the same play')
again, a, b = play(False)
say('filmed, then played again:', 'the same end' if seen == again else 'NOT the same end', 'samples', a, b)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'): fail(f'no sound: {r}')
open(f'{OUT}/inputs.txt', 'w').write(''.join(f'{n} {k or "-"}\n' for k, n in runs))
miss = call('dispatch_stats').get('miss_total'); hd = os.environ.get('GAME_HD')
open(f'{OUT}/take.txt', 'w').write(f'''Tony Hawk's Pro Skater 4 (disc {DISC}), build of this project on macOS, the first level
pictures: frames/f0000.png to f{NEED - 1:04d}.png, {NEED}, every guest picture, 50 a second, internal resolution {os.environ.get('IR', 'native')}, HD textures {'on' if hd else 'off'}
sound: sound.wav, 44100 Hz stereo, {b - a} samples, the same inputs played again from the same save state
how it was played: by a script, not a person (seed {SEED}), from a save state in the level
played again for the sound: {'the same end' if seen == again else 'NOT the same end'}
unknown dispatches: {miss}
''')
if miss != 0: fail('code was called that nobody translated')
if seen != again: fail('the sound is not of the same play')
print('FILM OK')
