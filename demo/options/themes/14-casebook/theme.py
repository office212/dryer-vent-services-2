"""CASEBOOK: the site as a photographer's working table. Film carries the pictures, paper carries the words,
yellow grease pencil points. Read DESIGN.md first: every helper below is one of its components.

build.py calls one function per page type: page_home(ctx, d) ... page_404(ctx, d).
"""
from kit import *
import re as _re

FONTS = ('https://fonts.googleapis.com/css2?family=Antonio:wght@600;700&family=Courier+Prime:wght@400;700'
         '&family=Literata:ital,wght@0,400;0,600;1,400&display=swap')
THEME_COLOR = '#0f0f10'
# the reveal effects hang on html.js, set before the first paint so nothing flashes
JS_FLAG = '<script>document.documentElement.className += " js";</script>\n'


# ------------------------------------------------------------------ drawn marks (SVG; never a handwriting font)
def _svg(cls, box, inner, more=''):
    return '<svg class="%s" viewBox="%s" aria-hidden="true" focusable="false"%s>%s</svg>' % (cls, box, ' ' + more if more else '', inner)


GREASE = 'filter="url(#grease)"'
ARROW = _svg('arrow', '0 0 40 20', '<path d="M2 10.6C11 9.3 23 11.5 36.5 9.9"/><path d="M28 3.6 37.2 9.9 28.6 16.6"/>')
TICK = _svg('tick', '0 0 24 24', '<path class="tick-dab" d="M3.2 9.4C6 3.4 16.6 2 20.8 7c3.4 4.6-.2 13.6-7.6 14.8C6.4 22.8 1 16 3.2 9.4Z"/>'
            '<path class="tick-stroke" pathLength="1" d="M5 13.2c2.2 1.8 3.8 4 5.2 6.8C12.6 13.6 16 8 21.4 3.4"/>')
CROSS = _svg('cross', '0 0 24 24', '<path d="M5 5.4C10 10 15 15.4 19.4 19"/><path d="M19 4.6C14.4 9.6 9 15 4.6 19.4"/>')
BARS = _svg('bars', '0 0 24 24', '<path d="M3.5 6.6C9 6 15 6.9 20.5 6.2"/><path d="M3.5 12.2c5.4-.5 11.4.4 17-.2"/><path d="M3.5 17.8c5.6-.6 11.2.3 17-.3"/>')
_STAR = '<path d="M12 2.4l2.5 6.6 7 .4-5.5 4.4 1.9 6.8-5.9-3.9-5.9 3.9 1.9-6.8L2.5 9.4l7-.4z"/>'
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (_svg('star', '0 0 24 24', _STAR) * 5)
# the ring that is drawn round one pair of frames on a contact sheet
RING = _svg('mark mark--ring', '0 0 200 200', '<path pathLength="1" d="M60 17C92 6 150 4 178 22c22 16 20 128 6 152-14 22-124 26-158 10C2 170 2 56 16 32 28 12 76 3 126 10"/>',
            'preserveAspectRatio="none" data-draw ' + GREASE)
CLIP = _svg('clip', '0 0 28 72', '<path d="M9 18v34a5 5 0 0 0 10 0V12a8 8 0 0 0-16 0v44a11 11 0 0 0 22 0V20"/>')
GRIP = _svg('grip', '0 0 24 24', '<path d="M9.5 6.5 4 12l5.5 5.5M14.5 6.5 20 12l-5.5 5.5"/>')
LEADER = _svg('leader', '0 0 200 300', '<circle cx="100" cy="150" r="78"/><circle cx="100" cy="150" r="64"/><path d="M100 40v220M8 150h184"/>',
              'preserveAspectRatio="xMidYMid slice"')
_NUM = {1: 'M24 22 33 14v36', 2: 'M22 22c2-11 20-11 19 2-1 10-14 16-19 26l23-1',
        3: 'M22 17c8-6 21-3 18 6-2 6-9 8-12 8 8 0 16 4 14 12-2 9-16 9-22 3'}


def numeral(n):
    """A grease-pencil numeral in a rough circle (1 to 3), for the frames of a sequence."""
    return _svg('mark mark--num', '0 0 64 64', '<path pathLength="1" d="M34 5c18 1 26 15 24 29-2 16-16 26-30 24C12 55 4 42 6 28 8 14 20 4 38 6"/>'
                '<path pathLength="1" d="%s"/>' % _NUM[n], 'data-draw ' + GREASE)


DEFS = ('<svg class="defs" width="0" height="0" aria-hidden="true" focusable="false"><defs>'
        '<filter id="grease" x="-8%" y="-8%" width="116%" height="116%">'
        '<feTurbulence type="fractalNoise" baseFrequency=".9" numOctaves="2" seed="4" result="n"/>'
        '<feDisplacementMap in="SourceGraphic" in2="n" scale="2.6" xChannelSelector="R" yChannelSelector="G" result="d"/>'
        '<feTurbulence type="fractalNoise" baseFrequency=".5 1.1" numOctaves="2" seed="9" result="g"/>'
        '<feColorMatrix in="g" type="matrix" values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 -2.6 2.2" result="m"/>'
        '<feComposite in="d" in2="m" operator="in"/>'
        '</filter></defs></svg>')


# ------------------------------------------------------------------ the shell
def layout(ctx, d, meta, body, current=''):
    """The whole document: head, header with the real logo and navigation, main, footer, dock, print viewer, scripts."""
    nav = ''.join('<li><a href="%s"%s>%s</a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    hours = d['about']['details']['rows'][0]
    hours_lines = ''.join('<span>%s</span>' % esc(x.strip()) for x in hours[1].split('·'))
    edge = '<span>Dryer Vent Services</span><span>Cleaning - Repairs - Installations</span>' * 8
    alt = d['ba_alt']
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, JS_FLAG)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
{DEFS}
<header class="site-header">
  <div class="header-in">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-word">Menu</span><span class="menu-icon">{BARS}{CROSS}</span></button>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul>{nav}</ul>
      <div class="nav-foot">{book_link(ctx)}{call_link()}</div>
    </nav>
    <div class="header-actions">
      <a class="header-phone" href="{TEL}">{PHONE}</a>
      {book_link(ctx, 'Book Now', 'btn btn--small')}
    </div>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer on-film">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="plate" href="{ctx.url('/')}">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
      <p>Staten Island, New York<br>Serving homes across the area</p>
    </div>
    <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
    <div class="footer-contact"><h2>Get in touch</h2><ul>
      <li><a href="{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul>
      <p class="footer-hours"><b>{esc(hours[0])}</b>{hours_lines}</p>
    </div>
  </div>
  <div class="leader-strip" aria-hidden="true"><p>{edge}</p></div>
  <p class="wrap footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
</footer>
<div class="dock">
  <button class="dock-menu" type="button" aria-expanded="false" aria-controls="site-nav">{BARS}<span>Menu</span></button>
  <a class="dock-call" href="{TEL}">Call</a>
  <a class="dock-book" href="{ctx.url('/booking/')}"><span>Book Now</span>{ARROW}</a>
</div>
<dialog class="viewer" id="viewer" aria-label="Photo" data-pairs="{','.join(d['ba'])}" data-alt-before="{esc(alt['before'])}" data-alt-after="{esc(alt['after'])}">
  <div class="viewer-in">
    <figure class="print viewer-print">
      <div class="compare">
        <span class="chip chip--before">Before</span><span class="chip chip--after">After</span>
        <input class="compare-range" type="range" min="0" max="100" value="50" step="0.5" aria-label="Slide between the before and after photo">
        <span class="compare-line" aria-hidden="true"><span class="compare-grip">{GRIP}</span></span>
      </div>
      <figcaption class="print-cap"><span class="viewer-count" aria-live="polite"></span><span class="viewer-hint">Drag to compare</span></figcaption>
    </figure>
    <div class="viewer-tools">
      <button type="button" class="tool tool--back viewer-prev" aria-label="Previous job">{ARROW}</button>
      <button type="button" class="tool viewer-next" aria-label="Next job">{ARROW}</button>
      <button type="button" class="tool tool--word viewer-close">Close</button>
    </div>
  </div>
</dialog>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ buttons and links
def book_link(ctx, label='Book Now', cls='btn'):
    return '<a class="%s" href="%s"><span>%s</span>%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def demo_book(label, cls='btn'):
    """The booking page's main button: the demo guard answers it, nothing is booked."""
    return '<button class="%s" type="button" data-demo-book><span>%s</span>%s</button>' % (cls, esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='btn btn--line'):
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, esc(label))


def wa_link(href=WA, cls='btn btn--line'):
    return '<a class="%s" href="%s" target="_blank" rel="noopener">Chat on WhatsApp</a>' % (cls, esc(href))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span class="crumb-sep" aria-hidden="true">/</span> '.join(parts)


# ------------------------------------------------------------------ film: cells, strips, contact sheets
def pair_frames(ctx, d, pairs, eager=0, ring=None, wide_from=None):
    """Film cells for before/after jobs: two frames per job, numbered like the edge print of a roll (7 and 7A).
    eager: how many frames load at once. wide_from: frames from this index on are hidden on phones (the script
    switches them to eager on wide screens only). ring: the pair that gets the grease-pencil ring."""
    total, out, k = len(d['ba']), [], 0
    for p in pairs:
        n = d['ba'].index(p) + 1
        for side in ('before', 'after'):
            alt = d['ba_alt'][side] if n == 1 else 'Job %d of %d, %s' % (n, total, side)
            src = '%s-%s.webp' % (p, side)
            lazy = k >= eager
            img = ctx.img({'src': src, 'alt': alt}, '', lazy, 'data-wide-eager' if lazy and wide_from is not None else '')
            mark = RING if (ring == p and side == 'before') else ''
            out.append('<li%s><a class="frame" href="%s" data-pair="%s" data-side="%s">'
                       '<span class="edge edge-num" aria-hidden="true">%d%s</span><span class="frame-pic">%s</span>'
                       '<span class="edge edge-word" aria-hidden="true">%s</span>%s</a></li>' % (
                           ' class="wide-only"' if wide_from is not None and k >= wide_from else '',
                           ctx.pic(src), p, side, n, 'A' if side == 'after' else '', img, side.capitalize(), mark))
            k += 1
    return ''.join(out)


def photo_frames(ctx, figs, group='photos', eager=0, start=1, wide_from=None):
    """Film cells for single job photos. figs: records with img {src, alt, w, h} and an optional caption (cap)."""
    out = []
    for i, f in enumerate(figs):
        im = f['img'] if 'img' in f else f
        cap = f.get('cap') or im.get('alt', '')
        lazy = i >= eager
        img = ctx.img(im, '', lazy, 'data-wide-eager' if lazy and wide_from is not None else '')
        out.append('<li%s><a class="frame" href="%s" data-group="%s" data-caption="%s">'
                   '<span class="edge edge-num" aria-hidden="true">%d</span><span class="frame-pic">%s</span></a></li>' % (
                       ' class="wide-only"' if wide_from is not None and i >= wide_from else '',
                       ctx.pic(im['src']), esc(group), esc(cap), start + i, img))
    return ''.join(out)


def sheet(cells, head='', foot='', loupe=True, cls=''):
    """A contact sheet: strips of film cells (six to a row, four on phones), an optional typed paper header and footer.
    The loupe works on every sheet that has data-loupe."""
    return ('<div class="sheet %s"%s><div class="sheet-body">%s<ul class="strip">%s</ul></div>%s</div>' % (
        cls, ' data-loupe' if loupe else '', '<ul class="sheet-head">%s</ul>' % head if head else '', cells,
        '<div class="sheet-foot">%s</div>' % foot if foot else ''))


def band(ctx, d, n=6):
    """The band of job frames in a page header: six real gallery photos, a different run on every page."""
    figs = d['gallery']['figs']
    seed = sum(ord(c) for c in (ctx.path or ctx.kind))
    picks = [figs[(seed + i * 7) % len(figs)] for i in range(n)]
    return sheet(photo_frames(ctx, picks, 'band', eager=4, wide_from=4), cls='sheet--band')


# ------------------------------------------------------------------ pieces used on many pages
def page_header(ctx, d, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', strip=True):
    """Top of every inner page, on film: breadcrumb, the page's h1, its intro, a print where the live page has a photo,
    and a band of job frames."""
    size = ' h1--long' if len(h1) > 46 else (' h1--mid' if len(h1) > 26 else '')
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    pic = '<figure class="print page-print">%s</figure>' % ctx.img(photo, lazy=False) if photo else ''
    return f'''<section class="page-header on-film{' has-print' if photo else ''}">
  <div class="wrap page-header-grid">
    <div class="page-header-copy">
      {crumbs(ctx, trail)}
      <h1 class="page-title{size}">{esc(h1)}</h1>
      {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {extra}{act}
    </div>
    {pic}
  </div>
  {'<div class="wrap">%s</div>' % band(ctx, d) if strip else ''}
</section>'''


def section(title, body, sid='', lead='', cls='', tone='paper'):
    return f'''<section class="section on-{tone} {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <header class="sec-head"><h2>{esc(title)}</h2>{'<p class="lead">%s</p>' % lead if lead else ''}</header>
    {body}
  </div>
</section>'''


def plain_section(body, cls='', tone='paper'):
    return '<section class="section on-%s %s"><div class="wrap">%s</div></section>' % (tone, cls, body)


def cta(ctx, h2, p='', btn='Book Now', first=None, demo=False, sid=''):
    """The closing band: grease yellow, like the film carton. On the booking page the button is the demo-safe one."""
    b = demo_book(btn, 'btn btn--ink') if demo else book_link(ctx, btn, 'btn btn--ink')
    return f'''<section class="closing"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <h2>{esc(h2)}</h2>
    {'<p class="lead">%s</p>' % esc(p) if p else ''}
    <p class="actions">{first or b} <a class="btn btn--line" href="{TEL}">Call {PHONE}</a> <a class="more" href="{WA}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
  </div>
</section>'''


def faq_list(ctx, items, name, open_all=False):
    """Typed questions and answers."""
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details class="qa"%s><summary><span class="qa-q" aria-hidden="true">Q.</span><span class="qa-text">%s</span></summary>'
                   '<div class="answer"><span class="qa-a" aria-hidden="true">A.</span>%s</div></details>' % (
                       ' open' if (open_all or i == 0) else '', esc(it['q']), ans))
    return '<div class="faq" data-faq="%s">%s</div>' % (esc(name), ''.join(out))


def compare_inner(ctx, before, after, lazy=True):
    return (f'''{ctx.img(after, 'compare-after', lazy)}<span class="compare-clip">{ctx.img(before, 'compare-before', lazy)}</span>'''
            f'''<span class="chip chip--before">Before</span><span class="chip chip--after">After</span>'''
            f'''<input class="compare-range" type="range" min="0" max="100" value="50" step="0.5" aria-label="Slide between the before and after photo">'''
            f'''<span class="compare-line" aria-hidden="true"><span class="compare-grip">{GRIP}</span></span>''')


def before_after(ctx, d, lazy=True):
    """A print with the before/after divider over the 18 real jobs. script.js moves the divider and changes the job."""
    first, alt = d['ba'][0], d['ba_alt']
    inner = compare_inner(ctx, {'src': first + '-before.webp', 'alt': alt['before']}, {'src': first + '-after.webp', 'alt': alt['after']}, lazy)
    return f'''<div class="proof" data-proof data-pairs="{','.join(d['ba'])}">
  <figure class="print proof-print">
    <div class="compare" data-compare>{inner}</div>
    <figcaption class="print-cap"><span class="proof-count" aria-live="polite">Job 1 of {len(d['ba'])}</span>
      <span class="proof-nav"><button type="button" class="tool tool--back proof-prev" aria-label="Previous job">{ARROW}</button><button type="button" class="tool proof-next" aria-label="Next job">{ARROW}</button></span></figcaption>
  </figure>
</div>'''


def index_card(r):
    """One real Google review, typed on an index card."""
    return ('<figure class="index-card"><figcaption><b>%s</b><span>%s</span></figcaption><blockquote>%s</blockquote>'
            '<p class="index-card-foot"><span>Google</span>%s</p></figure>') % (esc(reviewer(r)), esc(r['when']), esc(r['text']), STARS)


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page) as index cards laid out on the table."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="reviews">%s</div>' % ''.join(index_card(r) for r in items)


def review_stack(rev):
    """The same cards as a stack to flick through: drag the top one away, or use the buttons / arrow keys."""
    n = len(rev['items'])
    return (f'''<div class="stack-wrap"><div class="stack" data-stack tabindex="0" role="group" aria-roledescription="carousel" aria-label="Customer Reviews">{''.join(index_card(r) for r in rev['items'])}</div>'''
            f'''<p class="stack-tools"><button type="button" class="tool tool--back stack-prev" aria-label="Previous review">{ARROW}</button>'''
            f'''<span class="stack-count" aria-live="polite">1 / {n}</span>'''
            f'''<button type="button" class="tool stack-next" aria-label="Next review">{ARROW}</button></p></div>''')


def stat_list(stats):
    """stats: (value, label) pairs, stamped in red ink. All are real figures from the live site."""
    return '<dl class="stamps">%s</dl>' % ''.join('<div class="stamp"><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="typed-list typed-list--checks">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (TICK, ctx.rich(i)) for i in items)


def step_list(items):
    return '<ol class="steps">%s</ol>' % ''.join('<li>%s<h3>%s</h3><p>%s</p></li>' % (numeral(i + 1) if i < 3 else '', esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def card_grid(ctx, items, eager=0, kind='wide', count=True, heading='strong'):
    """Assignment cards: an index card with its print clipped on. kind 'tall' = portrait job print beside the text
    (services), 'wide' = landscape picture on top (areas, articles)."""
    n, out = len(items), []
    for i, c in enumerate(items):
        no = '<p class="card-no">%d/%d</p>' % (i + 1, n) if count else ''
        out.append(f'''<li><a class="card card--{kind}" href="{ctx.url(c['href'])}">
  <div class="card-print">{ctx.img(c['img'], lazy=i >= eager)}{CLIP}</div>
  <div class="card-body">{no}<{heading} class="card-title"><span>{esc(c['title'])}</span></{heading}><p class="card-desc">{esc(c['desc'])}</p>{ARROW}</div>
</a></li>''')
    return '<ul class="cards cards--%s">%s</ul>' % (kind, ''.join(out))


def area_groups(ctx, groups, skip='', notes=False):
    """The twelve service areas in their two groups: a typed locations list with ticks."""
    out = ''
    for g in groups:
        links = ''.join('<li><a href="%s">%s<span>%s</span>%s</a></li>' % (ctx.url(c['href']), TICK, esc(c['title']), ARROW)
                        for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        note = '<p class="loc-note">%s</p>' % esc(g['p']) if notes else ''
        out += '<div class="loc"><h3>%s</h3>%s<ul class="typed-list typed-list--links">%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), note, links)
    return '<div class="locs">%s</div>' % out


def link_list(ctx, links):
    return '<ul class="typed-list typed-list--links link-list">%s</ul>' % ''.join(
        '<li><a href="%s">%s<span>%s</span>%s</a></li>' % (ctx.url(l['href']), TICK, esc(l['title']), ARROW) for l in links)


def reel(ctx, title, lead, steps, photos):
    """One big strip: a title frame, then one frame per step, each with its typed caption slip (home: the process)."""
    cells = ''
    for i, (s, im) in enumerate(zip(steps, photos)):
        cells += f'''<li class="reel-cell">
  <a class="frame" href="{ctx.pic(im['src'])}" data-group="reel" data-caption="{esc(im.get('alt', ''))}"><span class="edge edge-num" aria-hidden="true">{i + 1}</span><span class="frame-pic">{ctx.img(im)}</span>{numeral(i + 1)}</a>
  <div class="reel-cap"><h3>{esc(s['h'])}</h3><p>{esc(s['p'])}</p></div>
</li>'''
    return f'''<div class="reel">
  <div class="reel-cell reel-cell--title">
    <div class="frame frame--title"><span class="edge edge-num" aria-hidden="true">0</span><div class="frame-pic">{LEADER}<h2>{esc(title)}</h2></div></div>
    <div class="reel-cap reel-cap--lead"><p>{esc(lead)}</p></div>
  </div>
  <ol class="reel-steps">{cells}</ol>
</div>'''


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    w = h['h1'].split()
    h1 = ' '.join('<span>%s</span>' % esc(x) for x in (' '.join(w[:2]), ' '.join(w[2:4]), ' '.join(w[4:])) if x)
    # six strong pairs in job order; the phone shows the first four
    cells = pair_frames(ctx, d, ['ba01', 'ba07', 'ba13', 'ba15', 'ba16', 'ba18'], eager=6, ring='ba07', wide_from=8)
    hero_sheet = sheet(cells, head=''.join('<li>%s</li>' % esc(t) for t in h['trust']),
                       foot='<p>Choose a frame to enlarge it.</p>' + more_link(ctx, '/gallery/', 'See more photos'), cls='sheet--hero')

    service_cards = ''
    for i, c in enumerate(si['rows']):
        service_cards += f'''<li><a class="card card--tall" href="{ctx.url(c['href'])}">
  <div class="card-print">{ctx.img(c['img'])}{CLIP}</div>
  <div class="card-body"><p class="card-no">{i + 1}/{len(si['rows'])}</p><h3 class="card-title"><span>{esc(c['title'])}</span></h3><p class="card-desc">{esc(c['desc'])}</p>{ARROW}</div>
</a></li>'''

    by_src = dict((f['img']['src'], f['img']) for f in d['gallery']['figs'])
    step_photos = [si['rows'][3]['img'], by_src['g-38.webp'], by_src['g-11.webp']]

    stamps = stat_list([(n['value'], n['label']) for n in ab['numbers']])
    faq = ''.join('<div class="qa-col"><h3><span class="qa-q" aria-hidden="true">Q.</span>%s</h3>%s</div>' % (
        esc(it['q']), ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])) for it in h['faq'])

    body = f'''<section class="hero on-film">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <h1>{h1}</h1>
      <p class="hero-sub">{esc(h['sub'])}</p>
      <p class="actions">{book_link(ctx)} {call_link()}</p>
      <a class="hero-rating" href="#reviews">{STARS}<span>{esc(bk['rating'])}</span></a>
    </div>
    <div class="hero-sheet">{hero_sheet}</div>
  </div>
</section>

<section class="section on-paper services" id="services">
  <div class="wrap">
    <header class="sec-head sec-head--split"><h2>What We Do</h2>
      <div class="sec-side"><p class="lead">{esc(si['sub'])}</p>{more_link(ctx, '/services/', 'View All Services')}</div></header>
    <ul class="cards cards--tall">{service_cards}</ul>
  </div>
</section>

<section class="section on-film process" id="process">
  <div class="wrap">{reel(ctx, cl['process']['h2'], cl['process']['p'], cl['process']['steps'], step_photos)}</div>
</section>

<section class="section on-paper about" id="about">
  <div class="wrap about-grid">
    <div class="about-visual">
      <figure class="van"><div class="print print--van">{ctx.img(ab['img'])}</div>
        <figcaption class="label">{esc(ab['card']['h3'])}. {esc(ab['card']['p'])}</figcaption></figure>
      {stamps}
    </div>
    <div class="about-copy">
      <h2>{esc(ab['h1'])}</h2>
      <p class="lead">{esc(ab['sub'])}</p>
      <p>{ctx.rich(ab['story'][1])}</p>
      {check_list(ctx, ab['way']['list'])}
      {more_link(ctx, '/about/', ab['h1'])}
    </div>
  </div>
</section>

<section class="section on-film reviews-home" id="reviews">
  <div class="wrap reviews-grid">
    <div class="reviews-copy">
      <h2>Customer Reviews</h2>
      <p class="score"><b>{esc(rv['stats'][0][0])}</b><span>{STARS}<span>{esc(rv['stats'][0][1])}</span><span>{esc(bk['reviews']['count'])}</span></span></p>
      <p class="lead">{esc(bk['reviews']['p'])}</p>
      {more_link(ctx, '/reviews/', 'Read All Reviews')}
    </div>
    {review_stack(bk['reviews'])}
  </div>
</section>

<section class="section on-paper faq-home" id="faq">
  <div class="wrap">
    <header class="sec-head sec-head--split"><h2>Frequently Asked Questions</h2>
      <div class="sec-side"><p class="lead">Common questions about dryer vent maintenance.</p>{more_link(ctx, '/faq/', 'View All FAQs')}</div></header>
    <div class="qa-cols">{faq}</div>
  </div>
</section>

<section class="section on-film areas-home" id="areas">
  <div class="wrap areas-grid">
    <header class="sec-head"><h2>{esc(ai['h1'])}</h2><p class="lead">{esc(ai['sub'])}</p></header>
    {area_groups(ctx, ai['groups'], notes=True)}
  </div>
</section>
{cta(ctx, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, d, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, d, [('', 'Services')], si['h1'], si['sub']) + f'''
{plain_section(card_grid(ctx, si['rows'], eager=3, kind='tall'), 'services')}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'proof-section', 'film')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, d, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = '<div class="prose">%s</div>' % ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, d, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why)}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), '', 'film')}
{section(d['services_index']['h1'], card_grid(ctx, others[:3], kind='tall', count=False) + '<p class="sec-more">%s</p>' % more_link(ctx, '/services/', 'View All Services'))}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, d, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p'])) for i, g in enumerate(ai['groups']))
    body = page_header(ctx, d, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, d, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="label">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, d, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']))}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', '', 'film')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']))}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']), '', '', '', 'film')}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, d, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, d, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
{plain_section(card_grid(ctx, ax['cards'], eager=3, count=False))}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, d, ax['meta'], body, '/articles/')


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
    related = ''.join('<li><a href="%s">%s<span>%s</span>%s</a></li>' % (ctx.url(r['href']), TICK, esc(r['title']), ARROW) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = page_header(ctx, d, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False, strip=False) + f'''
<div class="section on-paper article">
  <div class="wrap article-layout">
    <article class="prose">{''.join(parts)}</article>
    <aside class="article-aside">
      <div class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
      {'<nav class="aside-more" aria-label="Keep reading"><h2>Keep Reading</h2><ul class="typed-list typed-list--links">%s</ul></nav>' % related if related else ''}
    </aside>
  </div>
</div>
{cta(ctx, fin['h2'], fin['p'])}'''
    return layout(ctx, d, a['meta'], body, '/articles/')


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
    body = page_header(ctx, d, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
{plain_section(stat_list([(n['value'], n['label']) for n in ab['numbers']]), 'section--tight')}
{plain_section('<div class="prose story">%s<p class="callout"><strong>%s</strong> %s</p></div>' % (story, esc(ab['card']['h3']), esc(ab['card']['p'])), 'section--tight')}
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', '', 'film')}
{section(ab['details']['h2'], rows)}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, d, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, d, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
{plain_section(faq_list(ctx, f['items'], 'faq'), 'faq-page')}
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="btn btn--ink" href="%s"><span>Contact Us</span>%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, d, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """All 44 real job photos as contact sheets of twelve, then the 18 before/after jobs. Every frame opens in the print viewer."""
    g = d['gallery']
    figs, sheets = g['figs'], ''
    for i in range(0, len(figs), 12):
        sheets += sheet(photo_frames(ctx, figs[i:i + 12], 'gallery', eager=6 if i == 0 else 0, start=i + 1), cls='sheet--gallery')
    pairs = ''
    for i in range(0, len(d['ba']), 6):
        pairs += sheet(pair_frames(ctx, d, d['ba'][i:i + 6]), cls='sheet--gallery')
    body = page_header(ctx, d, [('', 'Gallery')], g['h1'], g['sub'], actions=False, strip=False) + f'''
<section class="section on-film gallery"><div class="wrap">{sheets}</div></section>
{section('Before and After', pairs, '', 'Drag the slider to see the difference.', 'gallery', 'film')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, d, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="btn btn--ink" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, d, [('', 'Reviews')], r['h1'], r['sub']) + f'''
{plain_section(stat_list(r['stats']), 'section--tight')}
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), '', 'film')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, d, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    served = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header on-film">
  <div class="wrap page-header-grid">
    <div class="page-header-copy">
      {crumbs(ctx, [('', 'Book Online')])}
      <h1 class="page-title h1--mid">{esc(b['h1'])}</h1>
      <p class="lead">{esc(b['promise'])}</p>
      <p class="actions">{demo_book(b['btn'])} {call_link()} <a class="more" href="{esc(b['wa'])}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
      <p class="note">{esc(b['note'])}</p>
      <p class="note rating">{STARS} {esc(b['rating'])}</p>
      <ul class="typed-list typed-list--checks">{''.join('<li>%s<span>%s</span></li>' % (TICK, esc(x)) for x in b['assurances'])}</ul>
    </div>
  </div>
  <div class="wrap">{band(ctx, d)}</div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'proof-section', 'film')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']))}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="served"><p>Proudly serving</p><ul>%s</ul></div>' % served, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')), '', 'film')}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']))}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo=True)}'''
    return layout(ctx, d, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, d, [('', 'Contact')], c['h1'], '', actions=False, strip=False) + f'''
<section class="section on-paper contact">
  <div class="wrap contact-grid">
    <div class="contact-form">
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
        <button class="btn" type="submit"><span>{esc(c['submit'])}</span>{ARROW}</button>
      </form>
    </div>
    <div class="contact-ways"><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, d, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, d, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), '', 'film')}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="btn btn--ink" href="%s"><span>Call %s</span>%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, d, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    body = f'''<section class="page-header on-film">
  <div class="wrap page-header-grid">
    <div class="page-header-copy">
      <p class="label">Error 404</p>
      <h1 class="page-title h1--mid">{esc(n['h1'])}</h1>
      <p class="lead">{esc(n['sub'])}</p>
      <p class="actions"><a class="btn" href="{ctx.url('/')}"><span>Back to Home</span>{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
    </div>
  </div>
  <div class="wrap">{band(ctx, d)}</div>
</section>
{section(n['popular']['h2'], link_list(ctx, n['popular']['links']), '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, d, n['meta'], body)
