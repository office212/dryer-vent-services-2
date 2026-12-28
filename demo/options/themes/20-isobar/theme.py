"""ISOBAR: air pressure as contour lines. Crowded lines mean restricted, even lines mean clear. See DESIGN.md.

The helpers below are the system; every page is composed from them. Contour drawings come from isobar_contour.py and are
computed while the site is built, except the hero of the homepage, which script.js draws live.
"""
import functools
import math
import os
import sys
import zlib

from kit import *

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from isobar_contour import bump, paths  # noqa: E402

FONTS = 'https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Epilogue:wght@400..800&display=swap'
THEME_COLOR = '#eef0ea'
ARROW = '<svg class="arrow" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'

# ------------------------------------------------------------------ drawings
SYMBOLS = {   # plotting symbols, 32 x 32. Circles are air, squares are duct work, triangles are birds.
    'cleaning': '<circle cx="16" cy="16" r="11"/><path d="M16 5a11 11 0 0 1 0 22z" class="f"/>',
    'inspection': '<circle cx="16" cy="16" r="11"/><circle cx="16" cy="16" r="3.5" class="f"/>',
    'repairs': '<path d="M6 6h20v20H6z"/><path d="M6 26 26 6v20z" class="f"/>',
    'installations': '<path d="M6 6h20v20H6z"/><path d="M16 6v20M6 16h20"/>',
    'bird-nest': '<path d="M16 5 28 26H4z" class="f"/>',
    'bird-guard': '<path d="M16 5 28 26H4z"/><path d="M12 12v14M20 12v14M16 5v21"/>',
    'clear': '<circle cx="16" cy="16" r="11"/>',
    'square': '<path d="M7 7h18v18H7z"/>',
    'blocked': '<circle cx="16" cy="16" r="11"/><path d="m8.5 8.5 15 15M23.5 8.5l-15 15"/>',
}


def sym(name, cls=''):
    return '<svg class="sym %s" viewBox="0 0 32 32" width="32" height="32" aria-hidden="true">%s</svg>' % (cls, SYMBOLS[name])


def chart(f, w, h, cls='', cell=12, fit='xMidYMid slice', index=5, pid=''):
    """A contour drawing of the height field f(x, y), as decoration behind panels."""
    fine, heavy = paths(f, w, h, cell, index)
    i = ' id="%s"' % pid if pid else ''
    return ('<svg class="chart %s" viewBox="0 0 %d %d" preserveAspectRatio="%s" aria-hidden="true" focusable="false"><g%s><path d="%s"/>'
            '<path class="index" d="%s"/></g></svg>') % (cls, w, h, fit, i, fine, heavy)


def rect_dist(x, y, cx, cy, hw, hh):
    """Distance from a point to a rectangle (0 inside)."""
    return math.hypot(max(abs(x - cx) - hw, 0), max(abs(y - cy) - hh, 0))


@functools.lru_cache(maxsize=None)
def band(key):
    """The chart band of an inner page: its own weather, always the same for the same page."""
    s = zlib.crc32(key.encode())
    r = [((s >> k) & 255) / 255 for k in (0, 8, 16, 24)]
    a, b = 820 + 380 * r[0], 110 + 180 * r[1]
    c, e = 420 + 300 * r[2], 60 + 280 * r[3]

    def f(x, y):
        return (y / 44 + .9 * math.sin(x / (170 + 90 * r[1]) + 6 * r[2]) + .5 * math.sin(x / 110 - y / 150 + 6 * r[0])
                + (6 + 4 * r[3]) * bump(x, y, a, b, 150 + 60 * r[2], 95) - (3 + 3 * r[1]) * bump(x, y, c, e, 170, 110))
    return chart(f, 1440, 420, 'band-chart', 15)


@functools.lru_cache(maxsize=None)
def hero_chart():
    """The restricted state, for visitors without JavaScript (script.js draws the same field live)."""
    def f(x, y):
        return (y / 44 + .8 * math.sin(x / 230 + .6) + .45 * math.sin(x / 130 - y / 170)
                + 13 * bump(x + 14 * math.sin(y / 47), y + 12 * math.sin(x / 53), 1010, 330, 135, 118)
                - 5 * bump(x, y, 1270, 520, 170, 130) + 4 * bump(x, y, 700, 640, 230, 150))
    tint = ('<defs><radialGradient id="knot-tint" gradientUnits="userSpaceOnUse" cx="1010" cy="330" r="330"><stop offset=".5" stop-color="#e4572e"/>'
            '<stop offset="1" stop-color="#0f2f3a"/></radialGradient></defs>')
    return chart(f, 1440, 800, 'hero-static', 14).replace('<g>', tint + '<g stroke="url(#knot-tint)">', 1)


@functools.lru_cache(maxsize=None)
def flow_chart():
    return chart(lambda x, y: y / 40 + .75 * math.sin(x / 250) + .35 * math.sin(x / 137 + 1), 1440, 480, 'flow-chart', 20, index=0)


def fronts():
    """Three weather fronts along one line, ending in clear air."""
    W, y = 1328, lambda x: 62 - 20 * math.sin(x / 1328 * 6.6)
    seg = [(0, 440, 'warm'), (440, 884, 'mixed'), (884, 1262, 'cold')]
    out = ''
    for x0, x1, kind in seg:
        out += '<path class="front %s" d="M%s"/>' % (kind, ' L'.join('%d %.1f' % (x, y(x)) for x in range(x0, x1 + 1, 6)))
        for n, x in enumerate(range(x0 + 34, x1 - 14, 58)):
            ang = math.degrees(math.atan2(y(x + 4) - y(x - 4), 8))
            disc = kind == 'warm' or (kind == 'mixed' and n % 2 == 0)
            flip = 180 if kind == 'mixed' and not disc else 0
            out += '<path class="%s" transform="translate(%d %.1f) rotate(%.1f)" d="%s"/>' % (
                'disc' if disc else 'tooth', x, y(x), ang + flip, 'M-13 0a13 13 0 0 1 26 0z' if disc else 'M-13 0 0-18 13 0z')
    out += '<circle class="clear" cx="1284" cy="%.1f" r="20"/>' % y(1284)
    return '<svg class="fronts" viewBox="0 0 %d 116" aria-hidden="true">%s</svg>' % (W, out)


# ------------------------------------------------------------------ shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real navigation, main, footer, scripts."""
    nav = ''.join('<li><a href="%s"%s>%s</a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, "<script>document.documentElement.classList.add('js')</script>")}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
  <nav class="site-nav" id="site-nav" aria-label="Main"><ul>{nav}</ul>
    <p class="nav-foot">{book_link(ctx)}{call_link()}</p></nav>
  <a class="header-phone" href="{TEL}">{PHONE}</a>
  {book_link(ctx, 'Book', 'button small header-book')}
  <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-word">Menu</span><svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M2 7c5-3 7 3 11 1s5-2 9-1"/><path d="M2 12c5-3 7 3 11 1s5-2 9-1"/><path d="M2 17c5-3 7 3 11 1s5-2 9-1"/></svg></button>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="foot-brand"><a class="plate" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a><p>Staten Island, New York<br>Serving homes across the area</p></div>
    <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
    <div class="foot-touch"><h2>Get in touch</h2><ul>
      <li><a class="foot-phone" href="{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
  </div>
  <div class="wrap footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></div>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ pieces used on many pages
def book_link(ctx, label='Book Now', cls='button'):
    return '<a class="%s" href="%s">%s</a>' % (cls, ctx.url('/booking/'), esc(label))


def call_link(label='Call ' + PHONE, cls='button line'):
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s">%s%s</a>' % (ctx.url(href), esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span aria-hidden="true">/</span> '.join(parts)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra=''):
    """Top of every inner page: a chart band drawn for this page, a white panel with the page's h1, and its photo."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    return f'''<section class="page-header{' has-photo' if photo else ''}">
  {band(ctx.path or ctx.kind)}
  <div class="wrap">
    <div class="panel head-panel">
      {crumbs(ctx, trail)}
      {extra}
      <h1>{esc(h1)}</h1>
      {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {act}
    </div>
    {'<figure class="page-photo">%s</figure>' % ctx.img(photo, lazy=False) if photo else ''}
  </div>
</section>'''


def section(title, body, sid='', lead='', cls=''):
    return f'''<section class="section {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <div class="section-head"><h2>{esc(title)}</h2>{'<p class="lead">%s</p>' % lead if lead else ''}</div>
    <div class="section-body">{body}</div>
  </div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing band: even, cold lines. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="button" type="button" data-demo-book>%s</button>' % esc(btn)) if demo_book else book_link(ctx, btn)
    return f'''<section class="cta"{' id="%s"' % sid if sid else ''}>
  {flow_chart()}
  <div class="wrap">
    <h2>{esc(h2)}</h2>
    {'<p class="lead">%s</p>' % esc(p) if p else ''}
    <p class="actions">{first or b} <a class="button line" href="{TEL}">Call {PHONE}</a> <a class="button line" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary>%s</summary><div class="answer">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


BA_FIRST = ['ba15', 'ba16', 'ba13', 'ba07', 'ba01', 'ba18']     # the clearest pairs lead


def ba_field(cx, hw, hh, cy, gap, amp, sig, flat):
    """Closed contours crowd round the Before photo and die away before the After photo."""
    def f(x, y):
        d = rect_dist(x, y, cx, cy, hw, hh)
        return y / gap + flat * math.sin(x / 190 + .4) + amp * math.exp(-(d / sig) ** 1.35)
    return f


@functools.lru_cache(maxsize=None)
def ba_charts():
    return (chart(ba_field(430, 160, 240, 300, 46, 11, 105, .55), 1440, 600, 'ba-wide', 13)
            + chart(ba_field(103, 74, 116, 150, 30, 8, 34, .4), 390, 300, 'ba-phone', 7))


def before_after(ctx, d, lazy=True):
    """The 18 real jobs, one pair at a time. script.js swaps the pair; without it the first job stands."""
    pairs = BA_FIRST + [p for p in d['ba'] if p not in BA_FIRST]
    alt = d['ba_alt']
    return f'''<div class="ba" data-pairs="{','.join(pairs)}" role="group" aria-label="Before and after photos">
  {ba_charts()}
  <div class="ba-photos">
    <figure class="ba-shot before">{ctx.img({'src': pairs[0] + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}<figcaption>{sym('blocked')}<span>Before<small>Restricted</small></span></figcaption></figure>
    <figure class="ba-shot after">{ctx.img({'src': pairs[0] + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}<figcaption>{sym('clear')}<span>After<small>Clear</small></span></figcaption></figure>
  </div>
  <div class="ba-bar"><button type="button" class="round ba-prev" aria-label="Previous job">{ARROW}</button>
    <span class="ba-count" aria-live="polite">Job 1 of {len(pairs)}</span>
    <button type="button" class="round ba-next" aria-label="Next job">{ARROW}</button></div>
</div>'''


def review_item(r, cls=''):
    return '<figure class="review %s"><figcaption><b>%s</b><span>%s</span></figcaption><blockquote>%s</blockquote></figure>' % (
        cls, esc(reviewer(r)), esc(r['when']), esc(r['text']))


def review_list(rev, limit=None):
    """The observation log: real Google reviews in ruled rows."""
    return '<div class="reviews">%s</div>' % ''.join(review_item(r) for r in (rev['items'][:limit] if limit else rev['items']))


def stat_list(stats):
    """stats: (value, label) pairs. All are real figures from the live site."""
    return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (sym('clear'), ctx.rich(i)) for i in items)


def step_list(items):
    """Three steps as three weather fronts: warm, mixed, cold, and then clear air."""
    return '<div class="steps-wrap">%s<ol class="steps">%s</ol></div>' % (
        fronts(), ''.join('<li><h3>%s</h3><p>%s</p></li>' % (esc(s['h']), esc(s['p'])) for s in items))


def card_grid(ctx, items, eager=0):
    """Photo, title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card" href="%s"><span class="card-photo">%s</span><strong>%s</strong><span>%s</span></a>' % (ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']))
        for i, c in enumerate(items))


def area_groups(ctx, groups, skip=''):
    """The service areas in their two regions, as station lists. New York is plotted with circles, New Jersey with squares."""
    out = ''
    for g, s in zip(groups, ('clear', 'square')):
        links = ''.join('<li><a href="%s">%s%s</a></li>' % (ctx.url(c['href']), sym(s), esc(c['title'])) for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div><h3>%s</h3><ul>%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), links)
    return '<div class="area-groups">%s</div>' % out


# ------------------------------------------------------------------ homepage pieces
STATIONS = [(23, 20), (63, 14), (80, 47), (45, 47), (19, 74), (62, 80)]      # per cent of the plate


@functools.lru_cache(maxsize=None)
def station_chart():
    W, H = 800, 620

    def f(x, y):
        v = y / 150 + .6 * math.sin(x / 150 + y / 210)
        for i, (px, py) in enumerate(STATIONS):
            v += (5.2 + .5 * (i % 3)) * bump(x + 9 * math.sin(y / 38 + i), y + 9 * math.sin(x / 41 + i), px * W / 100, py * H / 100, 92, 74)
        return v
    base = chart(f, W, H, '', 11, 'none', pid='station-lines')
    return base + '<svg class="chart glow" viewBox="0 0 %d %d" preserveAspectRatio="none" aria-hidden="true"><use href="#station-lines"/></svg>' % (W, H)


def stations(ctx, rows):
    out = ''
    for i, (r, (x, y)) in enumerate(zip(rows, STATIONS)):
        slug = r['href'].strip('/').split('/')[-1]
        out += f'''<details name="stations"{' open' if i == 0 else ''} style="--x:{x}%;--y:{y}%">
      <summary>{sym(slug)}<h3>{esc(r['title'])}</h3></summary>
      <div class="station-panel"><a class="station-photo" href="{ctx.url(r['href'])}" tabindex="-1" aria-hidden="true">{ctx.img(dict(r['img'], alt=''))}</a>
        <div><p>{esc(r['desc'])}</p>{more_link(ctx, r['href'], r['title'])}</div></div>
    </details>'''
    return '<div class="stations"><div class="plate-chart">%s</div>%s</div>' % (station_chart(), out)


PLACES = {   # schematic positions on a 1200 x 640 chart
    'staten-island': (655, 478), 'brooklyn': (800, 392), 'queens': (905, 292), 'five-towns': (985, 470), 'monsey': (640, 150), 'upstate-ny': (500, 58),
    'lakewood': (395, 582), 'linden': (425, 440), 'clifton': (330, 312), 'edison': (235, 498), 'teaneck': (470, 262), 'fair-lawn': (345, 208)}


@functools.lru_cache(maxsize=None)
def area_lines():
    def f(x, y):
        v = y / 120 + .7 * math.sin(x / 170) + .5 * math.sin(y / 120 + x / 260)
        for i, (px, py) in enumerate(PLACES.values()):
            v += (4.1 + .5 * (i % 3)) * bump(x + 10 * math.sin(y / 44 + i), y + 8 * math.sin(x / 47), px, py, 88, 66)
        return v
    border = '<svg class="chart border" viewBox="0 0 1200 640" preserveAspectRatio="none" aria-hidden="true"><path d="M250-10C330 60 440 120 560 200S690 270 660 330 560 390 545 440 590 540 650 560 760 600 800 650"/></svg>'
    return chart(f, 1200, 640, '', 13, 'none') + border


def area_chart(ctx, groups):
    out = ''
    for g, s in zip(groups, ('clear', 'square')):
        items = ''
        for c in g['cards']:
            x, y = PLACES[c['href'].strip('/').split('/')[-1]]
            items += '<li style="--x:%.2f%%;--y:%.2f%%"><a href="%s">%s<span>%s</span></a></li>' % (x / 12, y / 6.4, ctx.url(c['href']), sym(s), esc(c['title']))
        out += '<div class="region %s"><div class="region-name"><h3>%s</h3><p>%s</p></div><ul>%s</ul></div>' % (
            'ny' if s == 'clear' else 'nj', esc(g['h2'].replace(' Service Zones', '')), esc(g['p']), items)
    return '<div class="area-chart">%s%s</div>' % (area_lines(), out)


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    by = {reviewer(r): r for r in bk['reviews']['items']}
    picked = [by[n] for n in ('Regina Iannizzotto', 'Hindy Garfinkel', 'jacob kasirer')]
    body = f'''<section class="hero" data-hero>
  {hero_chart()}
  <canvas aria-hidden="true"></canvas>
  <button class="knot" type="button" aria-label="Press and hold to clear the restricted air on the chart">
    <svg class="knot-mark" viewBox="0 0 64 64" width="64" height="64" aria-hidden="true"><circle class="base" cx="32" cy="32" r="24"/><circle class="progress" cx="32" cy="32" r="24" pathLength="1"/><path class="x" d="m24 24 16 16M40 24 24 40"/></svg>
    <span class="knot-tag"><b data-state>Restricted</b><span data-hint>Press and hold to clear</span></span>
  </button>
  <div class="wrap">
    <div class="panel hero-panel">
      <h1>{esc(h['h1'])}</h1>
      <p class="lead">{esc(h['sub'])}</p>
      <p class="actions">{book_link(ctx)} {call_link()}</p>
    </div>
    <dl class="legend">
      <div class="crowded"><dt><svg viewBox="0 0 56 28" width="56" height="28" aria-hidden="true"><path d="M0 7c18 0 18 4 28 4s10-4 28-4M0 11c18 0 18 2 28 2s10-2 28-2M0 17c18 0 18-2 28-2s10 2 28 2M0 21c18 0 18-4 28-4s10 4 28 4"/></svg>Crowded lines</dt><dd>Restricted</dd></div>
      <div class="even"><dt><svg viewBox="0 0 56 28" width="56" height="28" aria-hidden="true"><path d="M0 4c14-3 28 3 56 0M0 14c14-3 28 3 56 0M0 24c14-3 28 3 56 0"/></svg>Even lines</dt><dd>Clear</dd></div>
    </dl>
  </div>
</section>
<ul class="trust wrap">{''.join('<li>%s</li>' % esc(t) for t in h['trust'])}</ul>
{section(si['h1'], stations(ctx, si['rows']), 'services', esc(si['sub']), 'home-services')}
<section class="section home-work" id="work">
  <div class="wrap section-head"><h2>Before and After</h2>{more_link(ctx, '/gallery/', 'See more photos')}</div>
  {before_after(ctx, d)}
</section>
{section(cl['process']['h2'], step_list(cl['process']['steps']), 'process', esc(cl['process']['p']), 'home-process')}
<section class="section home-about" id="about">
  <div class="wrap">
    <figure class="van">{ctx.img(ab['img'])}</figure>
    <div class="panel about-panel">
      <h2>{esc(ab['h1'])}</h2>
      <p>{ctx.rich(ab['story'][1])}</p>
      {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
      {more_link(ctx, '/about/', 'About us')}
    </div>
    {check_list(ctx, ab['way']['list'])}
  </div>
</section>
<section class="section home-reviews" id="reviews">
  <div class="wrap">
    <div class="score"><h2>{esc(bk['reviews']['h2'])}</h2>
      <p class="score-n"><b>{esc(bk['reviews']['score'])}</b><span>{esc(bk['reviews']['count'])}</span></p>
      {more_link(ctx, '/reviews/', 'Read all reviews')}</div>
    <div class="reviews"><p class="log-name">Observations</p>{review_item(by['Jacob Friedman'], 'first')}{''.join(review_item(r) for r in picked)}</div>
  </div>
</section>
{section(ai['h1'], area_chart(ctx, ai['groups']), 'areas', esc(ai['sub']), 'home-areas')}
{section('Frequently Asked Questions', '<p class="log-name">Legend &amp; notes</p>' + faq_list(ctx, h['faq'], 'home-faq') + more_link(ctx, '/faq/', 'View all FAQs'), 'faq', '', 'home-faq side')}
{cta(ctx, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section"><div class="wrap">{card_grid(ctx, si['rows'], eager=3)}</div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why)}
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
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']))}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'))}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']))}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']))}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
<section class="section"><div class="wrap">{card_grid(ctx, ax['cards'], eager=3)}</div></section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}], a['box'] = h3, p, btn,
    a['related'] = [{href, title}], a['final'] = h2, p."""
    parts, first_img = [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append('<figure>%s</figure>' % ctx.img(b['img'], lazy=not first_img))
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
    related = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(r['href']), esc(r['title'])) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False) + f'''
<div class="wrap article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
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
<section class="section"><div class="wrap">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</div></section>
<section class="section story"><div class="wrap">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx))}
{section(ab['details']['h2'], rows)}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="section"><div class="wrap">{faq_list(ctx, f['items'], 'faq')}</div></section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="button" href="%s">Contact Us</a>' % ctx.url('/contact/'))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="section"><div class="wrap"><div class="gallery">{figs}</div></div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="button small">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="button" href="%s" target="_blank" rel="noopener">%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']))
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="section"><div class="wrap">{stat_list(r['stats'])}</div></section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    places = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header">
  {band('booking/')}
  <div class="wrap"><div class="panel head-panel">
  {crumbs(ctx, [('', 'Book Online')])}
  <h1>{esc(b['h1'])}</h1>
  <p class="lead">{esc(b['promise'])}</p>
  <p class="actions"><button class="button" type="button" data-demo-book>{esc(b['btn'])}</button> {call_link()} <a class="button line" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
  <p class="note">{esc(b['note'])}</p>
  <p class="note"><span aria-hidden="true">★★★★★</span> {esc(b['rating'])}</p>
  </div></div>
</section>
<ul class="trust wrap">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']))}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<p>Proudly serving</p><ul class="trust">%s</ul>' % places, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')))}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']))}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="section"><div class="wrap contact">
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
      <button class="button" type="submit">{esc(c['submit'])}</button>
    </form>
  </div>
  <div><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</div></section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']))}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="button" href="%s">Call %s</a>' % (TEL, PHONE))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="page-header">
  {band('404')}
  <div class="wrap"><div class="panel head-panel">
  <p class="label">Error 404</p>
  <h1>{esc(n['h1'])}</h1>
  <p class="lead">{esc(n['sub'])}</p>
  <p class="actions"><a class="button" href="{ctx.url('/')}">Back to Home</a> {more_link(ctx, '/services/', 'View Services')}</p>
  </div></div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
