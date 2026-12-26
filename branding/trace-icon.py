#!/usr/bin/env python3
"""Trace icons/product_logo_1024.png into a Chromium .icon file (flat colours, straight lines).
Usage: trace-icon.py OUT.icon MAX_VALUES      Needs Pillow."""
import sys
from pathlib import Path
from PIL import Image

N = 256
here = Path(__file__).parent
logo = Image.open(here / 'icons/product_logo_1024.png').convert('RGBA').resize((N, N), Image.LANCZOS)
px = logo.load()
solid = lambda x, y: 0 <= x < N and 0 <= y < N and px[x, y][3] > 127
leaf = lambda x, y: solid(x, y) and px[x, y][1] > px[x, y][0]
CUTS = (0, 118, 178, N)  # the peach fades from light to dark, so it is three bands
LAYERS = [leaf] + [lambda x, y, a=a, b=b: solid(x, y) and not leaf(x, y) and a <= y < b for a, b in zip(CUTS, CUTS[1:])]

def loops(inside):
    nxt = {}
    for y in range(N):
        for x in range(N):
            if inside(x, y):
                for hit, a, b in ((inside(x, y - 1), (x, y), (x + 1, y)), (inside(x + 1, y), (x + 1, y), (x + 1, y + 1)),
                                  (inside(x, y + 1), (x + 1, y + 1), (x, y + 1)), (inside(x - 1, y), (x, y + 1), (x, y))):
                    if not hit:
                        nxt.setdefault(a, []).append(b)
    while nxt:
        start = p = next(iter(nxt)); out = []
        while True:
            out.append(p); q = nxt[p].pop()
            if not nxt[p]: del nxt[p]
            p = q
            if p == start: break
        yield out

def area(p):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2

def thin(p, tol):  # Ramer-Douglas-Peucker on an open line
    keep, todo = {0, len(p) - 1}, [(0, len(p) - 1)]
    while todo:
        i, j = todo.pop(); (x1, y1), (x2, y2) = p[i], p[j]; dx, dy = x2 - x1, y2 - y1; d = (dx * dx + dy * dy) ** .5
        best, at = 0, None
        for k in range(i + 1, j):
            e = abs(dy * (p[k][0] - x1) - dx * (p[k][1] - y1)) / d if d else ((p[k][0] - x1) ** 2 + (p[k][1] - y1) ** 2) ** .5
            if e > best: best, at = e, k
        if best > tol: keep.add(at); todo += [(i, at), (at, j)]
    return [p[k] for k in sorted(keep)]

def simplify(p, tol):
    far = max(range(len(p)), key=lambda k: (p[k][0] - p[0][0]) ** 2 + (p[k][1] - p[0][1]) ** 2)
    return thin(p[:far + 1], tol)[:-1] + thin(p[far:] + p[:1], tol)[:-1]

def colour(inside):
    c = [px[x, y][:3] for y in range(N) for x in range(N) if inside(x, y)]
    return [sum(v) // len(c) for v in zip(*c)]

shapes = [(colour(f), [p for p in loops(f) if area(p) > 40]) for f in LAYERS]
limit, tol = int(sys.argv[2]), .6
while True:
    out, count = ['CANVAS_DIMENSIONS, 24,'], 2
    for n, (c, ps) in enumerate(shapes):
        if n: out.append('NEW_PATH,'); count += 1
        out.append('PATH_COLOR_ARGB, 0xFF, ' + ', '.join(f'0x{v:02X}' for v in c) + ','); count += 5
        for p in ps:
            q = simplify(p, tol)
            if len(q) < 3 or area(q) < 40: continue
            for k, (x, y) in enumerate(q):
                out.append(f"{'LINE_TO' if k else 'MOVE_TO'}, {x * 24 / N:.2f}f, {y * 24 / N:.2f}f,"); count += 3
            out.append('CLOSE,'); count += 1
    if count <= limit: break
    tol *= 1.04
out[-1] = out[-1].rstrip(',')
Path(sys.argv[1]).write_text('// The Peach logo, traced by branding/trace-icon.py. Do not edit by hand.\n' + '\n'.join(out) + '\n')
print(f'{count} values, tolerance {tol:.2f}/{N}')
