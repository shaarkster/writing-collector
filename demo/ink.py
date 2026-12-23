#!/usr/bin/env python3
"""ink.py: text as pen strokes, from a single-line SVG font with small random variations.

    python3 demo/ink.py FONT.svg SEED LINE [LINE...]

prints them as demo/guide.ns has them (its gdInk).  Those are of EMSPepita.svg,
from https://gitlab.com/oskay/svg-fonts (fonts/EMS), with seed 7:

    python3 demo/ink.py EMSPepita.svg 7 "Meet Jack at the" "station at 4:15 pm."
"""
import math, random, re, sys
import xml.etree.ElementTree as ET


def font(path):
    root = ET.parse(path).getroot()
    f = next(e for e in root.iter() if e.tag.endswith("}font") or e.tag == "font")
    glyphs, default = {}, float(f.get("horiz-adv-x", 500))
    for g in f:
        if g.get("unicode"):
            glyphs[g.get("unicode")] = (float(g.get("horiz-adv-x", default)), strokes(g.get("d") or ""))
    return glyphs


def strokes(d):
    """An SVG path (M, L, H, V, C, Q, Z, either case) as lists of points."""
    t, out, i, cmd, x, y = re.findall(r"[MLHVCQZmlhvcqzA-DF-Zabdf-z]|[-+]?\d*\.?\d+(?:[eE][-+]?\d+)?", d), [], 0, "", 0.0, 0.0
    def num():
        nonlocal i
        i += 1
        return float(t[i - 1])
    while i < len(t):
        if t[i].isalpha():
            cmd = t[i]
            i += 1
        rel, c = cmd.islower(), cmd.upper()
        ox, oy = (x, y) if rel else (0, 0)
        if c == "Z":
            out[-1].append(out[-1][0])
        elif c in "ML":
            x, y = ox + num(), oy + num()
            if c == "M":
                out.append([(x, y)])
                cmd = "l" if rel else "L"
            else:
                out[-1].append((x, y))
        elif c == "H":
            x = ox + num()
            out[-1].append((x, y))
        elif c == "V":
            y = oy + num()
            out[-1].append((x, y))
        elif c in "CQ":
            p = [(x, y)] + [(ox + num(), oy + num()) for _ in range(3 if c == "C" else 2)]
            n = len(p) - 1
            for k in range(1, 9):
                u = k / 8
                out[-1].append(tuple(sum(math.comb(n, j) * u**j * (1 - u)**(n - j) * p[j][a] for j in range(n + 1)) for a in (0, 1)))
            x, y = p[-1]
        else:
            sys.exit("ink.py: path command %s" % cmd)
    return [s for s in out if s]


def even(s, step):
    """The stroke's points, step apart."""
    out, left = [s[0]], step
    for (ax, ay), (bx, by) in zip(s, s[1:]):
        d = math.hypot(bx - ax, by - ay)
        while d >= left > 0:
            ax, ay = ax + (bx - ax) * left / d, ay + (by - ay) * left / d
            out.append((ax, ay))
            d, left = d - left, step
        left -= d
    return out + [s[-1]]


def ink(path, seed, lines, width=276, left=12, top=46, pitch=58):
    """==> strokes in the writing area: each letter turned, sized and set a
    little differently, its line a little unsteady, so no two are the same."""
    g, r = font(path), random.Random(seed)
    k = width / max(sum(g[c][0] for c in line) for line in lines)
    out = []
    for n, line in enumerate(lines):
        x, drift = left + r.uniform(0, 5), r.uniform(-.012, .012)
        for c in line:
            adv, ss = g[c]
            a, sx, sy = r.gauss(0, .035), r.gauss(1, .05), r.gauss(1, .05)
            dy = r.gauss(0, 1.0)
            w = [(r.uniform(0, 6.3), r.uniform(.10, .2), r.uniform(.2, .55)) for _ in range(4)]
            for s in ss:
                q = []
                for j, (px, py) in enumerate(even([(px * k * sx, py * k * sy) for px, py in s], 2.5)):
                    ux = px * math.cos(a) - py * math.sin(a) + w[0][2] * math.sin(w[0][0] + j * w[0][1] * 2.5)
                    uy = px * math.sin(a) + py * math.cos(a) + w[1][2] * math.sin(w[1][0] + j * w[1][1] * 2.5)
                    p = [round(x + ux), round(top + n * pitch + dy + drift * (x - left) - uy)]
                    if q[-2:] != p:
                        q += p
                out.append(q if len(q) > 2 else q + [q[0] + 1, q[1] + 1])
            x += adv * k * r.gauss(1, .03)
    return out


if __name__ == "__main__":
    if len(sys.argv) < 4:
        sys.exit(__doc__)
    print(",\n".join("\t[" + ", ".join(map(str, s)) + "]" for s in ink(sys.argv[1], int(sys.argv[2]), sys.argv[3:])))
