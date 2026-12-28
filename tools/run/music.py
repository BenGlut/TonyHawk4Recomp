#!/usr/bin/env python3
"""music.py: in the first level, 6 s of what each stage of the sound gives (logs/music/tap*.wav: 0 the sound chip's output, 1 the music from the
disc, 2 to the speakers, 3 the 24 voices), the place on the disc, and a saved state (slot 5) that holds the volume the game set on the CD drive.
For music_check.py. Start it through run.sh with PSX_X_DEBUG_PAUSE=1. Taken from the Gran Turismo 2 and Tekken 3 ports."""
import glob, json, shutil
from thps4 import *

D = f'{W}/logs/music'; os.makedirs(D, exist_ok=True); N = 6 * 44100
into_level(); frames(900)
print(call('pause'))
st = call('spu_status'); cd = call('cdrom_state'); json.dump(dict(spu=st, cd=cd), open(f'{D}/state.json', 'w'))
def tap(t, start, n): return call('audio_wav', tap=t, path=f'{D}/tap{t}.wav', start=str(start), count=str(n))
for t in range(4): print(t, tap(t, tap(t, 0, 1)['tap_total'] - N, N))
print({k: st[k] for k in ('main_l', 'main_r', 'cd_l', 'cd_r')}, cd['last_sector'], 'file', cd['filter_file'], 'channel', cd['filter_channel'])
r = call('savestate', slot=5, op='save'); call('step', frames=2, wait=True)
for _ in range(400):
    if not call('savestate_status').get('pending'): break
    time.sleep(0.05)
shutil.copy(sorted(glob.glob(f'{W}/saves-test/**/state_*_slot05.pst', recursive=True), key=os.path.getmtime)[-1], f'{D}/state.pst')
print('MUSIC TAKEN')
