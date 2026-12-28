#!/usr/bin/env python3
"""make_icon.py: the port's own icon (a skateboard in the air, drawn here; nothing from the game) and its logo. Writes assets/psxrecomp.svg, .png and
.ico, the names the kit's build looks for, and docs/logo.svg. Run with python3 -I from anywhere; standard library only (drawing code: Spyro's port)."""
import math, os, struct, zlib

ASSETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'assets')
S = 512                                                   # the drawing is 512 x 512
BACK = '#171228'
TILT = math.radians(-18)                                   # nose up
def turn(points, cx=256, cy=236):
    c, s = math.cos(TILT), math.sin(TILT)
    return [(round(cx + x * c - y * s), round(cy + x * s + y * c)) for x, y in points]
def disc(x, y, r): return [(x + r * math.cos(k * math.pi / 16), y + r * math.sin(k * math.pi / 16)) for k in range(32)]
# the deck seen from the side, its two ends turned up: the line of its top face from tail to nose, then the same line 34 lower
TOP = [(-206, -46), (-184, -26), (-156, -8), (-124, 0), (124, 0), (156, -8), (184, -26), (206, -46)]
DECK = TOP + [(x * 0.97, y + 34) for x, y in reversed(TOP)]
GRIP = TOP + [(x * 0.99, y + 11) for x, y in reversed(TOP)]
SHAPES = [                                                 # (colour, polygon), painted in this order
    ('#4a3f7a', [(70, 396), (250, 396), (244, 414), (64, 414)]), ('#4a3f7a', [(290, 396), (446, 396), (440, 414), (284, 414)]),    # speed lines
    ('#35305c', [(132, 436), (338, 436), (332, 452), (126, 452)]),
    ('#f79a27', turn(DECK)), ('#2b2740', turn(GRIP)),
    ('#c9d2e0', turn([(-128, 34), (-72, 34), (-86, 60), (-114, 60)])), ('#c9d2e0', turn([(72, 34), (128, 34), (114, 60), (86, 60)])),    # the trucks
    ('#ffd65a', turn(disc(-100, 80, 38))), ('#ffd65a', turn(disc(100, 80, 38))),
    ('#8a5a12', turn(disc(-100, 80, 13))), ('#8a5a12', turn(disc(100, 80, 13))),
]


def rgb(c): return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))


def inside(poly, x, y):
    hit, j = False, len(poly) - 1
    for i in range(len(poly)):
        (xi, yi), (xj, yj) = poly[i], poly[j]
        if (yi > y) != (yj > y) and x < (xj - xi) * (y - yi) / (yj - yi) + xi:
            hit = not hit
        j = i
    return hit


def corner(x, y, r=96):
    """True inside the rounded square."""
    cx, cy = min(max(x, r), S - r), min(max(y, r), S - r)
    return (x - cx) ** 2 + (y - cy) ** 2 <= r * r


def render(n=3):
    big = []                                              # one row of colours for each of the S * n lines, None = outside
    for j in range(S * n):
        y = (j + 0.5) / n
        row = [rgb(BACK) if corner((i + 0.5) / n, y) else None for i in range(S * n)]
        for colour, poly in SHAPES:
            ys = [p[1] for p in poly]
            if not min(ys) <= y <= max(ys):
                continue
            cuts = sorted((x2 - x1) * (y - y1) / (y2 - y1) + x1
                          for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]) if (y1 > y) != (y2 > y))
            c = rgb(colour)
            for a, b in zip(cuts[::2], cuts[1::2]):
                for i in range(max(0, int(a * n + 0.5)), min(S * n, int(b * n + 0.5))):
                    row[i] = c
        big.append(row)
    out = []
    for j in range(S):
        line = []
        for i in range(S):
            seen = [big[j * n + b][i * n + a] for a in range(n) for b in range(n)]
            full = [p for p in seen if p]
            if not full:
                line.append((0, 0, 0, 0)); continue
            line.append(tuple(round(sum(p[k] for p in full) / len(full)) for k in range(3)) + (round(255 * len(full) / len(seen)),))
        out.append(line)
    return out


def shrink(image, size):
    n, out = len(image), []
    for j in range(size):
        line = []
        for i in range(size):
            box = [image[y][x] for y in range(j * n // size, (j + 1) * n // size) for x in range(i * n // size, (i + 1) * n // size)]
            a = sum(p[3] for p in box)
            line.append(tuple(round(sum(p[k] * p[3] for p in box) / a) if a else 0 for k in range(3)) + (round(a / len(box)),))
        out.append(line)
    return out


def png(image):
    n = len(image)
    raw = b''.join(b'\0' + bytes(v for p in line for v in p) for line in image)
    def chunk(kind, data): return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data))
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', n, n, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b'')


def main():
    full = render()
    with open(os.path.join(ASSETS, 'psxrecomp.png'), 'wb') as f:
        f.write(png(full))
    sizes = (256, 128, 64, 48, 32, 16)
    pictures = [png(shrink(full, s)) for s in sizes]
    head, at = struct.pack('<HHH', 0, 1, len(sizes)), 6 + 16 * len(sizes)
    for s, p in zip(sizes, pictures):
        head += struct.pack('<BBBBHHII', s % 256, s % 256, 0, 0, 1, 32, len(p), at)
        at += len(p)
    with open(os.path.join(ASSETS, 'psxrecomp.ico'), 'wb') as f:
        f.write(head + b''.join(pictures))
    shapes = ''.join(f'<polygon fill="{c}" points="{" ".join(f"{x},{y}" for x, y in p)}"/>' for c, p in SHAPES)
    with open(os.path.join(ASSETS, 'psxrecomp.svg'), 'w', encoding='utf-8') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {S} {S}"><rect width="{S}" height="{S}" rx="96" fill="{BACK}"/>{shapes}</svg>\n')
    logo = (f'<svg xmlns="http://www.w3.org/2000/svg" width="640" height="128" viewBox="0 0 640 128" role="img" aria-label="Tony Hawk\'s Pro Skater 4 Recompiled">'
            f'<rect width="640" height="128" rx="24" fill="{BACK}"/><g transform="translate(16 16) scale(0.1875)"><rect width="{S}" height="{S}" rx="96" fill="{BACK}"/>{shapes}</g>'
            '<g fill="#ffffff" font-family="Helvetica, Arial, sans-serif" font-weight="700"><text x="132" y="62" font-size="34">Pro Skater 4</text>'
            '<text x="132" y="100" font-size="24" fill="#f79a27">Recompiled</text></g></svg>\n')
    with open(os.path.join(ASSETS, '..', 'docs', 'logo.svg'), 'w', encoding='utf-8') as f:
        f.write(logo)
    print('icon written')


if __name__ == '__main__':
    main()
