"""10 · THE RUN: the page is the vent line.

One illustrated duct runs through the site. The homepage opens on a struggling dryer; scrolling drives a rotary brush
along the duct (see DESIGN.md, "Signature"). Every drawing follows one rule: touchable things have a 2px navy outline
and a flat fill; lint, air and heat have no outline.

Where things are
    drawing kit      ill(), spot(), scene(), gauge()            the SVG language, generated here so it stays consistent
    shell            layout()                                   header with the run duct, phone menu, footer
    shared pieces    page_header, section, cta, faq_list, before_after, review_list, stat_list, check_list, step_list,
                     card_grid, area_groups, outlets            every page is built from these
    pages            page_home is composed in full; the other pages run through the shared pieces
"""
from kit import *
import math
import re as _re

FONTS = ('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wdth,wght@12..96,75..100,400..800'
         '&family=Rethink+Sans:ital,wght@0,400..800;1,400..800&display=swap')
THEME_COLOR = '#f6f1e7'
JS_FLAG = '<script>document.documentElement.className="js"</script>\n'

ARROW = ('<svg class="arrow" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false">'
         '<path d="M4 12h15M13.5 6.5 19 12l-5.5 5.5"/></svg>')
HANDSET = ('<svg class="handset" viewBox="0 0 24 24" width="20" height="20" aria-hidden="true" focusable="false">'
           '<path d="M7 3.8h2.7l1.5 4.1-1.9 1.3a10.6 10.6 0 0 0 5.5 5.5l1.3-1.9 4.1 1.5V17a2 2 0 0 1-2.2 2A16 16 0 0 1 5 6a2 2 0 0 1 2-2.2Z"/></svg>')
STAR = '<svg class="star" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path d="m12 3.2 2.6 5.5 6 .8-4.4 4.2 1.1 6-5.3-2.9-5.3 2.9 1.1-6-4.4-4.2 6-.8Z"/></svg>'
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)


# ------------------------------------------------------------------ drawing kit
def _n(v):
    s = '%.1f' % v
    return s[:-2] if s.endswith('.0') else s


def _d(pts, close=False):
    return 'M' + 'L'.join(_n(x) + ' ' + _n(y) for x, y in pts) + ('Z' if close else '')


def _off(pts, d):
    """The polyline moved sideways by d (positive = to the right of the direction of travel)."""
    out, n = [], len(pts)
    ds = d if isinstance(d, (list, tuple)) else [d] * n
    for i, (x, y) in enumerate(pts):
        x0, y0 = pts[max(i - 1, 0)]
        x1, y1 = pts[min(i + 1, n - 1)]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy) or 1.0
        out.append((x - dy / ln * ds[i], y + dx / ln * ds[i]))
    return out


def ill(view, inner, cls='', attrs=''):
    """An illustration in the site's drawing language. Decorative: hidden from assistive technology."""
    return '<svg class="ill%s" viewBox="%s" aria-hidden="true" focusable="false"%s>%s</svg>' % (
        ' ' + cls if cls else '', view, ' ' + attrs if attrs else '', inner)


def _bristles(cx, cy, r0, r1, r2, n=14):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        r = r1 if i % 2 == 0 else r2
        out.append('M%s %sL%s %s' % (_n(cx + r0 * math.cos(a)), _n(cy + r0 * math.sin(a)), _n(cx + r * math.cos(a)), _n(cy + r * math.sin(a))))
    return ''.join(out)


BRUSH_ICON = ill('-13 -13 26 26', '<path d="%s"/><circle class="or" r="4.4"/>' % _bristles(0, 0, 5.5, 11.5, 9.5, 10), 'brush-icon')
BRUSH_HEAD = '<g class="spin"><path d="%s"/></g><circle class="or" r="8.5"/><circle class="nv ns" r="2.4"/>' % _bristles(0, 0, 10.5, 23, 19, 14)

_SWIRL = ''.join('<path class="or" d="M0 0Q8 -27 40 -24Q29 -7 12 8Z" transform="rotate(%d)"/>' % a for a in (0, 120, 240))

SPOTS = {
    # the six services
    'brush': '<path class="tool" d="M8 84 44 56"/><path d="%s"/><circle class="or" cx="54" cy="46" r="10"/><circle class="nv ns" cx="54" cy="46" r="2.6"/>' % _bristles(54, 46, 12.5, 30, 24, 14),
    'clamp': ('<rect class="w" x="8" y="31" width="42" height="34" rx="4"/><path d="M17 31v34M26 31v34M35 31v34"/>'
              '<rect class="w" x="50" y="27" width="38" height="42" rx="4"/><rect class="or" x="42" y="22" width="13" height="52" rx="4"/>'
              '<rect class="w" x="39.5" y="11" width="18" height="12" rx="3"/><path d="M44 17h9"/>'),
    'hood': ('<rect class="w" x="15" y="15" width="66" height="66" rx="11"/>'
             '<rect class="c2" x="25" y="28" width="46" height="11" rx="3.5"/><rect class="c2" x="25" y="43" width="46" height="11" rx="3.5"/><rect class="c2" x="25" y="58" width="46" height="11" rx="3.5"/>'
             '<circle class="nv ns" cx="22.5" cy="22.5" r="1.8"/><circle class="nv ns" cx="73.5" cy="22.5" r="1.8"/><circle class="nv ns" cx="22.5" cy="73.5" r="1.8"/><circle class="nv ns" cx="73.5" cy="73.5" r="1.8"/>'),
    'gauge': ('<path class="w" d="M10 66a38 38 0 0 1 76 0v5a4 4 0 0 1-4 4H14a4 4 0 0 1-4-4Z"/>'
              '<path class="band li-s" d="M22 66a26 26 0 0 1 22-25.7"/><path class="band sk-s" d="M52 40.3A26 26 0 0 1 74 66"/>'
              '<path d="M48 66 66 44"/><circle class="or" cx="66" cy="44" r="4"/><circle class="nv ns" cx="48" cy="66" r="4.5"/>'),
    'nest': ('<circle class="w" cx="48" cy="49" r="37"/><circle class="li" cx="48" cy="49" r="27"/>'
             '<path d="M29 56L76 57M29 46L60 65M35 35L63 61M32 32L41 71M59 30L51 79M70 43L49 72M55 29L27 48M68 36L25 44M64 67L16 49M55 71L27 39M64 65L54 27M46 69L53 29M53 70L71 31M37 69L71 49M25 44L66 34M29 41L69 46M27 42L71 70"/><path class="tool" d="M30 58 63 37M37 34 60 64"/>'),
    'cage': ('<rect class="w" x="11" y="21" width="74" height="54" rx="9"/><rect class="c2" x="22" y="29" width="52" height="42" rx="12"/>'
             '<path d="M32 30v40M40 29v42M48 29v42M56 29v42M64 30v40M22 42h52"/>'
             '<circle class="nv ns" cx="16.5" cy="27" r="1.6"/><circle class="nv ns" cx="79.5" cy="27" r="1.6"/><circle class="nv ns" cx="16.5" cy="69" r="1.6"/><circle class="nv ns" cx="79.5" cy="69" r="1.6"/>'),
    # page types
    'dryer': ('<rect class="w" x="20" y="12" width="56" height="70" rx="8"/><path d="M20 28h56"/><rect class="c2" x="27" y="17" width="20" height="6" rx="3"/>'
              '<circle class="or" cx="60" cy="20" r="2.6"/><circle class="w" cx="68" cy="20" r="2.6"/><circle class="w" cx="48" cy="55" r="19"/><circle class="c2" cx="48" cy="55" r="12.5"/>'
              '<g transform="translate(48 55) scale(.26)">%s</g><rect class="nv ns" x="25" y="82" width="9" height="4" rx="1.5"/><rect class="nv ns" x="62" y="82" width="9" height="4" rx="1.5"/>' % _SWIRL),
    'elbow': ('<path class="w" d="M16 84V54a38 38 0 0 1 38-38h30v28H54a10 10 0 0 0-10 10v30Z"/><path d="M16 60h28M54 16v28M24.5 30.5l19.5 16.5M18.5 43l26 8"/>'
              '<circle class="li ns" cx="33" cy="70" r="6"/><circle class="li ns" cx="27" cy="75" r="4"/><circle class="li ns" cx="68" cy="37" r="5"/>'),
    'manifold': ('<rect class="w" x="8" y="20" width="80" height="16" rx="3"/><path d="M24 20v16M48 20v16M72 20v16"/>'
                 '<rect class="w" x="18" y="36" width="12" height="20"/><rect class="w" x="42" y="36" width="12" height="30"/><rect class="w" x="66" y="36" width="12" height="20"/>'
                 '<circle class="or" cx="24" cy="63" r="8"/><circle class="sk" cx="48" cy="73" r="8"/><circle class="or" cx="72" cy="63" r="8"/>'),
    'page': ('<path class="w" d="M24 18a6 6 0 0 1 6-6h28l16 16v50a6 6 0 0 1-6 6H30a6 6 0 0 1-6-6Z"/><path class="c2" d="M58 12v10a6 6 0 0 0 6 6h10Z"/>'
             '<path d="M34 42h28M34 52h28M34 62h18"/><circle class="or" cx="36" cy="29" r="4"/>'),
    'speech': ('<path class="w" d="M14 26a10 10 0 0 1 10-10h48a10 10 0 0 1 10 10v28a10 10 0 0 1-10 10H40L24 80V64a10 10 0 0 1-10-10Z"/>'
               '<path class="or" d="m48 25 4.3 9 9.8 1.3-7.2 6.9 1.8 9.8-8.7-4.8-8.7 4.8 1.8-9.8-7.2-6.9 9.8-1.3Z"/>'),
    'frame': ('<rect class="w" x="12" y="18" width="72" height="60" rx="11"/><circle class="c2" cx="48" cy="48" r="21"/><circle class="w" cx="48" cy="48" r="12"/><circle class="nv ns" cx="48" cy="48" r="4.5"/>'
              '<circle class="or" cx="74" cy="27" r="3.5"/>'),
    'clipboard': ('<rect class="w" x="20" y="18" width="56" height="66" rx="9"/><rect class="or" x="35" y="10" width="26" height="15" rx="5"/>'
                  '<path d="M32 42l4.5 4.5L44 38M52 42h14M32 60l4.5 4.5L44 56M52 60h14"/>'),
    'envelope': '<rect class="w" x="12" y="24" width="72" height="50" rx="9"/><path d="M14 30l34 24 34-24"/><circle class="or" cx="74" cy="26" r="7"/>',
    'check': '<circle class="w" cx="48" cy="48" r="34"/><circle class="or" cx="48" cy="48" r="23"/><path class="thick" d="M37 48.5l7.5 7.5L60 41"/>',
    'cap': ('<path class="w" d="M8 34h48a22 22 0 0 1 22 22v2H52v-2a4 4 0 0 0-4-4H8Z"/><path d="M26 34v18M52 58h26"/><rect class="or" x="46" y="58" width="38" height="14" rx="4"/>'
            '<circle class="li ns" cx="38" cy="45" r="5"/><circle class="li ns" cx="16" cy="46" r="3.5"/>'),
}


def spot(name, cls=''):
    """A drawn object in a round porthole. Sizes come from CSS: .spot (56px), .spot.m (104px), .spot.l (168px)."""
    return '<span class="spot%s">%s</span>' % (' ' + cls if cls else '', ill('0 0 96 96', SPOTS.get(name, SPOTS['dryer'])))


SERVICE_SPOT = {'cleaning': 'brush', 'repairs': 'clamp', 'installations': 'hood', 'inspection': 'gauge', 'bird-nest': 'nest', 'bird-guard': 'cage'}
KIND_SPOT = {'services': 'brush', 'areas': 'manifold', 'area': 'manifold', 'articles': 'page', 'article': 'page', 'about': 'dryer', 'faq': 'speech',
             'gallery': 'frame', 'reviews': 'speech', 'booking': 'clipboard', 'contact': 'envelope', 'thanks': 'check', 'notfound': 'cap'}

# ---- the world of the scroll story: a cutaway of the laundry room, 2200 x 640 units
WORLD_W, WORLD_H = 2200, 640
CEIL, FLOOR = 36, 592
RUN_Y, BORE = 110, 52
XW, XW2, X_END = 1480, 1528, 1546

_CLUMP = {
    'a': [(0, 0, 12, 0), (-12, 5, 8, 0), (11, 6, 9, 0), (2, -9, 7, 0), (-4, -2, 5, 1), (20, -5, 2.5, 0)],
    'b': [(0, 2, 10, 0), (-10, 6, 7, 0), (9, 6, 8, 0), (-2, -6, 6, 0), (3, 1, 4, 1), (-18, -2, 2.5, 0)],
    'c': [(0, 0, 14, 0), (-15, 4, 10, 0), (14, 5, 11, 0), (-4, -12, 9, 0), (8, -11, 7, 0), (-2, -3, 6, 1), (-25, -5, 3, 0), (24, -8, 2.5, 0)],
}
_CLUMP_REACH = {'a': 13, 'b': 12, 'c': 14}
# (distance along the duct, side: 1 = right/bottom wall, -1 = left/top wall, size, shape)
_CLUMPS = [(88, -1, .6, 'a'), (150, 1, .7, 'b'), (196, -1, .8, 'a'), (236, 1, 1.42, 'c'), (330, 1, .9, 'a'), (430, 1, 1.15, 'b'), (497, -1, .6, 'b'),
           (560, 1, .8, 'a'), (668, 1, 1.4, 'c'), (760, -1, .55, 'a'), (815, 1, .75, 'b'), (925, 1, 1.1, 'a'), (1010, -1, .6, 'b'), (1050, 1, .85, 'b'),
           (1155, 1, 1.45, 'c'), (1265, 1, .9, 'a'), (1330, -1, .6, 'a'), (1370, 1, 1.2, 'b'), (1462, 1, 1.5, 'c')]
_MARKS = (150, 236, 430)


def _centre():
    pts = []
    for i in range(37):                                  # flexible transition, sagging in an S
        t = i / 36
        pts.append((250 + 10 * math.sin(2 * math.pi * t) * math.sin(math.pi * t), 334 - 112 * t))
    flex = len(pts)
    for y in (209, 196, 183, 170):                       # rigid riser
        pts.append((250.0, float(y)))
    for a in range(185, 271, 5):                         # elbow
        r = math.radians(a)
        pts.append((310 + 60 * math.cos(r), 170 + 60 * math.sin(r)))
    x = 322
    while x < X_END:                                     # the long run
        pts.append((float(x), float(RUN_Y)))
        x += 12
    pts.append((float(X_END), float(RUN_Y)))
    cum = [0.0]
    for i in range(1, len(pts)):
        cum.append(cum[-1] + math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]))
    return pts, cum, flex


def _at(pts, cum, s):
    """Point, unit tangent at distance s along the centreline."""
    s = max(0.0, min(s, cum[-1]))
    i = 1
    while i < len(cum) - 1 and cum[i] < s:
        i += 1
    (x0, y0), (x1, y1) = pts[i - 1], pts[i]
    seg = (cum[i] - cum[i - 1]) or 1.0
    t = (s - cum[i - 1]) / seg
    return (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), ((x1 - x0) / seg, (y1 - y0) / seg)


def scene():
    """The inline SVG of the scroll story. script.js moves the brush, the lint, the flap and the air by class name."""
    pts, cum, flex = _centre()
    half = BORE / 2
    right, left = _off(pts, half), _off(pts, -half)
    centre = _d(pts)
    o = []
    # outside: sky, clouds, ground
    o.append('<rect class="sk ns" x="%d" y="-10" width="1600" height="%d"/>' % (XW2, FLOOR + 10))
    o.append('<g class="w ns"><circle cx="1768" cy="214" r="24"/><circle cx="1800" cy="198" r="32"/><circle cx="1838" cy="212" r="26"/><rect x="1756" y="212" width="96" height="26" rx="13"/>'
             '<circle cx="1990" cy="372" r="17"/><circle cx="2014" cy="362" r="23"/><circle cx="2042" cy="372" r="18"/><rect x="1980" y="372" width="72" height="18" rx="9"/></g>')
    o.append('<rect class="c2 ns" x="%d" y="%d" width="1600" height="60"/><path d="M%d %dh1600M1610 592l-5-12M1610 592l4-15M1610 592l11-9M1846 592l-6-11M1846 592l3-14M1846 592l10-8M2070 592l-5-12M2070 592l5-14"/>' % (XW2, FLOOR, XW2, FLOOR))
    # the room: ceiling, floor slab, the cut exterior wall
    o.append('<rect class="c2 ns" x="-20" y="-10" width="%d" height="%d"/><path d="M-20 %dH%d"/>' % (XW + 20, CEIL + 10, CEIL, XW))
    o.append('<rect class="c2 ns" x="-20" y="%d" width="%d" height="60"/><path d="M-20 %dH%d"/>' % (FLOOR, XW + 20, FLOOR, XW))
    o.append('<rect class="c2" x="%d" y="-10" width="%d" height="670"/>' % (XW, XW2 - XW))
    # things in the room
    o.append('<g class="prop"><rect class="w" x="430" y="150" width="200" height="206" rx="6"/><rect class="sk" x="443" y="163" width="174" height="180"/>'
             '<g class="w ns"><circle cx="492" cy="226" r="13"/><circle cx="510" cy="217" r="18"/><circle cx="532" cy="226" r="14"/><rect x="484" y="226" width="58" height="14" rx="7"/></g>'
             '<path d="M530 163v180M443 252h174"/><rect class="w" x="420" y="356" width="220" height="12" rx="4"/></g>')
    o.append('<g class="prop" transform="translate(398 0)"><rect class="sk" x="368" y="490" width="62" height="22" rx="8"/><rect class="c2" x="392" y="474" width="50" height="20" rx="8"/>'
             '<path class="w" d="M353 520h100l-11 68a5 5 0 0 1-5 4h-68a5 5 0 0 1-5-4Z"/><rect class="w" x="346" y="508" width="114" height="15" rx="7.5"/>'
             '<path d="M378 538v36M395 538v36M412 538v36M429 538v36"/></g>')
    o.append('<g class="prop"><path class="c2" d="M792 296v26l24-26ZM968 296v26l-24-26Z"/><rect class="w" x="770" y="286" width="220" height="11" rx="4"/>'
             '<rect class="sk" x="800" y="234" width="34" height="52" rx="8"/><rect class="nv" x="809" y="222" width="16" height="12" rx="3"/>'
             '<rect class="w" x="846" y="246" width="46" height="40" rx="10"/><rect class="nv" x="859" y="236" width="20" height="10" rx="3"/><circle class="or" cx="869" cy="266" r="8"/>'
             '<rect class="w" x="912" y="272" width="64" height="14" rx="6"/><rect class="c2" x="916" y="258" width="58" height="14" rx="6"/><rect class="sk" x="921" y="244" width="48" height="14" rx="6"/></g>')
    o.append('<g class="prop"><rect class="c2" x="1206" y="246" width="148" height="346" rx="5"/><rect class="w" x="1216" y="256" width="128" height="336" rx="3"/>'
             '<rect x="1232" y="274" width="96" height="124" rx="3"/><rect x="1232" y="416" width="96" height="150" rx="3"/><circle class="nv" cx="1331" cy="408" r="5"/></g>')
    # hangers behind the duct
    o.append('<path d="%s"/>' % ''.join('M%d %dV86' % (x, CEIL) for x in (520, 760, 1000, 1240)))
    # the duct: bore, dust lining, the clean and the air wipes, lint, air, tool, walls
    o.append('<path class="rw-bore ns" d="%s"/>' % _d(right + left[::-1], True))
    idx = [i for i in range(len(pts)) if cum[i] >= 46]
    th_r = [5 + 3 * math.sin(cum[i] / 31.0) + 2 * math.sin(cum[i] / 11.0 + 1) for i in idx]
    th_l = [2.6 + 2 * math.sin(cum[i] / 23.0 + 2) for i in idx]
    sub = [pts[i] for i in idx]
    o.append('<path class="rw-lining ns" d="%s"/>' % _d(_off(sub, half) + _off(sub, [half - t for t in th_r])[::-1], True))
    o.append('<path class="rw-lining ns" d="%s"/>' % _d(_off(sub, -half) + _off(sub, [t - half for t in th_l])[::-1], True))
    o.append('<path class="rw-wipe rw-clean" d="%s"/>' % centre)
    o.append('<path class="rw-wipe rw-airfill" d="%s"/>' % centre)
    for s, side, k, shape in _CLUMPS:
        (x, y), (tx, ty) = _at(pts, cum, s)
        reach = half - _CLUMP_REACH[shape] * k + 1.5
        px, py = x - ty * side * reach, y + tx * side * reach
        rot = math.degrees(math.atan2(ty, tx)) + (0 if side > 0 else 180)
        circles = ''.join('<circle%s cx="%s" cy="%s" r="%s"/>' % (' class="hi"' if tone else '', _n(dx), _n(dy), _n(r)) for dx, dy, r, tone in _CLUMP[shape])
        o.append('<g class="rw-clump" data-s="%d" data-x="%s" data-y="%s" data-r="%s" data-k="%s" data-tx="%s" data-ty="%s" transform="translate(%s %s) rotate(%s) scale(%s)">%s</g>' % (
            s, _n(px), _n(py), _n(rot), k, '%.3f' % tx, '%.3f' % ty, _n(px), _n(py), _n(rot), k, circles))
    air = ''.join('<path d="%s"/>' % _d(_off(pts, dd)[::2]) for dd in (-13, 0, 13))
    o.append('<g class="rw-air rw-air-in">%s</g>' % air)
    o.append('<path class="rw-rod" id="rw-centre" d="%s"/>' % centre)
    o.append('<g class="rw-brush" transform="translate(250 330)">%s</g>' % BRUSH_HEAD)
    o.append('<path d="%s"/><path d="%s"/>' % (_d(right), _d(left)))
    ribs = ''.join('M%s %sL%s %s' % (_n(left[i][0]), _n(left[i][1]), _n(right[i][0]), _n(right[i][1])) for i in range(12, flex - 1, 3))
    c = (310, 170)
    gores = ''.join('M%s %sL%s %s' % (_n(c[0] + 34 * math.cos(math.radians(a))), _n(c[1] + 34 * math.sin(math.radians(a))),
                                    _n(c[0] + 86 * math.cos(math.radians(a))), _n(c[1] + 86 * math.sin(math.radians(a)))) for a in (210, 240))
    seams = ''.join('M%d 84V136' % x for x in (400, 640, 880, 1120, 1360))
    o.append('<path d="%s%sM224 170H276M310 84V136%s"/>' % (ribs, gores, seams))
    o.append(''.join('<rect class="w" x="%d" y="81" width="12" height="58" rx="3"/>' % (x - 6) for x in (520, 760, 1000, 1240)))
    o.append('<rect class="or" x="218" y="213" width="64" height="17" rx="5"/><rect class="w" x="282" y="216" width="13" height="11" rx="2"/>')
    o.append('<rect class="w" x="%d" y="78" width="10" height="64" rx="2"/><rect class="w" x="%d" y="50" width="10" height="112" rx="2"/>' % (XW - 10, XW2))
    # three clogs that the assessment finds
    for s in _MARKS:
        (x, y), _t = _at(pts, cum, s)
        o.append('<circle class="rw-mark" cx="%s" cy="%s" r="34"/>' % (_n(x), _n(y)))
    # the hood outside: roof plate, flap on its hinge, the air that leaves
    o.append('<g class="rw-air rw-air-out"><path d="M1560 100C1640 96 1700 120 1790 112S1960 84 2100 96"/><path d="M1562 114C1650 118 1700 148 1800 146S1980 120 2120 134"/>'
             '<path d="M1560 128C1630 140 1690 178 1780 180S1950 166 2090 176"/></g>')
    o.append('<g class="rw-puff"><circle cx="1574" cy="126" r="6"/><circle cx="1588" cy="112" r="4"/><circle cx="1596" cy="134" r="5"/><circle cx="1610" cy="120" r="3"/><circle cx="1584" cy="142" r="3.5"/></g>')
    o.append('<g class="rw-flap" transform="rotate(0 %d 84)"><rect class="w" x="%d" y="84" width="7" height="56" rx="3.5"/><circle class="li ns rw-flaplint" cx="%d" cy="132" r="7"/><circle class="li ns rw-flaplint" cx="%d" cy="121" r="4.5"/></g>' % (X_END, X_END - 3, X_END + 7, X_END + 9))
    o.append('<path class="w" d="M%d 52 1654 98v26h-10v-17L%d 68Z"/><circle class="nv" cx="%d" cy="84" r="3.5"/>' % (XW2 + 10, XW2 + 10, X_END))
    # the dryer, in front of the start of the duct
    o.append('<g class="rw-heat"><path d="M118 284q9-9 0-18t0-18 0-18"/><path d="M152 284q9-9 0-18t0-18 0-18"/><path d="M186 284q9-9 0-18t0-18 0-18"/></g>')
    o.append('<g class="rw-dryer"><rect class="nv" x="104" y="582" width="30" height="10" rx="3"/><rect class="nv" x="282" y="582" width="30" height="10" rx="3"/>'
             '<rect class="w" x="86" y="296" width="244" height="288" rx="16"/><path d="M86 352h244"/>'
             '<rect class="c2" x="106" y="314" width="86" height="20" rx="10"/><circle class="or" cx="268" cy="324" r="9"/><circle class="w" cx="298" cy="324" r="9"/>'
             '<circle class="w" cx="208" cy="468" r="94"/><circle class="c2" cx="208" cy="468" r="70"/>'
             '<g transform="translate(208 468)"><g class="rw-drum">%s<circle class="nv" r="5"/></g></g>'
             '<rect class="nv" x="296" y="446" width="12" height="44" rx="6"/></g>' % _SWIRL)
    return ill('0 0 %d %d' % (WORLD_W, WORLD_H), ''.join(o), 'world', 'data-len="%d" preserveAspectRatio="xMinYMin meet"' % round(cum[-1]))


def gauge():
    """The airflow gauge of the story. It shows two words and a needle, never a number."""
    r, cx, cy = 62, 88, 96
    inner = ('<path id="gauge-l" class="ns" fill="none" d="M%d %dA%d %d 0 0 1 %d %d"/><path id="gauge-r" class="ns" fill="none" d="M%d %dA%d %d 0 0 1 %d %d"/>' % (
        cx - r, cy, r, r, cx, cy - r, cx, cy - r, r, r, cx + r, cy))
    inner += '<path class="band li-s" d="M42 96a46 46 0 0 1 41.5-45.8"/><path class="band sk-s" d="M92.5 50.2A46 46 0 0 1 134 96"/>'
    inner += '<path d="M88 44v10M51.2 59.2l7 7M124.8 59.2l-7 7"/>'
    inner += ('<text class="gauge-word"><textPath href="#gauge-l" startOffset="50%" text-anchor="middle">RESTRICTED</textPath></text>'
              '<text class="gauge-word"><textPath href="#gauge-r" startOffset="50%" text-anchor="middle">CLEAR</textPath></text>')
    inner += '<g class="gauge-needle" transform="rotate(-45 88 96)"><path class="thick" d="M88 96V54"/><circle class="or" cx="88" cy="51" r="5"/></g><circle class="nv" cx="88" cy="96" r="6.5"/>'
    return ('<div class="gauge" data-gauge role="img" aria-label="Airflow gauge: restricted">'
            '<span class="gauge-tag" data-gauge-tag>Before</span>'
            '<svg class="ill" viewBox="0 0 176 124" focusable="false" aria-hidden="true">%s</svg>'
            '<span class="gauge-name">Airflow</span></div>' % inner)


# ------------------------------------------------------------------ shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real navigation and the run duct, main, footer, scripts."""
    nav = ''.join('<li><a href="%s"%s>%s</a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    logo = ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, JS_FLAG)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="hdr">
  <div class="hdr-in">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{logo}</a>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul class="nav-list">{nav}</ul>
      <div class="nav-extra">{book_link(ctx, 'Book Online')}{call_link()}</div>
    </nav>
    <a class="hdr-phone" href="{TEL}" aria-label="Call {PHONE}">{HANDSET}<span>{PHONE}</span></a>
    {book_link(ctx, 'Book', 'button small hdr-book')}
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="louvre" aria-hidden="true"><i></i><i></i><i></i></span><span class="menu-word">Menu</span></button>
  </div>
  <div class="run" aria-hidden="true"><span class="run-bore"><span class="run-clean"></span></span><span class="run-travel"><span class="run-brush">{BRUSH_ICON}</span></span></div>
</header>
<main id="main">
{body}
</main>
<footer class="ftr">
  <div class="ftr-in">
    <div class="ftr-brand"><a class="logo-plate" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
      <p>Staten Island, New York<br>Serving homes across the area</p></div>
    <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
    <div class="ftr-reach"><h2>Get in touch</h2><ul>
      <li><a class="ftr-phone" href="{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
  </div>
  <p class="ftr-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ shared pieces
def book_link(ctx, label='Book Now', cls='button'):
    return '<a class="%s" href="%s"><span>%s</span>%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='phone-link'):
    return '<a class="%s" href="%s">%s<span>%s</span></a>' % (cls, TEL, HANDSET, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % '<i aria-hidden="true"></i>'.join(parts)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', art=''):
    """Top of every inner page: breadcrumb, the page's h1, its intro line, the drawn spot of the page type,
    and a framed photo where the live page has one."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    name = art or KIND_SPOT.get(ctx.kind, 'dryer')
    if photo:
        side = '<figure class="page-photo frame">%s%s</figure>' % (ctx.img(photo, lazy=False), spot(name, 'm'))
    else:
        side = '<div class="page-art">%s</div>' % spot(name, 'l')
    return f'''<section class="page-header{' has-photo' if photo else ''}">
  <div class="page-header-copy">
    {crumbs(ctx, trail)}
    <h1>{esc(h1)}</h1>
    {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
    {extra}{act}
  </div>
  {side}
</section>'''


def section(title, body, sid='', lead='', cls=''):
    return f'''<section class="section {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="section-head"><h2>{esc(title)}</h2>
  {'<p class="lead">%s</p>' % lead if lead else ''}</div>
  <div class="section-body">{body}</div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing band: outside, the flap is open and the air runs. On the booking page the button is the demo-safe one."""
    b = ('<button class="button" type="button" data-demo-book><span>%s</span>%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn)
    hood = ill('0 0 220 200', (
        '<g class="cta-air"><path d="M94 80C130 76 160 92 206 88"/><path d="M96 97C132 101 160 119 210 118"/><path d="M92 114C126 126 156 146 204 148"/></g>'
        '<rect class="c2" x="-206" y="-400" width="246" height="1200"/><rect class="w" x="40" y="26" width="10" height="126" rx="2"/>'
        '<rect class="w" x="50" y="62" width="20" height="56"/><g transform="rotate(-58 70 62)"><rect class="w" x="66.5" y="62" width="7" height="58" rx="3.5"/></g>'
        '<path class="w" d="M50 28 178 76v26h-10V84L50 44Z"/><circle class="nv" cx="70" cy="62" r="3.5"/>'), 'cta-hood')
    return f'''<section class="cta"{' id="%s"' % sid if sid else ''}>
  {hood}
  <div class="cta-in">
    <h2>{esc(h2)}</h2>
    {'<p class="lead">%s</p>' % esc(p) if p else ''}
    <p class="actions">{first or b} <a class="phone-link" href="{TEL}">{HANDSET}<span>Call {PHONE}</span></a> <a class="more" href="{WA}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span><i class="flap" aria-hidden="true"></i></summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True):
    """Before/after over the 18 real jobs. The divider handle is the brush; script.js moves it and changes the job."""
    first = d['ba'][0]
    alt = d['ba_alt']
    chev = '<svg class="arrow" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false"><path d="%s"/></svg>'
    return f'''<figure class="ba" data-pairs="{','.join(d['ba'])}">
  <div class="ba-view frame">
    {ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}
    {ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}
    <span class="ba-tag before">Before</span><span class="ba-tag after">After</span>
    <span class="ba-handle" aria-hidden="true"><span class="ba-knob">{ill('-27 -27 54 54', BRUSH_HEAD)}</span></span>
    <input type="range" min="0" max="100" value="50" step="0.1" aria-label="Slide between the before and after photo">
  </div>
  <figcaption class="ba-bar"><button type="button" class="round ba-prev" aria-label="Previous job">{chev % 'M19 12H5M10.5 6.5 5 12l5.5 5.5'}</button>
    <span class="ba-count" aria-live="polite">Job 1 of {len(d['ba'])}</span>
    <button type="button" class="round ba-next" aria-label="Next job">{chev % 'M5 12h14M13.5 6.5 19 12l-5.5 5.5'}</button></figcaption>
</figure>'''


def review_card(r, cls=''):
    return ('<figure class="review%s"><blockquote>%s</blockquote><figcaption>%s<b>%s</b> <span>%s · Google</span></figcaption></figure>' % (
        ' ' + cls if cls else '', esc(r['text']), STARS, esc(reviewer(r)), esc(r['when'])))


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page), as speech cards."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="reviews">%s</div>' % ''.join(review_card(r) for r in items)


def stat_list(stats):
    """stats: (value, label) pairs. All are real figures from the live site."""
    return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def step_list(items):
    return '<ol class="steps">%s</ol>' % ''.join('<li class="step"><span class="step-n" aria-hidden="true">%d</span><h3>%s</h3><p>%s</p></li>' % (i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def card_grid(ctx, items, eager=0):
    """Cards with a framed photo, title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card" href="%s"><span class="frame">%s</span><strong>%s</strong><span class="card-text">%s</span></a>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']))
        for i, c in enumerate(items))


def outlets(ctx, cards, skip=''):
    """Area links as outlets on a branch duct."""
    return '<ul class="outlets">%s</ul>' % ''.join(
        '<li><a class="outlet" href="%s"><i aria-hidden="true"></i><span>%s</span></a></li>' % (ctx.url(c['href']), esc(c['title']))
        for c in cards if not (skip and c['href'].endswith('/%s/' % skip)))


def area_groups(ctx, groups, skip='', leads=False):
    """The twelve service areas as a manifold: one branch per state, one outlet per area."""
    out = ''
    for g in groups:
        out += '<div class="branch"><h3>%s</h3>%s%s</div>' % (
            esc(g['h2'].replace(' Service Zones', '')), '<p>%s</p>' % esc(g['p']) if leads else '', outlets(ctx, g['cards'], skip))
    return '<div class="manifold">%s</div>' % out


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    steps = cl['process']['steps']
    words = h['h1'].split(' ')                           # "Expert Dryer / Vent Cleaning / & Repair"
    h1 = '%s<br>%s<br>%s' % (esc(' '.join(words[:2])), esc(' '.join(words[2:4])), esc(' '.join(words[4:])))
    facts = ''.join('<li>%s</li>' % esc(t) for t in h['trust'])
    chapters = ''.join(f'''
    <article class="chapter" data-step="{i + 1}">
      <span class="step-n" aria-hidden="true">{i + 1}</span>
      <h3>{esc(s['h'])}</h3>
      <p>{esc(s['p'])}</p>
    </article>''' for i, s in enumerate(steps))
    stepper = ''.join('<button type="button" data-go="%d" aria-label="Step %d: %s">%d</button>' % (i + 1, i + 1, esc(s['h']), i + 1) for i, s in enumerate(steps))
    story = f'''<section class="runstory" data-story>
  <div class="hero-copy">
    <h1>{h1}</h1>
    <div class="hero-rest">
      <p class="lead">{esc(h['sub'])}</p>
      <p class="actions">{book_link(ctx)} {call_link()}</p>
      <ul class="facts">{facts}</ul>
      <a class="cue" href="#process"><span class="cue-ring">{ARROW}</span><span>Follow the duct</span></a>
    </div>
  </div>
  <div class="stage" data-stage>
    {scene()}
    <span class="stage-wall" aria-hidden="true"></span>
    {gauge()}
    <button class="grip" type="button" role="slider" tabindex="-1" aria-label="Brush position along the duct" aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-valuetext="At the dryer" data-grip><span></span></button>
    <div class="stage-ui">
      <div class="stepper" role="group" aria-label="Steps of the cleaning">{stepper}</div>
      <p class="stage-hint" data-hint>Drag the brush</p>
    </div>
  </div>
  <div class="chapters" id="process">
    <header class="chapter-intro">
      <h2>{esc(cl['process']['h2'])}</h2>
      <p class="lead">{esc(cl['process']['p'])}</p>
    </header>{chapters}
  </div>
</section>'''

    svc = ''
    for i, c in enumerate(si['rows']):
        slug = c['href'].strip('/').split('/')[-1]
        svc += f'''
      <li class="svc"><a href="{ctx.url(c['href'])}">
        <span class="porthole">{spot(SERVICE_SPOT.get(slug, 'brush'), 'l')}{ctx.img(c['img'], 'porthole-photo')}</span>
        <span class="svc-text"><h3>{esc(c['title'])}</h3><span>{esc(c['desc'])}</span></span></a></li>'''
    services = f'''<section class="home-sec services" id="services">
  <div class="sec-head">
    <h2>What We Do</h2>
    <p class="lead">{esc(si['sub'])}</p>
  </div>
  <ul class="svc-run">{svc}
  </ul>
  <p class="sec-more">{more_link(ctx, '/services/', 'View All Services')}</p>
</section>'''

    proof = f'''<section class="home-sec proof" id="work">
  <div class="proof-duct" aria-hidden="true"><span class="duct dirty"></span><span class="duct flow"></span></div>
  <div class="proof-copy">
    <p class="label">What it really looks like</p>
    <h2>Before and After</h2>
    <p class="lead">Drag the slider to see the difference.</p>
    <p>{more_link(ctx, '/gallery/', 'See more photos')}</p>
  </div>
  {before_after(ctx, d)}
</section>'''

    about = f'''<section class="home-sec about" id="about">
  <figure class="about-photo">
    <span class="frame">{ctx.img(ab['img'])}</span>
    <figcaption class="tag"><b>{esc(ab['card']['h3'])}.</b> {esc(ab['card']['p'])}</figcaption>
  </figure>
  <div class="about-copy">
    <h2>{esc(ab['h1'])}</h2>
    <p class="lead">{ctx.rich(ab['story'][1])}</p>
    {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
    <h3>{esc(ab['way']['h2'])}</h3>
    {check_list(ctx, ab['way']['list'])}
    <p>{more_link(ctx, '/about/', 'About Dryer Vent Services')}</p>
  </div>
</section>'''

    items = bk['reviews']['items']
    picks = [items[0], items[3], items[7]]
    voices = f'''<section class="home-sec voices" id="reviews">
  <div class="voices-head">
    <h2>Customer Reviews</h2>
    <p class="lead">{esc(bk['reviews']['p'])}</p>
    <div class="score">{STARS}{stat_list(rv['stats'][:2])}</div>
    <p>{more_link(ctx, '/reviews/', 'Read All Reviews')}</p>
  </div>
  <div class="reviews speak">{''.join(review_card(r, 'r%d' % (i + 1)) for i, r in enumerate(picks))}</div>
</section>'''

    areas = f'''<section class="home-sec areas" id="areas">
  <div class="sec-head">
    <h2>{esc(ai['h1'])}</h2>
    <p class="lead">{esc(ai['sub'])}</p>
  </div>
  {area_groups(ctx, ai['groups'], leads=True)}
</section>'''

    questions = f'''<section class="home-sec questions" id="faq">
  <div class="sec-head">
    <h2>Frequently Asked Questions</h2>
    <p class="lead">Common questions about dryer vent maintenance.</p>
    <p>{more_link(ctx, '/faq/', 'View All FAQs')}</p>
  </div>
  {faq_list(ctx, h['faq'], 'home-faq')}
</section>'''

    body = '\n'.join([story, services, proof, about, voices, areas, questions, cta(ctx, ab['cta']['h2'], sid='book')])
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section plain">{card_grid(ctx, si['rows'], eager=3)}</section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'split')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img'], art=SERVICE_SPOT.get(s['slug'], 'brush')) + f'''
{section(s['why']['h2'], why, '', '', 'split')}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']))}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]) + '<p>%s</p>' % more_link(ctx, '/services/', 'View All Services'))}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p'])) for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="label">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']), 'split')}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', 'split')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']), 'split')}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']))}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
<section class="section plain">{card_grid(ctx, ax['cards'], eager=3)}</section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}], a['box'] = h3, p, btn,
    a['related'] = [{href, title}], a['final'] = h2, p."""
    parts, first_img = [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append('<figure class="frame">%s</figure>' % ctx.img(b['img'], lazy=not first_img))
            first_img = False
        elif b['t'] in ('h2', 'h3'):
            parts.append('<%s>%s</%s>' % (b['t'], ctx.rich(b['html']), b['t']))
        elif b['t'] == 'p':
            parts.append('<p>%s</p>' % ctx.rich(b['html']))
        elif b['t'] in ('ul', 'ol'):
            parts.append('<%s>%s</%s>' % (b['t'], ''.join('<li>%s</li>' % ctx.rich(i) for i in b['items']), b['t']))
        elif b['t'] == 'quote':
            parts.append('<blockquote>%s</blockquote>' % ctx.rich(b['html']))
    box = a['box'] or {'h3': 'Book Now', 'p': '', 'btn': 'Book Now'}
    related = ''.join('<li><a class="outlet" href="%s"><i aria-hidden="true"></i><span>%s</span></a></li>' % (ctx.url(r['href']), esc(r['title'])) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False) + f'''
<div class="article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav class="aside-more" aria-label="Keep reading"><h2>Keep Reading</h2><ul class="outlets">%s</ul></nav>' % related if related else ''}
  </aside>
</div>
{cta(ctx, fin['h2'], fin['p'])}'''
    return layout(ctx, a['meta'], body, '/articles/')


def page_about(ctx, d):
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return esc(v)
    rows = '<dl class="details">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="section plain">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</section>
<section class="section plain story"><div class="prose">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', 'split')}
{section(ab['details']['h2'], rows, '', '', 'split')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="section plain narrow">{faq_list(ctx, f['items'], 'faq')}</section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="button" href="%s"><span>Contact Us</span>%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s"><span class="frame">%s</span><span class="shot-cap">%s</span></button>' % (
        esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="section plain"><div class="gallery">{figs}</div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'split')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="button small"><span>Close</span></button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="button" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="section plain">{stat_list(r['stats'])}</section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), '', '', 'split')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header">
  <div class="page-header-copy">
    {crumbs(ctx, [('', 'Book Online')])}
    <h1>{esc(b['h1'])}</h1>
    <p class="lead">{esc(b['promise'])}</p>
    <p class="actions"><button class="button" type="button" data-demo-book><span>{esc(b['btn'])}</span>{ARROW}</button> {call_link()} <a class="more" href="{esc(b['wa'])}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
    <p class="note">{esc(b['note'])}</p>
    <p class="note rating">{STARS} {esc(b['rating'])}</p>
    <ul class="trust">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
  </div>
  <div class="page-art">{spot('clipboard', 'l')}</div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'split')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), 'split')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<p class="band-label">Proudly serving</p><ul class="trust">%s</ul>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')))}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), 'split')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="section plain contact">
  <div>
    <h2>{esc(c['form_h2'])}</h2><p class="lead">{esc(c['form_note'])}</p>
    <form class="form" id="contact-form" novalidate>
      <div class="field"><label for="name">Full Name *</label><input id="name" name="name" type="text" autocomplete="name" required></div>
      <div class="field"><label for="email">Email *</label><input id="email" name="email" type="email" autocomplete="email" required></div>
      <div class="field"><label for="phone">Phone *</label><input id="phone" name="phone" type="tel" autocomplete="tel" required></div>
      <div class="field"><label for="phone2">Confirm Phone *</label><input id="phone2" name="phone2" type="tel" required></div>
      <div class="field"><label for="zip">ZIP code *</label><input id="zip" name="zip" type="text" inputmode="numeric" autocomplete="postal-code" required></div>
      <fieldset><legend>Which service do you need? (select at least one) *</legend>
        <label><input type="checkbox" id="svc-cleaning" name="service" value="cleaning"> <span>Dryer Vent Cleaning</span></label>
        <label><input type="checkbox" id="svc-repair" name="service" value="repair"> <span>Repair</span></label>
        <label><input type="checkbox" id="svc-install" name="service" value="install"> <span>New Installation</span></label>
      </fieldset>
      <div class="field"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="5"></textarea></div>
      <button class="button" type="submit"><span>{esc(c['submit'])}</span>{ARROW}</button>
    </form>
  </div>
  <div><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), 'split')}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="button" href="%s"><span>Call %s</span>%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="outlets link-list">%s</ul>' % ''.join('<li><a class="outlet" href="%s"><i aria-hidden="true"></i><span>%s</span></a></li>' % (ctx.url(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="page-header">
  <div class="page-header-copy">
    <p class="label">Error 404</p>
    <h1>{esc(n['h1'])}</h1>
    <p class="lead">{esc(n['sub'])}</p>
    <p class="actions"><a class="button" href="{ctx.url('/')}"><span>Back to Home</span>{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
  </div>
  <div class="page-art">{spot('cap', 'l')}</div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']), 'split')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
