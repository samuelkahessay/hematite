"""Draws the icon's two pictures: icon.py FOLDER

streak.svg is a handwritten "h" in hematite's red streak, streak and all its unevenness made up here.
stone.svg is the smooth dark stone that wrote it, resting where the stroke ends.
"""
import math
import pathlib
import random
import sys

# The letter is written in two strokes: up, over and down the stem, then the arch that ends at the stone.
STEM = [
    ((150, 640), (290, 600), (455, 420), (462, 268)),
    ((462, 268), (466, 150), (362, 146), (344, 290)),
    ((344, 290), (326, 440), (318, 600), (308, 764)),
]
ARCH = [
    ((322, 716), (344, 590), (410, 474), (488, 482)),
    ((488, 482), (572, 492), (500, 640), (524, 712)),
    ((524, 712), (548, 786), (640, 762), (720, 640)),
]
STONE = (742, 588, 158, 116, -32)


def point(curve, t):
    a, b, c, d = curve
    u = 1 - t
    return tuple(u**3 * a[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t**3 * d[i] for i in (0, 1))


def outline(points):
    return "M" + "L".join(f"{x:.0f} {y:.0f}" for x, y in points) + "Z"


def streak(stroke, seed):
    """A stroke's two edges: broad going down, narrow going up, with a rough edge."""
    rng = random.Random(seed)
    points = [point(curve, i / 24) for curve in stroke for i in range(24)] + [stroke[-1][3]]
    left, right = [], []
    width, rough = 40.0, [0.0, 0.0]
    for i, (x, y) in enumerate(points):
        (x0, y0), (x1, y1) = points[max(i - 1, 0)], points[min(i + 1, len(points) - 1)]
        long = math.hypot(x1 - x0, y1 - y0)
        dx, dy = (x1 - x0) / long, (y1 - y0) / long
        width += (58 + 22 * dy - width) * 0.25
        start = min(1, 0.25 + i / 14)
        rough = [0.5 * r + rng.uniform(-1.9, 1.9) for r in rough]
        left.append((x - dy * (width / 2 * start + rough[0]), y + dx * (width / 2 * start + rough[0])))
        right.append((x + dy * (width / 2 * start + rough[1]), y - dx * (width / 2 * start + rough[1])))
    return left, right


def pebble(x, y, rx, ry, tilt):
    """A rounded shape a little off an oval."""
    r, points = math.radians(tilt), []
    for k in range(72):
        a = math.tau * k / 72
        f = 1 + 0.035 * math.sin(2 * a + 0.7) + 0.02 * math.sin(3 * a + 2.1)
        px = rx * f * math.copysign(abs(math.cos(a)) ** 0.87, math.cos(a))
        py = ry * f * math.copysign(abs(math.sin(a)) ** 0.87, math.sin(a))
        points.append((x + px * math.cos(r) - py * math.sin(r), y + px * math.sin(r) + py * math.cos(r)))
    return outline(points)


def shade(name, box, stops):
    x1, y1, x2, y2 = (round(v) for v in box)
    inner = "".join(f'<stop offset="{at}" stop-color="{color}" stop-opacity="{alpha}"/>' for at, color, alpha in stops)
    return f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}">{inner}</linearGradient>'


def svg(defs, body):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024"><defs>{defs}</defs>{body}</svg>\n'


def main():
    folder = pathlib.Path(sys.argv[1])
    pieces = ""
    for left, right in (streak(STEM, 4), streak(ARCH, 9)):
        # Drawn piece by piece, so a stroke stays solid where it crosses itself.
        pieces += "".join(outline([*left[i : i + 3], *right[i : i + 3][::-1]]) for i in range(len(left) - 2))
    (folder / "streak.svg").write_text(svg(shade("s", (200, 200, 640, 800), [(0, "#c8382a", 1), (1, "#a11d17", 1)]), f'<path fill="url(#s)" d="{pieces}"/>'))
    x, y, rx, ry, tilt = STONE
    defs = shade("b", (x - rx * 0.5, y - ry, x + rx * 0.45, y + ry), [(0, "#55555c", 1), (0.5, "#1f1f24", 1), (1, "#0b0b0d", 1)])
    defs += shade("l", (x - rx * 0.4, y - ry * 0.8, x + rx * 0.15, y + ry * 0.1), [(0, "#fff", 0.6), (1, "#fff", 0)])
    light = pebble(x - rx * 0.14, y - ry * 0.32, rx * 0.62, ry * 0.42, tilt)
    (folder / "stone.svg").write_text(svg(defs, f'<path fill="url(#b)" d="{pebble(*STONE)}"/><path fill="url(#l)" d="{light}"/>'))


main()
