"""The drafted SVG drawings of the BLUEPRINT option (loaded by theme.py, never published).

Pure geometry. All lettering and all balloons are HTML laid over the drawing by theme.py, so text never scales with the SVG.

Drafting discipline (keep it when you add a drawing)
    line weights   w3  cut material and ground lines (2.4)
                   w2  visible object lines (1.5)
                   w1  hatch, ribs, seams, hidden lines, leaders (0.8)
    line types     solid; `hid` hidden (short dashes); `pha` alternate position (long-short-short)
    colour         every stroke is currentColor = the sheet's line colour.
                   class `red` = red pencil, problems only.  class `call` = callout layer (marker yellow).
                   a part group `p pK` turns marker yellow while the stage carries data-active="K".
    draw-in        `ink`  the stroke is drawn (pathLength=1, dash offset);  `fade`  it fades in.
                   style --i is the delay in ms, --t the duration in ms. style.css runs them once the stage is live.
    hatch          45 degrees, 9 units apart, phase-locked to the drawing origin so separate areas line up.
"""
import math
import random


def n(v):
    s = '%.1f' % v
    if s.endswith('.0'):
        s = s[:-2]
    return '0' if s == '-0' else s


def P(d, cls='w2 ink', i=0, t=None):
    """One stroke. `ink` strokes get pathLength=1 so that the draw-in works at any size."""
    st = '--i:%d' % i + (';--t:%d' % t if t else '')
    return '<path class="%s" d="%s"%s style="%s"/>' % (cls, d, ' pathLength="1"' if 'ink' in cls.split() else '', st)


def G(cls, *parts):
    return '<g class="%s">%s</g>' % (cls, ''.join(parts))


def circ(cx, cy, r):
    return 'M%s %sa%s %s 0 1 0 %s 0a%s %s 0 1 0 %s 0' % (n(cx - r), n(cy), n(r), n(r), n(2 * r), n(r), n(r), n(-2 * r))


def arrowhead(x, y, deg, length=8.5, half=2.7):
    """A slender filled drafting arrowhead with its tip at (x, y), pointing along `deg` (0 = right, 90 = down)."""
    a = math.radians(deg)
    bx, by = x - length * math.cos(a), y - length * math.sin(a)
    px, py = -math.sin(a) * half, math.cos(a) * half
    return 'M%s %sL%s %sL%s %sZ' % (n(x), n(y), n(bx + px), n(by + py), n(bx - px), n(by - py))


def ground_ticks(x1, x2, y, gap=30):
    """The earth symbol under a ground line: groups of three short 45 degree strokes."""
    d, x = '', x1
    while x + 22 <= x2:
        for k in range(3):
            d += 'M%s %sl-7 8' % (n(x + 9 + 6 * k), n(y + 3.5))
        x += gap
    return d


def hatch(x0, x1, ya, yb, s=9):
    """45 degree section hatch inside the rectangle x0..x1, ya..yb. Lines rise to the right. Phase-locked to the origin."""
    w = x1 - x0
    d = ''
    k = math.ceil((ya + x0) / s)
    while k * s - x0 <= yb + w:
        c = k * s - x0                      # y of the line at the left edge
        t0, t1 = max(0, c - yb), min(w, c - ya)
        if t1 - t0 > 2:
            d += 'M%s %sL%s %s' % (n(x0 + t0), n(c - t0), n(x0 + t1), n(c - t1))
        k += 1
    return d


def stipple(x0, x1, y0, y1, count, seed):
    """Concrete: small dots and a few open triangles."""
    rnd = random.Random(seed)
    d = ''
    for k in range(count):
        x, y = x0 + 3 + rnd.random() * (x1 - x0 - 6), y0 + 3 + rnd.random() * (y1 - y0 - 6)
        if k % 5 == 4:
            d += 'M%s %sl2.6 -4.4l2.6 4.4z' % (n(x - 2.6), n(y + 2))
        else:
            d += 'M%s %sh.9' % (n(x), n(y))
    return d


def smooth(pts):
    """A soft hand line through the points (quadratic mid-point smoothing)."""
    d = 'M%s %s' % (n(pts[0][0]), n(pts[0][1]))
    for i in range(1, len(pts) - 1):
        mx, my = (pts[i][0] + pts[i + 1][0]) / 2, (pts[i][1] + pts[i + 1][1]) / 2
        d += 'Q%s %s %s %s' % (n(pts[i][0]), n(pts[i][1]), n(mx), n(my))
    d += 'L%s %s' % (n(pts[-1][0]), n(pts[-1][1]))
    return d


def cloud(cx, cy, r, bumps=11):
    """A revision cloud: the draughtsman's way of saying 'look here'."""
    d = ''
    chord = 2 * r * math.sin(math.pi / bumps)
    rr = chord * 0.62
    for k in range(bumps + 1):
        a = 2 * math.pi * k / bumps - math.pi / 2
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        d += ('M%s %s' % (n(x), n(y))) if k == 0 else ('A%s %s 0 0 1 %s %s' % (n(rr), n(rr), n(x), n(y)))
    return d


# ------------------------------------------------------------------------------------------------ parts of the system
def dryer(x0, x1, top, floor, py, r, i0=250):
    """Side elevation of the dryer: front (door) at the left, exhaust port low at the back. Hidden lines: drum and blower."""
    b = floor - 10
    w = x1 - x0
    o = []
    o.append(P('M%s %sH%sQ%s %s %s %sV%sQ%s %s %s %sH%sQ%s %s %s %sV%sQ%s %s %s %sZ' % (
        n(x0 + 5), n(top), n(x1 - 5), n(x1), n(top), n(x1), n(top + 5), n(b - 5), n(x1), n(b), n(x1 - 5), n(b),
        n(x0 + 5), n(x0), n(b), n(x0), n(b - 5), n(top + 5), n(x0), n(top), n(x0 + 5), n(top)), 'w2 ink', i0, 800))
    o.append(P('M%s %sH%s' % (n(x0), n(top + 17), n(x1)), 'w1 ink', i0 + 500, 300))                       # top panel seam
    o.append(P('M%s %sh-5v8h5' % (n(x0), n(top + 5)), 'w1 ink', i0 + 600, 200))                            # control knob
    dt, db = top + 34, b - 24
    o.append(P('M%s %sh-4q-4 0 -4 4V%sq0 4 4 4h4' % (n(x0), n(dt), n(db - 4)), 'w2 ink', i0 + 350, 500))   # door, seen from the side
    dm = (dt + db) / 2
    o.append(P('M%s %sh-3v18h3' % (n(x0 - 8), n(dm - 9)), 'w1 ink', i0 + 700, 200))                        # door handle
    o.append(P('M%s %sv10h14v-10M%s %sv10h14v-10' % (n(x0 + 12), n(b), n(x1 - 26), n(b)), 'w2 ink', i0 + 450, 300))   # feet
    dcx, dcy, dr = x0 + w / 2 - 3, (top + 17 + b) / 2 - 6, w * 0.36
    o.append(P(circ(dcx, dcy, dr), 'w1 hid fade', i0 + 900))                                               # drum
    bx = x1 - w * 0.27
    o.append(P(circ(bx, py, r + 4) + 'M%s %sH%sM%s %sH%s' % (n(bx + 4), n(py - r), n(x1), n(bx + 4), n(py + r), n(x1)), 'w1 hid fade', i0 + 1000))   # blower and outlet
    o.append(P('M%s %sh10M%s %sh10' % (n(x1), n(py - r), n(x1), n(py + r)), 'w2 ink', i0 + 550, 200))       # exhaust port
    o.append(P('M%s %sV%s' % (n(x1 + 10), n(py - r - 1.5), n(py + r + 1.5)), 'w1 ink', i0 + 700, 150))
    return ''.join(o), (dcx, dcy)


def hose(px, py, l1, rb, y_end, r, seed=5, i0=600):
    """Flexible transition hose: out of the port, a quarter turn, straight up. It is crushed in the turn.
    Returns (svg, centre of the crush)."""
    step = 1.6
    pts = []
    k = 0
    while k * step < l1:
        pts.append((px + k * step, py, 1.0, 0.0))
        k += 1
    cx, cy = px + l1, py - rb
    m = max(6, int(math.pi / 2 * rb / step))
    for j in range(m + 1):
        a = math.pi / 2 * (1 - j / m)
        pts.append((cx + rb * math.cos(a), cy + rb * math.sin(a), math.sin(a), -math.cos(a)))
    x, y = cx + rb, cy
    while y - step > y_end:
        y -= step
        pts.append((x, y, 0.0, -1.0))
    pts.append((x, y_end, 0.0, -1.0))
    s, ss = 0.0, [0.0]
    for i in range(1, len(pts)):
        s += math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        ss.append(s)
    s0 = l1 + math.pi / 2 * rb * 0.56
    sig = rb * 0.62
    rnd = random.Random(seed)
    outer, inner, ribs = [], [], ''
    for i, (x, y, tx, ty) in enumerate(pts):
        g = math.exp(-((ss[i] - s0) / sig) ** 2)
        nx, ny = -ty, tx                                    # points to the outside of the turn
        ro, ri = r - 0.16 * r * g, r - 0.86 * r * g         # the inside of the turn collapses
        ox, oy, ix, iy = x + nx * ro, y + ny * ro, x - nx * ri, y - ny * ri
        outer.append((ox, oy))
        inner.append((ix, iy))
        if i % 3 == 1:
            j1, j2 = (rnd.random() - 0.5) * 9 * g, (rnd.random() - 0.5) * 9 * g
            ribs += 'M%s %sL%s %s' % (n(ox + tx * j1), n(oy + ty * j1), n(ix + tx * j2), n(iy + ty * j2))
    line = lambda a: 'M' + 'L'.join('%s %s' % (n(q[0]), n(q[1])) for q in a)
    kx, ky = pts[min(range(len(pts)), key=lambda i: abs(ss[i] - s0))][:2]
    svg = P(line(outer), 'w2 ink', i0, 700) + P(line(inner), 'w2 ink', i0 + 60, 700) + P(ribs, 'w1 ink', i0 + 350, 900)
    return svg, (kx, ky)


def clamp_band(x, y, r, i0):
    """Band clamp where the hose meets the rigid duct (duct axis vertical at x)."""
    return P('M%s %sh%sv7h%sz' % (n(x - r - 2.5), n(y), n(2 * r + 5), n(-2 * r - 5)), 'w2 ink', i0, 250) + \
        P('M%s %sh5v4h-5' % (n(x + r + 2.5), n(y + 1.5)), 'w1 ink', i0 + 150, 150)


def elbow(ex, ey, rc, r, i0=800):
    """Rigid 90 degree elbow, from vertical (below, left) to horizontal (right). Centre of curvature (ex, ey). Gore seams."""
    ro, ri = rc + r, rc - r
    d = 'M%s %sA%s %s 0 0 1 %s %sM%s %sA%s %s 0 0 1 %s %s' % (n(ex - ro), n(ey), n(ro), n(ro), n(ex), n(ey - ro), n(ex - ri), n(ey), n(ri), n(ri), n(ex), n(ey - ri))
    seams = ''
    for deg in (180, 202.5, 225, 247.5, 270):
        a = math.radians(deg)
        seams += 'M%s %sL%s %s' % (n(ex + ri * math.cos(a)), n(ey + ri * math.sin(a)), n(ex + ro * math.cos(a)), n(ey + ro * math.sin(a)))
    return P(d, 'w2 ink', i0, 400) + P(seams, 'w1 ink', i0 + 300, 300)


def lint(x1, x2, yt, yb, seed, i0=1500):
    """Lint lying in the duct, in red pencil: a ragged bed on the bottom with two mounds, wisps hanging from the top."""
    rnd = random.Random(seed)
    dia = yb - yt
    m1, m2 = x1 + (x2 - x1) * 0.3, x1 + (x2 - x1) * 0.74
    bed = [(x1, yb)]
    x = x1 + 5
    while x < x2 - 5:
        h = 1.6 + rnd.random() * 3.2 + dia * 0.34 * math.exp(-((x - m1) / 26) ** 2) + dia * 0.46 * math.exp(-((x - m2) / 20) ** 2)
        bed.append((x, yb - h))
        x += 5 + rnd.random() * 5
    bed.append((x2, yb))
    top = [(x1 + 30, yt)]
    x = x1 + 36
    while x < x2 - 40:
        top.append((x, yt + 1.2 + rnd.random() * 3.4 + dia * 0.2 * math.exp(-((x - m2) / 24) ** 2)))
        x += 6 + rnd.random() * 6
    top.append((x2 - 30, yt))
    return '<path class="red soft fade" d="%sZ" style="--i:%d"/>' % (smooth(bed), i0 + 250) + \
        P(smooth(bed), 'red w2 ink', i0, 500) + P(smooth(top), 'red w1 ink', i0 + 200, 400)


def hood_small(x, yc, r, k=1.0, i0=1100):
    """The wall hood at the scale of the section. x = outside face of the wall."""
    f = lambda v: n(v * k)
    return P('M%s %sh%sv%sh-%sz' % (n(x), n(yc - 22 * k), f(3), f(44), f(3)), 'w2 ink', i0, 250) + \
        P('M%s %sL%s %sV%sL%s %sH%sZ' % (n(x + 3 * k), n(yc - 21 * k), n(x + 38 * k), n(yc - 13 * k), n(yc + 7 * k), n(x + 22 * k), n(yc + 23 * k), n(x + 3 * k)), 'w2 ink', i0 + 80, 450) + \
        P('M%s %sL%s %s' % (n(x + 9 * k), n(yc - 12 * k), n(x + 29 * k), n(yc + 11 * k)), 'w2 ink', i0 + 350, 200)


def meter(cx, cy, k=1.0, i0=1200):
    """A vane anemometer held in the exhaust: vane head on top, handle with a display below. No reading is shown."""
    r = 14 * k
    o = P(circ(cx, cy, r), 'w2 ink', i0, 350) + P(circ(cx, cy, 10.5 * k), 'w1 ink', i0 + 150, 300)
    v = ''
    for deg in (-90, 30, 150):
        a = math.radians(deg)
        v += 'M%s %sL%s %s' % (n(cx + 2.4 * k * math.cos(a)), n(cy + 2.4 * k * math.sin(a)), n(cx + 10.5 * k * math.cos(a)), n(cy + 10.5 * k * math.sin(a)))
    o += P(v + circ(cx, cy, 2.4 * k), 'w1 ink', i0 + 300, 250)
    o += P('M%s %sv%sM%s %sv%s' % (n(cx - 3 * k), n(cy + r), n(6 * k), n(cx + 3 * k), n(cy + r), n(6 * k)), 'w1 ink', i0 + 350, 150)
    bw, bh, by = 8.5 * k, 42 * k, cy + r + 6 * k
    o += P('M%s %sh%sq3 0 3 3v%sq0 3 -3 3h-%sq-3 0 -3 -3v-%sq0 -3 3 -3z' % (n(cx - bw + 3), n(by), n(2 * bw - 6), n(bh - 6), n(2 * bw - 6), n(bh - 6)), 'w2 ink', i0 + 400, 400)
    o += P('M%s %sh%sv%sh-%sz' % (n(cx - 5.5 * k), n(by + 5 * k), n(11 * k), n(9 * k), n(11 * k)), 'w1 ink', i0 + 600, 200)
    o += P(circ(cx - 3 * k, by + 22 * k, 1.4 * k) + circ(cx + 3 * k, by + 22 * k, 1.4 * k), 'w1 ink', i0 + 700, 150)
    return o


def leader(x1, y1, x2, y2, i0=1900):
    """Leader from the part (dot at x1, y1) to the balloon centre (x2, y2). The HTML balloon sits on its end."""
    return P('M%s %sL%s %s' % (n(x1), n(y1), n(x2), n(y2)), 'w1 ink', i0, 260) + '<path class="solid fade" d="%s" style="--i:%d"/>' % (circ(x1, y1, 2.3), i0)


def chevrons(count):
    """The travelling airflow marks. script.js places them along the .flow path."""
    return ''.join('<path class="chev" d="M-3.6 -3.4L0 0L-3.6 3.4"/>' for _ in range(count))


# ------------------------------------------------------------------------------------------------ detail A: the wall hood
def detail(cx, cy, R, uid, i0=1400):
    """Enlarged detail at the wall hood, drawn at R = 122 and scaled. Returns (svg, anchors in outer coordinates)."""
    k = R / 122.0
    o = ['<g transform="translate(%s %s) scale(%.4f)" style="--sk:%.4f">' % (n(cx), n(cy), k, 1 / k)]
    o.append('<clipPath id="%s-clip"><circle r="121.2"/></clipPath><g clip-path="url(#%s-clip)">' % (uid, uid))
    wf = -46                                                                       # outside face of the wall
    o.append(P(hatch(-126, wf, -126, -38, 10) + hatch(-126, wf, 38, 126, 10), 'w1 ink', i0 + 350, 800))
    o.append(P('M%d -126V-38M%d 38V126' % (wf, wf), 'w3 ink', i0 + 100, 350))
    o.append(P('M-126 -38H%dM-126 38H%d' % (wf, wf), 'w1 ink', i0 + 250, 250))     # sleeve through the wall
    o.append(G('p p1', P('M-126 -34H-28M-126 34H-28', 'w2 ink', i0 + 150, 350), P('M-28 -34V34', 'w1 ink', i0 + 450, 150)))
    # hood: flange on the wall, side cheek, damper flap (open; closed position in phantom lines)
    o.append(G('p p3',
               P('M-46 -58h6v116h-6', 'w2 ink', i0 + 300, 300),
               P('M-40 -56L46 -36V8L8 50H-40Z', 'w2 ink', i0 + 380, 600),
               P('M-35 -50.2L42 -32.4', 'w1 ink', i0 + 800, 200),
               P('M-24 -34L24 28', 'w3 ink', i0 + 700, 250),
               P(circ(-24, -34, 2.6), 'w1 ink', i0 + 850, 120),
               P('M-24 -34V44', 'w1 pha fade', i0 + 950),
               P('M-24 44A78 78 0 0 0 20.5 30.6', 'w1 hid fade', i0 + 950),
               '<path class="solid fade" d="%s" style="--i:%d"/>' % (arrowhead(24, 28.4, -38, 7, 2.3), i0 + 950)))
    # pest guard: a wire cage, cut by the section. Wires across the cut show as small circles.
    dots = ''.join(circ(68, y, 2.2) for y in range(-58, 60, 14)) + ''.join(circ(x, -72, 2.2) + circ(x, 68, 2.2) for x in range(-32, 60, 14))
    o.append(G('p p6',
               P('M-46 -72H68V68H-46', 'w2 ink', i0 + 600, 600),
               P(dots, 'w1 ink', i0 + 1000, 500),
               P('M-46 -72v-13h5v13M-46 68v13h5v-13', 'w1 ink', i0 + 900, 250)))
    # nest, red pencil
    twigs = ('M-68 32Q-36 -8 -2 32', 'M-60 32Q-36 4 -10 32', 'M-52 32Q-34 15 -18 32', 'M-66 24L-40 11', 'M-52 5L-22 17', 'M-31 1L-8 22',
             'M-59 15L-33 29', 'M-45 28L-13 9', 'M-25 29L3 19', 'M-71 19L-55 31', 'M-13 7L-3 -5', 'M-45 1L-52 -10', 'M-28 -2L-20 -13')
    o.append(G('p p5 red', *[P(t, 'w2 ink', i0 + 1150 + 35 * j, 160) for j, t in enumerate(twigs)]))
    o.append('<path class="flow" d="M-124 -3H-36C-6 -3 8 16 20 38L46 88"/><g class="chevs">%s</g>' % chevrons(4))
    o.append('</g>')
    o.append(P(circ(0, 0, 122), 'w2 ink', i0, 700))
    # hit areas (later = on top)
    o.append('<path class="hit" data-key="3" d="M-46 -58L46 -38V10L8 52H-46Z"/>')
    o.append('<path class="hit" data-key="5" d="M-74 34Q-36 -22 4 34Z"/>')
    o.append('<path class="hit ring" data-key="6" d="M-46 -72H68V68H-46"/>')
    o.append('</g>')
    at = lambda x, y: (cx + x * k, cy + y * k)
    return ''.join(o), {'hood': at(16, -43), 'cage': at(68, 5), 'nest': at(-9, 21), 'rim': at(-86.3, 86.3)}


# ------------------------------------------------------------------------------------------------ the two compositions
WIDE = dict(vb=(520, 40, 824, 680), floor=676, floor_from=-1400, floor_hatch=(548, 1040), grade=600, grade_to=2800, grade_hatch=1340,
            wall=(1060, 1096), wall_top=366, wall_bot=700, sub=382, ceil=404, ceil_from=540, joists=(600, 720, 840, 960),
            yc=436, r=14, dryer=(566, 706, 494), py=644, l1=12, rb=24, rc=30, seams=(884, 978), hangers=(838, 1012),
            lint=(806, 1052), meter=(1192, 452), k=1.0,
            callout=(1118, 438, 40), detail=(1104, 178, 122), link=True,
            keys={1: (944, 524), 2: (842, 598), 3: (1262, 86), 4: (1284, 524), 5: (1262, 284), 6: (1296, 180)},
            labels=[('Dryer', None, None, 'c'), ('Inside', 972, 658, 'l'), ('Outside', 1338, 584, 'r'),
                    ('Detail A / at the wall hood', 972, 292, 'r'), ('Section, dryer to outside wall, not to scale', 566, 703, 'l')],
            marks=[('A', 1146.3, 466.3), ('A', None, None)])

TALL = dict(vb=(0, 0, 360, 462), floor=240, floor_from=-600, floor_hatch=(6, 250), grade=188, grade_to=1000, grade_hatch=356,
            wall=(262, 286), wall_top=5, wall_bot=252, sub=14, ceil=30, ceil_from=6, joists=(52, 122, 192),
            yc=56, r=11, dryer=(16, 116, 112), py=214, l1=8, rb=19, rc=24, seams=(222,), hangers=(196,),
            lint=(182, 256), meter=(340, 68), k=0.78,
            callout=(303, 56, 30), detail=(110, 354, 100), link=False,
            keys={1: (214, 118), 2: (206, 190), 3: (262, 272), 4: (334, 150), 5: (262, 430), 6: (322, 350)},
            labels=[('Dryer', None, None, 'c'), ('Detail A', 284, 430, 'l')],
            marks=[('A', 324.2, 77.2), ('A', None, None)])


def system(L, uid):
    """The section through the vent line with detail A. Returns (svg, info): info has the view box, balloon and label positions."""
    vb = L['vb']
    fl, gr, yc, r, k = L['floor'], L['grade'], L['yc'], L['r'], L['k']
    wx0, wx1 = L['wall']
    x0, x1, dtop = L['dryer']
    py = L['py']
    o = []
    # --- building: floor, grade, the outside wall on its footing, joists
    o.append(P('M%s %sH%s' % (n(wx0), n(fl), n(L['floor_from'])), 'w3 ink', 0, 700))
    o.append(P(ground_ticks(L['floor_hatch'][0], L['floor_hatch'][1], fl), 'w1 ink', 600, 600))
    o.append(P('M%s %sH%s' % (n(wx1), n(gr), n(L['grade_to'])), 'w3 ink', 150, 600))
    o.append(P(ground_ticks(wx1 + 6, L['grade_hatch'], gr), 'w1 ink', 700, 500))
    o1, o2 = yc - r - 3, yc + r + 3
    top, bot = L['wall_top'], L['wall_bot']
    o.append(P('M%s %sV%sM%s %sV%sM%s %sV%sM%s %sV%s' % (n(wx0), n(top), n(o1), n(wx0), n(o2), n(bot), n(wx1), n(top), n(o1), n(wx1), n(o2), n(bot)), 'w3 ink', 80, 650))
    o.append(P('M%s %sH%sM%s %sH%s' % (n(wx0), n(o1), n(wx1), n(wx0), n(o2), n(wx1)), 'w1 ink', 750, 250))
    xm = (wx0 + wx1) / 2
    o.append(P('M%s %sH%sL%s %sL%s %sL%s %sH%s' % (n(wx0 - 7), n(top), n(xm - 6), n(xm - 2.5), n(top - 6), n(xm + 2.5), n(top + 6), n(xm + 6), n(top), n(wx1 + 7)), 'w1 ink', 700, 300))
    o.append(P(hatch(wx0, wx1, top + 1, o1) + hatch(wx0, wx1, o2, bot), 'w1 ink', 900, 900))
    fx0, fx1, fh = wx0 - 16 * k, wx1 + 16 * k, 16 * k
    o.append(P('M%s %sH%sV%sH%sZ' % (n(fx0), n(bot), n(fx1), n(bot + fh), n(fx0)), 'w3 ink', 300, 500))
    o.append(P(stipple(fx0, fx1, bot, bot + fh, int(22 * k), 3), 'w2 ink', 1000, 400))
    sub, ce, cx0 = L['sub'], L['ceil'], L['ceil_from']
    o.append(P('M%s %sH%sM%s %sH%s' % (n(wx0), n(sub), n(cx0), n(wx0), n(ce), n(cx0)), 'w2 ink', 120, 650))
    ym = (sub + ce) / 2
    o.append(P('M%s %sV%sL%s %sL%s %sL%s %sV%s' % (n(cx0), n(sub - 8), n(ym - 5), n(cx0 - 5), n(ym - 2), n(cx0 + 5), n(ym + 2), n(cx0), n(ym + 5), n(ce + 8)), 'w1 ink', 760, 250))
    jw = 10 * (0.8 if k < 1 else 1)
    jo, jx_ = '', ''
    for jx in list(L['joists']) + [wx0 - jw - 3]:
        jo += 'M%s %sV%sM%s %sV%s' % (n(jx), n(sub), n(ce), n(jx + jw), n(sub), n(ce))
        jx_ += 'M%s %sL%s %sM%s %sL%s %s' % (n(jx), n(sub), n(jx + jw), n(ce), n(jx + jw), n(sub), n(jx), n(ce))
    o.append(P(jo, 'w2 ink', 600, 500) + P(jx_, 'w1 ink', 950, 500))
    # --- the dryer
    dsvg, (dcx, dcy) = dryer(x0, x1, dtop, fl, py, r)
    o.append(dsvg)
    # --- transition hose (2), crushed, inside a revision cloud
    px = x1 + 10
    ex = px + L['l1'] + L['rb'] + L['rc']                 # centre of curvature of the elbow
    ey = yc + L['rc']
    riser = px + L['l1'] + L['rb']
    hsvg, (kx, ky) = hose(px, py, L['l1'], L['rb'], ey + 8, r)
    cr = (r + L['rb']) * 0.82
    ccx, ccy = kx + 1, ky + 1
    o.append(G('p p2', hsvg, clamp_band(riser, ey, r, 1150)))
    o.append(G('red', P(cloud(ccx, ccy, cr), 'w2 ink', 1500, 500)))
    # --- rigid duct (1): elbow, the run under the joists, through the wall
    end = wx1 + 9 * k
    run = P('M%s %sH%sM%s %sH%s' % (n(ex), n(yc - r), n(end), n(ex), n(yc + r), n(end)), 'w2 ink', 900, 700)
    sm = ''.join('M%s %sV%sM%s %sV%s' % (n(sx), n(yc - r - 1.5), n(yc + r + 1.5), n(sx + 4), n(yc - r - 1.5), n(yc + r + 1.5)) for sx in L['seams'])
    hg = ''.join('M%s %sV%sM%s %sV%sM%s %sV%s' % (n(hx), n(ce), n(yc - r - 1.5), n(hx - 3), n(yc - r - 1.5), n(yc + r + 1.5), n(hx + 3), n(yc - r - 1.5), n(yc + r + 1.5)) for hx in L['hangers'])
    o.append(G('p p1', elbow(ex, ey, L['rc'], r), run, P(sm, 'w1 ink', 1300, 300), P('M%s %sV%s' % (n(end), n(yc - r), n(yc + r)), 'w1 ink', 1350, 120)))
    o.append(P(hg, 'w1 ink', 1250, 350))
    o.append(lint(L['lint'][0], L['lint'][1], yc - r, yc + r, 11))
    # --- hood at the scale of the section (3), inside the callout circle
    o.append(G('p p3', hood_small(wx1, yc, r, k)))
    # --- airflow meter in the exhaust (4)
    mx, my = L['meter']
    a0 = wx1 + 44 * k
    arrows = 'M%s %sH%s' % (n(a0), n(my), n(mx - 14 * k - 10))
    heads = arrowhead(mx - 14 * k - 3, my, 0)
    if L['link']:
        arrows += 'M%s %sH%s' % (n(mx + 14 * k + 6), n(my), n(mx + 14 * k + 34))
        heads += arrowhead(mx + 14 * k + 41, my, 0)
    o.append(G('p p4', meter(mx, my, k), P(arrows, 'w1 ink', 1500, 250), '<path class="solid fade" d="%s" style="--i:1650"/>' % heads))
    # --- callout circle at the hood, detail A
    ccx2, ccy2, ccr = L['callout']
    o.append(P(circ(ccx2, ccy2, ccr), 'w1 pha fade', 1300))
    dx, dy, dR = L['detail']
    dsvg2, an = detail(dx, dy, dR, uid)
    if L['link']:
        a = math.atan2(ccy2 - dy, ccx2 - dx)
        o.append(P('M%s %sL%s %s' % (n(ccx2 - ccr * math.cos(a)), n(ccy2 - ccr * math.sin(a)), n(dx + dR * math.cos(a)), n(dy + dR * math.sin(a))), 'w1 ink', 1350, 300))
    o.append(dsvg2)
    # --- airflow path for the travelling chevrons: blower, port, hose, elbow, run, out through the hood
    bx = x1 - (x1 - x0) * 0.27
    flow = 'M%s %sH%sA%s %s 0 0 0 %s %sV%sA%s %s 0 0 1 %s %sH%sQ%s %s %s %s' % (
        n(bx), n(py), n(px + L['l1']), n(L['rb']), n(L['rb']), n(riser), n(py - L['rb']), n(ey), n(L['rc']), n(L['rc']), n(ex), n(yc),
        n(wx1 + 12 * k), n(wx1 + 27 * k), n(yc), n(wx1 + 36 * k), n(yc + 15 * k))
    o.append('<path class="flow" d="%s"/><g class="chevs">%s</g>' % (flow, chevrons(9 if L['link'] else 5)))
    # --- callout layer: leaders (marker yellow). Their balloons are HTML.
    K = L['keys']
    ends = {1: (K[1][0] - 26 * k, yc + r), 2: None, 3: an['hood'], 4: (mx + 8.5 * k, my + 44 * k), 5: an['nest'], 6: an['cage']}
    a = math.atan2(K[2][1] - ccy, K[2][0] - ccx)
    ends[2] = (ccx + (cr + 4) * math.cos(a), ccy + (cr + 4) * math.sin(a))
    o.append(G('call', *[G('p p%d' % i, leader(ends[i][0], ends[i][1], K[i][0], K[i][1], 1850 + 40 * i)) for i in range(1, 7)]))
    # --- hit areas in the section
    o.append('<path class="hit" data-key="1" d="M%s %sV%sH%sV%sH%sZ"/>' % (n(ex - L['rc'] - r - 4), n(ey + 4), n(yc - r - 6), n(wx0), n(yc + r + 6), n(ex - L['rc'] + r + 8)))
    o.append('<path class="hit" data-key="2" d="%sZ"/>' % circ(ccx, ccy, cr + 6))
    o.append('<path class="hit" data-key="3" d="%sZ"/>' % circ(ccx2, ccy2, ccr))
    o.append('<path class="hit" data-key="4" d="M%s %sh%sv%sh-%sz"/>' % (n(mx - 22 * k), n(my - 20 * k), n(44 * k), n(88 * k), n(44 * k)))
    svg = ('<svg class="dwg-svg dwg-%s" viewBox="%s %s %s %s" preserveAspectRatio="xMidYMid meet" aria-hidden="true" focusable="false">%s</svg>'
           % (uid, n(vb[0]), n(vb[1]), n(vb[2]), n(vb[3]), ''.join(o)))
    pc = lambda x, y: ((x - vb[0]) / vb[2] * 100, (y - vb[1]) / vb[3] * 100)
    labels = []
    for text, lx, ly, al in L['labels']:
        if lx is None:
            lx, ly = dcx, dcy
        labels.append((text,) + pc(lx, ly) + (al,))
    marks = []
    for text, lx, ly in L['marks']:
        if lx is None:
            lx, ly = an['rim']
        marks.append((text,) + pc(lx, ly))
    return svg, {'ratio': '%s / %s' % (n(vb[2]), n(vb[3])), 'keys': {i: pc(*K[i]) for i in K}, 'labels': labels, 'marks': marks}


def crop(key):
    """The wide drawing cropped to the part that belongs to one service (for the service pages). key = 1..6.
    Returns (svg, ratio). The stage that holds it should carry data-active="<key>" so the part is lit."""
    boxes = {1: (742, 352, 372, 248), 2: (560, 474, 330, 220), 3: (968, 44, 272, 272), 4: (1040, 372, 300, 240), 5: (968, 44, 272, 272), 6: (968, 44, 272, 272)}
    svg, _info = system(WIDE, 'crop%d' % key)
    x, y, w, h = boxes[key]
    svg = svg.replace('viewBox="520 40 824 680"', 'viewBox="%d %d %d %d"' % (x, y, w, h), 1).replace('preserveAspectRatio="xMidYMid meet"', 'preserveAspectRatio="xMidYMid slice"', 1)
    return svg, '%d / %d' % (w, h)


# ------------------------------------------------------------------------------------------------ process details A, B, C
def process_details():
    """Three detail drawings for the process: A the meter in the exhaust, B the rotary brush in the duct, C the reconnected line.
    A and C are 260 x 190, B is 420 x 190, so that one row of them shares a height."""
    def svg(w, cls, *parts):
        return ('<svg class="dwg-svg dwg-part %s" viewBox="0 0 %d 190" preserveAspectRatio="xMidYMid slice" aria-hidden="true" focusable="false">%s</svg>' % (cls, w, ''.join(parts)))

    # A: section at the wall, airflow measured in front of the hood
    a = [P(hatch(34, 70, -4, 57) + hatch(34, 70, 103, 194), 'w1 ink', 300, 800),
         P('M34 -4V57M34 103V194M70 -4V57M70 103V194', 'w3 ink', 0, 500),
         P('M34 57H70M34 103H70', 'w1 ink', 400, 200),
         P('M-4 62H80M-4 98H80', 'w2 ink', 200, 400), P('M80 62V98', 'w1 ink', 500, 150),
         hood_small(70, 80, 16, 1.35, 400),
         P('M4 80H50M128 88H150M204 88H236', 'w1 ink', 900, 300),
         '<path class="solid fade" d="%s" style="--i:1100"/>' % (arrowhead(58, 80, 0) + arrowhead(158, 88, 0) + arrowhead(244, 88, 0)),
         G('hot', meter(180, 88, 1.3, 600))]
    # B: the brush turning in the duct, lint ahead of it, clean metal behind
    y0, y1, ym = 52, 138, 95
    bristle = ''.join('M%s %sL%s %s' % (n(x), n(y0 + 3), n(x + 9), n(y1 - 3)) for x in range(196, 262, 5))
    wind = ''.join('M%s %sL%s %s' % (n(x), n(ym - 4), n(x + 4), n(ym + 4)) for x in range(192, 270, 8))
    seam = ''.join('M%s %sV%sM%s %sV%s' % (n(x), n(y0 - 3), n(y1 + 3), n(x + 6), n(y0 - 3), n(y1 + 3)) for x in (58, 330))
    b = [P('M-4 %sH424M-4 %sH424' % (n(y0), n(y1)), 'w3 ink', 0, 600), P(seam, 'w1 ink', 400, 300),
         lint(286, 430, y0, y1, 23, 600),
         G('hot', P('M-4 %sH188M-4 %sH188' % (n(ym - 2.6), n(ym + 2.6)), 'w2 ink', 300, 500),
           P('M188 %sh86v10h-86z' % n(ym - 5), 'w2 ink', 600, 250), P(wind, 'w1 ink', 700, 250), P(bristle, 'w2 ink', 750, 600),
           P('M274 %sq7 5 0 10' % n(ym - 5), 'w2 ink', 900, 120)),
         P('M116 %sA13 25 0 1 0 118 %s' % (n(ym - 24), n(ym + 24)), 'w2 ink', 1100, 350),
         '<path class="solid fade" d="%s" style="--i:1300"/>' % (arrowhead(126, ym + 21, -30, 11, 3.6) + arrowhead(14, 72, 180) + arrowhead(14, 118, 180)),
         P('M22 72H48M22 118H48M72 72H98M72 118H88', 'w1 ink', 1100, 300)]
    # C: the dryer back in place on a clamped rigid line, air leaving through the open flap
    d, _c = dryer(14, 106, 58, 166, 138, 13, 100)
    c = [P('M194 166H-4', 'w3 ink', 0, 400), P(ground_ticks(2, 190, 166), 'w1 ink', 400, 400),
         P(hatch(194, 220, -4, 122) + hatch(194, 220, 154, 194), 'w1 ink', 300, 700),
         P('M194 -4V122M194 154V194M220 -4V122M220 154V194', 'w3 ink', 0, 500), P('M194 122H220M194 154H220', 'w1 ink', 300, 200), d,
         G('hot', P('M116 125H228M116 151H228', 'w2 ink', 600, 400), P('M228 125V151', 'w1 ink', 800, 100),
           P('M122 122h7v32h-7z', 'w2 ink', 800, 250), P('M123.5 122v-5h4v5', 'w1 ink', 950, 100)),
         P('M164 123.5V152.5M169 123.5V152.5', 'w1 ink', 800, 200),
         hood_small(220, 138, 13, 0.95, 700),
         P('M136 138H152M176 138H200', 'w1 ink', 1000, 250),
         '<path class="solid fade" d="%s" style="--i:1150"/>' % (arrowhead(160, 138, 0) + arrowhead(209, 138, 0))]
    return [svg(260, 'dp-a', *a), svg(420, 'dp-b', *b), svg(260, 'dp-c', *c)]
