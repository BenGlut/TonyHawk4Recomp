#!/usr/bin/env python3
"""music_check.py <folder of music.py> <track 1 .bin of the disc>: is the music of the first level as loud as on the disc?
The music is streamed from COMPILED.XA (XA-ADPCM). This decodes the same sectors again with a small decoder written from the public documentation (psx-spx), finds the
same moment in what the game received, compares the two levels, then checks that the sound chip's output is voices + music x the game's own volumes. Taken from the Gran Turismo 2 and Tekken 3 ports."""
import array, json, math, sys, wave, zlib
D, BIN = sys.argv[1:3]; s = json.load(open(f'{D}/state.json')); lba = s['cd']['last_sector']['lba']; want = (s['cd']['filter_file'], s['cd']['filter_channel'])
def tap(n): w = wave.open(f'{D}/tap{n}.wav'); a = array.array('h', w.readframes(w.getnframes())); return a[0::2], a[1::2]      # left, right
db = lambda *x: 10 * math.log10(max(sum(v * v for c in x for v in c) / sum(map(len, x)), 1e-6)) - 20 * math.log10(32768); F = [(0, 0), (60, 0), (115, -52), (98, -55)]
out = [[], []]; h = [[0, 0], [0, 0]]; rate = 37800; used = 0; seen = {}
with open(BIN, 'rb') as f:
    for k in range(max(0, lba - 1500), lba + 150):
        f.seek(k * 2352); b = f.read(2352); sub, coding = b[18], b[19]
        if not sub & 4: continue
        seen[b[16], b[17]] = seen.get((b[16], b[17]), 0) + 1
        if (b[16], b[17]) != want: continue
        stereo, rate = coding & 1, 18900 if coding & 4 else 37800; used += 1
        assert not coding & 0x30, 'not 4 bits'
        for g in range(18):
            p = b[24 + g * 128:24 + g * 128 + 128]
            for u in range(8):
                c = u & 1 if stereo else 0; a = p[4 + u]; sh, (k0, k1) = min(a & 15, 12), F[a >> 4 & 3]; h1, h2 = h[c]; o = out[c]
                for i in range(28):
                    v = p[16 + i * 4 + u // 2] >> (4 * (u & 1)) & 15; v = ((v - 16 if v > 7 else v) << 12 >> sh) + ((h1 * k0 + h2 * k1 + 32) >> 6); v = max(-32768, min(32767, v)); h2, h1 = h1, v; o.append(v)
                h[c] = [h1, h2]
print('sectors of sound near', lba, seen, 'wanted', want, 'used', used, 'at', rate)
def at44(x):                                      # the disc's rate to 44100, straight lines between the samples
    r = rate / 44100; return [x[int(i * r)] * (1 - i * r % 1) + x[int(i * r) + 1] * (i * r % 1) for i in range(int((len(x) - 2) / r))]
disc = at44(out[0]), at44(out[1] or out[0]); cd = tap(1); A, Z = 44100, 5 * 44100; mid = cd[0][A:Z], cd[1][A:Z]
def dots(a, b, n, step, lag): return sum(a[lag + i] * b[i] for i in range(0, n, step))
def slow(x, k=16): return [sum(x[i:i + k]) / k for i in range(0, len(x) - k, k)]           # one value for 16 samples: where about is it?
a, b = slow(disc[0]), slow(mid[0])[:4000]; e = [0.0]
for v in a: e.append(e[-1] + v * v)
near = 16 * max(range(len(a) - len(b)), key=lambda k: dots(a, b, len(b), 1, k) / math.sqrt(e[k + len(b)] - e[k] + 1))
at = max(range(max(0, near - 40), near + 40), key=lambda k: dots(disc[0], mid[0], 40000, 1, k)); same = tuple(c[at:at + Z - A] for c in disc)
like = sum(x * y for p, q in zip(same, mid) for x, y in zip(p, q)) / math.sqrt(sum(x * x for p in same for x in p) * sum(x * x for p in mid for x in p))
def drive_volume():                               # the CD drive's own volume matrix (0x80 = as on the disc), in the saved state
    d = open(f'{D}/state.pst', 'rb').read()
    for i in range(len(d) - 2):
        if d[i] == 0x78 and d[i + 1] in (0x01, 0x5e, 0x9c, 0xda):
            try: o = zlib.decompressobj().decompress(d[i:])
            except zlib.error: continue
            j = o.find(b'CDF5')
            if j >= 0: return list(o[j + 8:j + 12])        # applied: left to left, left to right, right to left, right to right
    sys.exit('FAILED: no drive volume in the saved state')
vol = drive_volume(); assert vol[1] == vol[2] == 0 and vol[0] == vol[3], vol; drive = 20 * math.log10(vol[0] / 128)
gain = sum(x * y for p, q in zip(same, mid) for x, y in zip(p, q)) / sum(x * x for p in same for x in p)
print(f'music: on the disc {db(*same):.2f} dB, received by the game {db(*mid):.2f} dB, likeness {like:.4f}, gain {gain:.4f}; the game set the drive to {vol[0]}/128 = {drive:.2f} dB')
g = s['spu']      # main_l and main_r are shown as half of their value (spu_debug_info); the sum is cut to 16 bits before the main volume (psx-spx)
pred = [[max(-32768, min(32767, v + m * g['cd_' + c] / 32768)) * g['main_' + c] / 16384 for v, m in zip(tap(3)[k], cd[k])] for k, c in enumerate('lr')]; o, host = tap(0), tap(2)
print(f"volumes main {g['main_l']} {g['main_r']} music {g['cd_l']} {g['cd_r']}; voices + music x volumes {db(*pred):.2f} dB, the chip's output {db(*o):.2f} dB, to the speakers {db(*host):.2f} dB")
sys.exit(0 if like > .95 and abs(db(*same) + drive - db(*mid)) < .5 and abs(db(*pred) - db(*o)) < 1 and abs(db(*o) - db(*host)) < 1 else 'FAILED: more than 1 dB apart, or not the same music')
