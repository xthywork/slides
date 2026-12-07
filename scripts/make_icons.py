#!/usr/bin/env python3
"""Draw the hub's app icons as PNG files using only the standard library.

Writes assets/icons/icon-{180,192,512}.png and icon-maskable-512.png.
The design matches the favicon: two stacked slides with a play mark.
"""
from pathlib import Path
import struct
import zlib

OUT = Path(__file__).resolve().parent.parent / 'assets' / 'icons'
BG = (24, 126, 100)        # #187e64
BACK = (140, 197, 170)     # light green card
FRONT = (255, 255, 255)
MARK = (24, 126, 100)


def rounded(x, y, box, radius):
    x0, y0, x1, y1 = box
    if not (x0 <= x <= x1 and y0 <= y <= y1):
        return False
    cx = min(max(x, x0 + radius), x1 - radius)
    cy = min(max(y, y0 + radius), y1 - radius)
    return (x - cx) ** 2 + (y - cy) ** 2 <= radius ** 2


def triangle(x, y, a, b, c):
    def side(p, q, r):
        return (p[0] - r[0]) * (q[1] - r[1]) - (q[0] - r[0]) * (p[1] - r[1])
    d1, d2, d3 = side((x, y), a, b), side((x, y), b, c), side((x, y), c, a)
    return not ((d1 < 0 or d2 < 0 or d3 < 0) and (d1 > 0 or d2 > 0 or d3 > 0))


def colour_at(u, v, inset):
    """u, v in 0..1 over the whole icon; inset shrinks the artwork (maskable safe zone)."""
    s = 1 - 2 * inset
    x, y = (u - inset) / s, (v - inset) / s
    if rounded(x, y, (0.20, 0.17, 0.82, 0.69), 0.07):
        if triangle(x, y, (0.44, 0.30), (0.44, 0.56), (0.64, 0.43)):
            return MARK
        return FRONT
    if rounded(x, y, (0.12, 0.31, 0.74, 0.83), 0.07):
        return BACK
    return BG


def render(size, inset, samples=4):
    rows = []
    for py in range(size):
        row = bytearray([0])
        for px in range(size):
            acc = [0, 0, 0]
            for sy in range(samples):
                for sx in range(samples):
                    c = colour_at((px + (sx + .5) / samples) / size, (py + (sy + .5) / samples) / size, inset)
                    acc[0] += c[0]; acc[1] += c[1]; acc[2] += c[2]
            n = samples * samples
            row += bytes((acc[0] // n, acc[1] // n, acc[2] // n))
        rows.append(bytes(row))
    raw = zlib.compress(b''.join(rows), 9)

    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    return b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', size, size, 8, 2, 0, 0, 0)) + chunk(b'IDAT', raw) + chunk(b'IEND', b'')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, size, inset in [('icon-180.png', 180, 0.04), ('icon-192.png', 192, 0.04),
                              ('icon-512.png', 512, 0.04), ('icon-maskable-512.png', 512, 0.12)]:
        (OUT / name).write_bytes(render(size, inset))
        print('wrote', OUT / name)


if __name__ == '__main__':
    main()
