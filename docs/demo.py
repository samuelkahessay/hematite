# /// script
# requires-python = ">=3.11"
# dependencies = ["numpy"]
# ///
"""Turns the scene in docs/demo.blood into the animated picture at the top of the README.

    blood build hematite.demo.main -o /tmp/hematite-demo
    /tmp/hematite-demo | uv run docs/demo.py > .github/readme/hematite.svg

The recording lists every shape and word the app drew, frame by frame. This keeps as few frames
of the graph as it can while no dot strays more than SLACK points from where the app put it.
"""

import sys
from html import escape

import numpy as np

WIDTH, HEIGHT = 1000, 650
SLACK = 0.7
# What shows where animation is off.
STILL_MS = 4100
GRAPH = (240.0, 46.0, 760.0, 604.0)
ROLES = "ground side raised line text soft faint accent on_accent link missing danger node scrim".split()

# --- Reading the recording ---------------------------------------------------------------------


def srgb(v):
    return round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055))


def hexed(rgb):
    return "#%02x%02x%02x" % tuple(rgb)


class Quad:
    def __init__(self, f):
        v = [float(x) for x in f]
        self.flags = int(f[1])
        self.rect, self.clip, self.radius = v[2:6], v[6:10], v[10]
        self.border, self.fill, self.edge, self.shadow = v[14], v[18:22], v[22:26], v[26:30]
        self.over = bool(self.flags & 4)

    def ink(self, v):
        """The colour as sRGB, and how opaque it is."""
        a = min(v[3], 1.0)
        return (tuple(srgb(min(c / a, 1.0)) for c in v[:3]) if a > 0 else (0, 0, 0)), round(a, 2)


class Run:
    def __init__(self, line):
        f = line.split(" ", 16)
        self.size, self.face, align = float(f[1]), int(f[2]), int(f[3])
        self.rect, self.clip = [float(x) for x in f[4:8]], [float(x) for x in f[8:12]]
        self.rgb, self.alpha, self.text = tuple(map(int, f[12:15])), int(f[15]) / 255, f[16]
        self.over, self.centred = bool(align & 128), align & 3 == 1


class Icon:
    def __init__(self, line):
        f = line.split(" ")
        self.over = bool(int(f[3]) & 128)
        self.rect, self.rgb, self.name = [float(x) for x in f[4:8]], tuple(map(int, f[8:11])), f[12]


class Frame:
    def __init__(self, f):
        self.t, self.pointer = float(f[1]), (float(f[2]), float(f[3]))
        self.quads, self.lines, self.runs, self.icons, self.tris, self.notes = [], [], [], [], [], []


frames, edges, themes, keys, looks, end = [], [], {}, [], [(0.0, "Hematite Dark")], 0.0
for line in sys.stdin:
    line = line.rstrip("\n")
    kind, _, rest = line.partition(" ")
    if kind == "F":
        frames.append(Frame(line.split()))
    elif kind == "Q":
        frames[-1].quads.append(Quad(rest.split()))
    elif kind == "T":
        frames[-1].tris.append([float(x) for x in rest.split()])
    elif kind == "R":
        frames[-1].runs.append(Run(line))
    elif kind == "I":
        frames[-1].icons.append(Icon(line))
    elif kind == "G":
        frames[-1].notes.append([float(x) for x in rest.split()])
    elif kind == "L":
        edges.append(tuple(map(int, rest.split())))
    elif kind == "M":
        name, *colours = rest.split(" | ")
        themes[name] = {r: [float(x) for x in c.split()] for r, c in zip(ROLES, colours)}
    elif kind in "KS":
        t, _, what = rest.partition(" ")
        (keys if kind == "K" else looks).append((float(t), what))
    elif kind == "E":
        end = float(rest)

for f in frames:
    # Two triangles make one straight line: its ends are the middles of the short sides.
    for one, two in zip(f.tris[::2], f.tris[1::2]):
        ax, ay, bx, by, cx, cy = one[:6]
        dx, dy = two[4], two[5]
        a = one[9]
        ink = tuple(srgb(min(c / a, 1.0)) for c in one[6:9])
        f.lines.append((((ax + dx) / 2, (ay + dy) / 2, (bx + cx) / 2, (by + cy) / 2), ink, round(a, 2), float(np.hypot(ax - dx, ay - dy))))

BASE = {r: tuple(srgb(c) for c in v[:3]) for r, v in themes["Hematite Dark"].items()}
# The first role with a colour wins, except where another theme tells two roles apart.
BY_COLOUR = {}
for r, c in BASE.items():
    BY_COLOUR.setdefault(c, r)


INKS = {"icon": {"ground": "on_accent"}, "words": {"ground": "on_accent", "accent": "link"}, "shape": {}}


def role(rgb, kind="shape"):
    for c, r in BY_COLOUR.items():
        if max(abs(a - b) for a, b in zip(c, rgb)) <= 1:
            return INKS[kind].get(r, r)
    return hexed(rgb)


# --- Writing times and values ------------------------------------------------------------------


def num(v, places=1):
    s = f"{v:.{places}f}".rstrip("0").rstrip(".") if places else str(round(v))
    return "0" if s in ("-0", "") else s


def at(t):
    return num(min(max(t / end, 0), 1), 5)


def animate(attr, points, how="linear", tag="animate", extra=""):
    """`points` are (time, value). Values hold before the first and after the last."""
    if points[0][0] > 0:
        points = [(0, points[0][1]), *points]
    if how == "linear" and points[-1][0] < end:
        points = [*points, (end, points[-1][1])]
    mode = ' calcMode="discrete"' if how == "discrete" else ""
    return (
        f'<{tag} attributeName="{attr}"{extra}{mode} dur="{num(end / 1000, 3)}s" repeatCount="indefinite" '
        f'keyTimes="{";".join(at(t) for t, _ in points)}" values="{";".join(v for _, v in points)}"/>'
    )


SLIDE = ' type="translate"'


def value_at(points, t):
    return [v for when, v in points if when <= t][-1]


def painted(attr, r):
    """The attribute for a role's colour, and the animation that follows the theme."""
    if r.startswith("#"):
        return f' {attr}="{r}"', ""
    colours = [(t, hexed(srgb(c) for c in themes[name][r][:3])) for t, name in looks]
    base = colours[0][1]
    if all(c == base for _, c in colours):
        return f' {attr}="{base}"', ""
    return f' {attr}="{base}"', animate(attr, colours, "discrete")


def through(ink, ground, alpha, theme="Hematite Dark"):
    """How opaque `ink` must be here to look as it does in the app, which mixes colours in linear light."""
    over, under = np.array(themes[theme][ink][:3]), np.array(themes[theme][ground][:3])
    look, over, under = ([srgb(c) for c in v] for v in (over * alpha + under * (1 - alpha), over, under))
    span = np.subtract(over, under)
    return num(float(np.dot(np.subtract(look, under), span) / np.dot(span, span)), 2)


def shown(spans):
    """Visibility for a set of (from, to) times."""
    if spans == [(0.0, end)]:
        return "", ""
    points = [] if spans[0][0] <= 0 else [(0, "hidden")]
    for a, b in spans:
        points.append((a, "visible"))
        if b < end:
            points.append((b, "hidden"))
    now = value_at(points, STILL_MS)
    return ("" if now == "visible" else ' visibility="hidden"'), animate("visibility", points, "discrete")


# --- Everything but the graph: things that appear, stay put, and go ------------------------------

ICONS = {
    "square.and.pencil": "M8.5 4H5a2 2 0 0 0-2 2v7a2 2 0 0 0 2 2h7a2 2 0 0 0 2-2V9.5M7 11l.5-2.3L14 2.2l1.8 1.8-6.5 6.5z",
    "folder.badge.plus": "M15.500 8.500V13a1.500 1.500 0 0 1-1.500 1.500H4A1.500 1.500 0 0 1 2.500 13V5A1.500 1.500 0 0 1 4 3.500h2.500L8 5h2.500M2.500 7.200h9M14 2.500v4M12 4.500h4",
    "chevron.right": "M4.300 2.500 7.700 6 4.300 9.500",
    "chevron.down": "M2.500 4.300 6 7.700 9.500 4.300",
    "pencil": "M3 15l.8-3L12.500 3.300l2.200 2.200L6 14.200z",
    "book": "M9 5C7.500 3.800 5 3.600 2.500 4v9.500C5 13.100 7.500 13.300 9 14.500c1.500-1.200 4-1.400 6.500-1V4C13 3.600 10.500 3.800 9 5zv9.500",
    "ellipsis": "M4 9h.01M9 9h.01M14 9h.01",
    "point.3.connected.trianglepath.dotted": "M6 5h6M5.100 6.800l2.900 5M12.900 6.800l-2.900 5M4.200 3.200a1.800 1.800 0 1 0 .01 0zM13.800 3.200a1.800 1.800 0 1 0 .01 0zM9 11.800a1.800 1.800 0 1 0 .01 0z",
    "paintpalette": "M9 3.200c-3.900 0-6.800 2.500-6.800 5.900 0 3.200 2.800 5.700 6.100 5.700 1.400 0 1.900-.8 1.700-1.700-.3-1.200.4-1.900 1.500-1.900h1.900c1.500 0 2.400-1 2.400-2.400C15.800 5.500 12.900 3.200 9 3.200zM5.600 9.300h.01M6.900 6.500h.01M10 5.700h.01M12.800 7.300h.01",
    "square": "M5 3h8a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z",
    "checkmark": "M3.500 9.500 7.300 13 14.500 4.500",
}
# A filled square with a tick cut out of it.
TICKED = "M5 2.400h8A2.600 2.600 0 0 1 15.600 5v8a2.600 2.600 0 0 1-2.600 2.600H5A2.600 2.600 0 0 1 2.400 13V5A2.600 2.600 0 0 1 5 2.400zM11.700 5.300 8 10.800 6.100 8.900 5.200 9.900 8.200 12.800 12.800 6.100z"
ICON_BOX = {"chevron.right": 12, "chevron.down": 12}
DOTTED = {"ellipsis": 2.6, "paintpalette": 1.5, "point.3.connected.trianglepath.dotted": 1.2}


def box(rect, clip, radius, inset=0.0):
    """A rectangle cut to its clip, as attributes."""
    x, y, w, h = rect
    if clip[2] > 0 and radius < 0.5:
        x2, y2 = min(x + w, clip[0] + clip[2]), min(y + h, clip[1] + clip[3])
        x, y = max(x, clip[0]), max(y, clip[1])
        w, h = x2 - x, y2 - y
    if w <= 0 or h <= 0 or (clip[2] > 0 and y >= clip[1] + clip[3]):
        return None
    r = f' rx="{num(max(radius - inset, 0), 2)}"' if radius > 0 else ""
    return f'<rect x="{num(x + inset, 2)}" y="{num(y + inset, 2)}" width="{num(w - 2 * inset, 2)}" height="{num(h - 2 * inset, 2)}"{r}/>'


def words(r, x, y):
    fit = "" if r.centred or not r.text.strip() else f' textLength="{num(length(r), 1)}"'
    return f'<text x="{num(x, 1)}" y="{num(y, 1)}"{fit}>{escape(r.text.rstrip(), quote=False)}</text>'


EDITOR_SLACK = 40  # The editor asks for a line this much wider than its words.


def length(r):
    if r.face == 4:
        return (r.rect[2] - EDITOR_SLACK) * len(r.text.rstrip()) / len(r.text)
    # Trailing spaces are part of the width the app measured, but not of what is drawn.
    trailing = len(r.text) - len(r.text.rstrip())
    return r.rect[2] - trailing * 0.282 * r.size


def baseline(r):
    """The app puts baselines on whole pixels, and a pixel is half a point."""
    line = 1.1777 * r.size
    middle = (r.rect[3] - line) / 2 if r.face == 4 or is_label(r) else 0
    return np.ceil((r.rect[1] + middle + 0.952 * r.size) * 2) / 2


def in_graph(clip):
    return all(abs(a - b) < 0.6 for a, b in zip(clip, GRAPH))


def is_label(r):
    return r.centred and r.size == 11 and r.face in (0, 1) and r.rect[2] == 190


# (layer, how it is painted, the drawing) -> the times it is there
seen = {}
# The same things in the order they are painted. A new one goes right above the one it followed.
order, last = [], None


def put(f_ix, layer, style, drawing):
    global last
    if drawing is None:
        return
    a, b = frames[f_ix].t, frames[f_ix + 1].t if f_ix + 1 < len(frames) else end
    thing = (layer, style, drawing)
    if thing not in seen:
        order.insert(order.index(last) + 1 if last else 0, thing)
    last = thing
    spans = seen.setdefault(thing, [])
    if spans and abs(spans[-1][1] - a) < 0.01:
        spans[-1] = (spans[-1][0], b)
    else:
        spans.append((a, b))


GRAPH_END = next(f.t for f in frames if not f.notes)

for i, f in enumerate(frames):
    live, last = f.t < GRAPH_END, None
    for q in f.quads:
        if live and in_graph(q.clip) and q.flags >> 8 & 255:
            continue
        rgb, a = q.ink(q.fill)
        over = "over" if q.over else "under"
        swatch = q.over and q.rect[3] <= 20 and 312 < q.rect[0] < 358
        paint = hexed(rgb) if swatch else role(rgb)
        if q.shadow[3] > 0:
            x, y, w, h = q.rect
            put(i, over, ("shadow", "#000000", round(q.shadow[3], 2)), box((x, y + q.shadow[1], w, h), (0, 0, 0, 0), q.radius))
        if q.border > 0:
            edge, ea = q.ink(q.edge)
            if a > 0:
                put(i, over, ("fill", paint, a), box(q.rect, q.clip, q.radius))
            put(i, over, ("stroke", hexed(edge) if swatch else role(edge), ea, round(q.border, 1)), box(q.rect, q.clip, q.radius, q.border / 2))
        elif a > 0:
            put(i, over, ("fill", paint, a), box(q.rect, q.clip, q.radius))
    if not live:
        for style in dict.fromkeys(l[1:] for l in f.lines):
            d = "".join("M" + " ".join(num(v) for v in l[0]) for l in f.lines if l[1:] == style)
            put(i, "under", ("stroke", role(style[0]), style[1], round(style[2], 2)), f'<path d="{d}"/>')
    for ic in f.icons:
        side = ICON_BOX.get(ic.name, 18)
        x, y, w, h = ic.rect
        scale = "" if abs(w - side) < 0.1 else f" scale({num(w / side, 3)})"
        spot = f'transform="translate({num(x)} {num(y)}){scale}"'
        if ic.name == "checkmark.square.fill":
            put(i, "words", ("fill", role(ic.rgb), 1.0), f'<path {spot} fill-rule="evenodd" d="{TICKED}"/>')
            continue
        d = f'<path {spot} d="{ICONS[ic.name]}"/>'
        put(i, "over words" if ic.over else "words", ("icon", role(ic.rgb, "icon"), 1.0, DOTTED.get(ic.name, 1.25)), d)
    for r in f.runs:
        if r.alpha == 0 or not r.text.strip() or (live and is_label(r)):
            continue
        if r.clip[2] > 1 and r.rect[1] > r.clip[1] + r.clip[3]:
            continue
        assert r.face == 4 or r.rect[3] <= 2.2 * r.size or is_label(r), f"wrapped text: {r.text}"
        x = r.rect[0] + (r.rect[2] / 2 if r.centred else 0)
        style = ("text", role(r.rgb, "words"), round(r.alpha, 2), r.size, r.face, r.centred)
        put(i, "over words" if r.over else "words", style, words(r, x, baseline(r)))

FACES = {0: "", 1: ' font-weight="500"', 2: ' font-weight="600"', 3: ' font-weight="700"', 4: ' class="m"', 16: ' font-style="italic"'}


def style_of(style):
    kind, paint, alpha = style[:3]
    fade = f'{"stroke" if kind in ("stroke", "icon") else "fill"}-opacity'
    dim, follow = "", ""
    if alpha < 1:
        ink = "scrim" if kind == "shadow" else paint
        # Each theme dims the window behind a list by its own amount.
        shades = [(t, through(ink, "ground", themes[name]["scrim"][3] if paint == "scrim" else alpha, name)) for t, name in looks]
        dim, follow = f' {fade}="{shades[0][1]}"', animate(fade, shades, "discrete")
    if kind in ("fill", "shadow"):
        attr, move = painted("fill", paint)
        return attr, move + follow, dim + (' filter="url(#s)"' if kind == "shadow" else "")
    if kind == "text":
        attr, move = painted("fill", paint)
        return attr, move, dim + f' font-size="{num(style[3])}"{FACES[style[4]]}' + (' text-anchor="middle"' if style[5] else "")
    attr, move = painted("stroke", paint)
    ends = ' stroke-linecap="round" stroke-linejoin="round"' if kind == "icon" else ""
    return attr, move + follow, dim + f' fill="none" stroke-width="{num(style[3], 2)}"{ends}'


def drawn(layer):
    """The layer's things, those painted alike and seen at the same times together."""
    out, groups = [], []
    for thing in order:
        (where, style, drawing), spans = thing, seen[thing]
        if where != layer:
            continue
        key = (style, tuple(spans))
        # Words never overlap, so their order is free. Shapes only join the group just before.
        near = groups if "words" in layer else groups[-1:]
        group = next((g for g in near if g[0] == key), None)
        if group:
            group[1].append(drawing)
        else:
            groups.append((key, [drawing]))
    for (style, spans), things in groups:
        attr, move, rest = style_of(style)
        hide, blink = shown(list(spans))
        out.append(f"<g{attr}{rest}{hide}>{blink}{move}{''.join(things)}</g>")
    return "".join(out)


# --- The graph: everything moves -----------------------------------------------------------------


def corners(times, paths):
    """The frames to keep so that straight lines between them stay within SLACK of `paths`."""
    keep, i = [0], 0
    while i < len(times) - 1:
        j = i + 1
        while j + 1 < len(times):
            k = np.arange(i + 1, j + 1)
            share = ((times[k] - times[i]) / (times[j + 1] - times[i]))[:, None]
            if np.abs(paths[i] + (paths[j + 1] - paths[i]) * share - paths[k]).max() > SLACK:
                break
            j += 1
        keep.append(j)
        i = j
    return keep


def trails(edges):
    """The edges as few long lines, so that most dots are written once."""
    left = {}
    for a, b in edges:
        left.setdefault(a, []).append(b)
        left.setdefault(b, []).append(a)
    out = []
    while any(left.values()):
        odd = [n for n, to in left.items() if len(to) % 2]
        n = odd[0] if odd else next(n for n, to in left.items() if to)
        trail = [n]
        while left[n]:
            to = left[n].pop()
            left[to].remove(n)
            trail.append(to)
            n = to
        out.append(trail)
    return out


acts = [f for f in frames if f.t < GRAPH_END]
times = np.array([f.t for f in acts])
places = np.array([[n[:2] for n in f.notes] for f in acts])
radii = np.array([[n[2] for n in f.notes] for f in acts])
count = places.shape[1]
kept = corners(times, np.concatenate([places.reshape(len(times), -1), radii * 1.5], axis=1))

on = []  # The note under the pointer in each frame: the app draws it in the accent colour.
for i, f in enumerate(acts):
    on.append(None)
    for q in (q for q in f.quads if in_graph(q.clip) and q.flags >> 8 & 255):
        far = np.hypot(*(places[i] - (q.rect[0] + q.rect[2] / 2, q.rect[1] + q.rect[3] / 2)).T)
        assert far.min() < 0.05, "a dot was drawn where no note is"
        if role(q.ink(q.fill)[0]) == "accent":
            on[-1] = int(far.argmin())


def pen(lines, i, end=""):
    """Lines through notes in frame i, each point written as a step from the last, which is shorter."""
    out, x, y = [], 0, 0
    for line in lines:
        out.append("m")
        for n in line:
            to = [round(float(v) * 10) for v in places[i][n]]
            for step in (to[0] - x, to[1] - y):
                out.append(("" if step < 0 or out[-1] == "m" else " ") + num(step / 10).replace("0.", ".", 1 if abs(step) < 10 else 0))
            x, y = to
        out.append(end)
    return "".join(out)


still = int(np.searchsorted(times, STILL_MS, "right")) - 1
hovers = []  # (from, to, note), while the pointer rests on a note
for i, n in enumerate(on):
    if n is None:
        continue
    until = times[i + 1] if i + 1 < len(times) else GRAPH_END
    if hovers and hovers[-1][2] == n and hovers[-1][1] == times[i]:
        hovers[-1] = (hovers[-1][0], until, n)
    else:
        hovers.append((times[i], until, n))


def during(a, b):
    """The frames to keep from a to b, with both ends."""
    first, last = int(np.searchsorted(times, a)), int(np.searchsorted(times, b, "left")) - 1
    return sorted({first, last, *(k for k in kept if first <= k <= last)})


def steps(value_off, value_on, spans):
    points = [(0, value_off)]
    for a, b in spans:
        points += [(a, value_on), (b, value_off)]
    return points


def drawn_graph():
    out = []
    width = np.array([f.lines[0][3] for f in acts])
    attr, move = painted("stroke", "soft")
    faint = steps(through("soft", "ground", 0.32), through("soft", "ground", 0.1), [(a, b) for a, b, _ in hovers])
    routes = trails(edges)
    out.append(
        f'<g fill="none" stroke-linejoin="round"{attr}><path stroke-opacity="{value_at(faint, STILL_MS)}" stroke-width="{num(float(np.median(width)), 2)}" d="{pen(routes, still)}">'
        f'{animate("stroke-opacity", faint, "discrete")}{animate("d", [(times[k], pen(routes, k)) for k in kept])}</path></g>'
    )
    attr, _ = painted("stroke", "accent")
    for a, b, n in hovers:
        near, ks = trails([e for e in edges if n in e]), during(a, b)
        hide, blink = shown([(a, b)])
        first = still if a <= STILL_MS < b else ks[0]
        out.append(f'<path fill="none"{attr} stroke-opacity="{through("accent", "ground", 0.85)}" stroke-width="{num(float(np.median(width)), 2)}"{hide} d="{pen(near, first)}">{blink}{animate("d", [(times[k], pen(near, k)) for k in ks])}</path>')
    # Dots of one size that light up together share a group.
    groups = {}
    for n in range(count):
        lit = tuple(n == h or (n, h) in edges or (h, n) in edges for _, _, h in hovers)
        groups.setdefault((round(float(radii[-1][n]), 2), lit), []).append(n)
    attr, _ = painted("stroke", "node")
    out.append(f'<g fill="none" stroke-linecap="round"{attr}>')
    for (_, lit), members in groups.items():
        size = [(times[k], num(2 * radii[k][members[0]], 1)) for k in kept]
        dim = steps("1", through("node", "ground", 0.16), [(a, b) for (a, b, _), l in zip(hovers, lit) if not l])
        glow = "" if len(dim) == 1 else animate("stroke-opacity", dim, "discrete")
        out.append(f'<g stroke-width="{num(2 * radii[still][members[0]], 1)}" stroke-opacity="{value_at(dim, STILL_MS)}">{glow}{animate("stroke-width", size)}')
        members.sort(key=lambda n: places[still][n][0])
        spots = lambda k: pen([[n] for n in members], k, "h0")
        out.append(f'<path d="{spots(still)}">{animate("d", [(times[k], spots(k)) for k in kept])}</path>')
        out.append("</g>")
    out.append("</g>")
    attr, _ = painted("fill", "accent")
    for a, b, n in hovers:
        ks = during(a, b)
        i = still if a <= STILL_MS < b else ks[0]
        hide, blink = shown([(a, b)])
        path = animate("transform", [(times[k], f"{num(places[k][n][0])} {num(places[k][n][1])}") for k in ks], tag="animateTransform", extra=SLIDE)
        out.append(f'<g{attr}{hide}>{blink}<circle r="{num(radii[ks[0]][n] + 1.5, 1)}" transform="translate({num(places[i][n][0])} {num(places[i][n][1])})">{path}</circle></g>')
        # The names of the notes it is linked with.
        for r in (r for r in acts[ks[len(ks) // 2]].runs if is_label(r)):
            track = []
            for k in ks:
                now = next(q for q in acts[k].runs if is_label(q) and q.text == r.text)
                track.append((times[k], (now.rect[0] + 95, baseline(now))))
            x, y = next((p for t, p in track if t >= STILL_MS), track[0][1]) if a <= STILL_MS < b else track[0][1]
            ink, _ = painted("fill", role(r.rgb))
            path = animate("transform", [(t, f"{num(p[0])} {num(p[1])}") for t, p in track], tag="animateTransform", extra=SLIDE)
            out.append(f'<g font-size="11" text-anchor="middle"{ink}{FACES[r.face]}{hide}>{blink}<text transform="translate({num(x)} {num(y)})">{path}{escape(r.text)}</text></g>')
    return "".join(out)


# --- The pointer, and the keys being pressed -------------------------------------------------------


def drawn_pointer():
    path = np.array([f.pointer for f in acts])
    ks = corners(times, path)
    start = next(i for i in range(len(path)) if (path[i] != path[0]).any())
    points = [(times[k], f"{num(path[k][0])} {num(path[k][1])}") for k in ks]
    fade = [(0, "0"), (times[start] - 250, "0"), (times[start], "1"), (GRAPH_END + 900, "1"), (GRAPH_END + 1150, "0")]
    x, y = path[still]
    return (
        f'<g transform="translate({num(x)} {num(y)})">{animate("transform", points, tag="animateTransform", extra=SLIDE)}'
        f'<path d="M0 0v16.500l3.900-3.600 2.500 5.800 2.900-1.200-2.500-5.700h5.300z" fill="#fff" stroke="#111" stroke-width="1.100" stroke-linejoin="round">{animate("opacity", fade)}</path></g>'
    )


def drawn_keys():
    out, x, y = [], 120, HEIGHT - 58
    for (t, what), (after, _) in zip(keys, [*keys[1:], (end, "")]):
        chord, _, name = what.partition(" ")
        gone = min(t + 1600, after)  # One label at a time.
        fade = [(t, "1")] if t == 0 else [(0, "0"), (t - 1, "0"), (t + 90, "1")]
        fade += [(gone - 300, "1"), (gone, "0")]
        cap = 17 * len(chord) + 18
        wide = cap + 9 * len(name) + 24
        left = x - wide / 2
        out.append(
            f'<g opacity="0">{animate("opacity", fade)}'
            f'<rect x="{num(left)}" y="{y}" width="{num(wide)}" height="40" rx="11" fill="#000" fill-opacity=".62"/>'
            f'<rect x="{num(left + 6)}" y="{y + 6}" width="{cap}" height="28" rx="7" fill="#e4e2e0"/>'
            f'<text x="{num(left + 6 + cap / 2)}" y="{y + 26}" text-anchor="middle" font-size="16" font-weight="600" fill="#161618">{chord}</text>'
            f'<text x="{num(left + cap + 16)}" y="{y + 25.5}" font-size="15" font-weight="500" fill="#e4e2e0">{name}</text></g>'
        )
    return "".join(out)


hide, blink = shown([(0.0, GRAPH_END)])
lights = "".join(f'<circle cx="{20 + 20 * i}" cy="18" r="6" fill="{c}"/>' for i, c in enumerate(("#ff5f57", "#febc2e", "#28c840")))
print(
    f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}">'
    "<title>Hematite</title>"
    "<style>text{font-family:-apple-system,BlinkMacSystemFont,'SF Pro Text',Inter,'Segoe UI',Roboto,'Helvetica Neue',sans-serif;white-space:pre}"
    ".m text{font-family:'SF Mono',SFMono-Regular,ui-monospace,Menlo,Consolas,monospace}</style>"
    '<filter id="s" x="-30%" width="160%" y="-30%" height="160%"><feGaussianBlur stdDeviation="15"/></filter>'
    f'<clipPath id="w"><rect width="{WIDTH}" height="{HEIGHT}" rx="12"/></clipPath>'
    f'<clipPath id="g"><rect x="{GRAPH[0]:g}" y="{GRAPH[1]:g}" width="{GRAPH[2]:g}" height="{GRAPH[3]:g}"/></clipPath>'
    f'<g clip-path="url(#w)">{drawn("under")}'
    f'<g clip-path="url(#g)"{hide}>{blink}{drawn_graph()}</g>'
    f'{drawn("words")}{drawn("over")}{drawn("over words")}{lights}{drawn_keys()}{drawn_pointer()}</g>'
    f'<rect x=".5" y=".5" width="{WIDTH - 1}" height="{HEIGHT - 1}" rx="11.500" fill="none" stroke="#888" stroke-opacity=".35"/>'
    "</svg>"
)
print(f"{len(frames)} frames, {len(kept)} kept of {len(acts)} for the graph, {count} notes, {len(edges)} links, {end / 1000:.1f} s", file=sys.stderr)
