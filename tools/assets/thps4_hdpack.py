#!/usr/bin/env python3
"""thps4_hdpack.py - make an HD texture pack for Tony Hawk's Pro Skater 4 (PS1, French or English disc) from your own disc. Python 3, standard library only.

  thps4_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "DualPass HD (textures from your disc)". This is the command line version.
Every texture is made 4 times larger, with its own colours. Keep the pack on your machine: it is made from the game's artwork. This tool contains no
game data. The two passes are explained in dualpass.py (common to several ports, taken as it is, hdtool 6838abb); what is on the disc, in thps4_textures.py.

Files read by psxrecomp: Hashes.ini + thps4-texture-replacements/TTTTTTTT-*.png, T = CRC-32 of the picture that the game uploads.
  T-index.png     red = palette index: one picture follows every palette. Pass 1 only.
  T-PPPPPPPP.png  colours, for one palette (P = CRC-32 of the palette). It wins over T-index."""
import os, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thps4_textures as t, dualpass as d
VERSION = 1      # raise it when the pictures change: the launcher then makes the pack again

def drawing(w, h, px, pal, tile, part):
    """tile: a texture of a model, which the game repeats: where its opposite borders go on, both passes go on over the joint. part: a piece of a
    bitmap (see Tex): both passes go on over the cut, so that it is not seen"""
    small = w * h < 64
    if tile:
        col = [pal[i] for i in px]; ys, xs = d.around(w, h, *d.opposite(col, w, h))
        return d.Art(w, h, px, pal, [col[y * w + x] for y in ys for x in xs], d.PAD, small=small)
    if not part: return d.Art(w, h, px, pal, small=small)                                          # a letter
    rows, x0, y0, short = part; far, low, m = len(rows[0]) - 1, len(rows) - 1, d.PAD
    if (w, h) == (far + 1, low + 1): return d.Art(w, h, px, pal, small=small, follow=int(short))
    around = [pal[rows[min(max(y, 0), low)][min(max(x, 0), far)]] for y in range(y0 - m, y0 + h + m) for x in range(x0 - m, x0 + w + m)]
    return d.Art(w, h, px, pal, around, m, small=small and w > 8, follow=int(short))

def read(source, only, say):
    arts, known, sheets = [], {}, {}; say(.1, 'Reading the disc')
    for n in t.textures(t.Disc(source)):
        if only and not any(n.where.startswith(v) for v in only.split(',')): continue
        w = n.words * 16 // n.bits; px = n.data if n.bits == 8 else bytes(v for b in n.data for v in (b & 15, b >> 4))
        if not w * n.h or not any(n.pal[v] for v in set(px)): continue                              # nothing to see
        k = w, n.h, px, n.pal; mode = n.bits // 8
        if k not in known: known[k] = len(arts); arts.append(drawing(*k, n.see is not None, n.part))
        s = sheets.setdefault(zlib.crc32(n.data), dict(w=n.words, h=n.h, data=n.data, put={}, index=(mode, {(0, 0, w, n.h): known[k]})))
        s['put'].setdefault((mode, n.pal), {})[0, 0, w, n.h] = known[k]
    return arts, sheets

if __name__ == '__main__':
    d.run(d.Tool("Tony Hawk's Pro Skater 4", 'thps4_hdpack.py', VERSION, 'thps4-texture-replacements', read, __doc__, few=2000,
                 only=('--files', 'only these files of CD.WAD, for a test: 6a950cf5,b4d49fd2')))
