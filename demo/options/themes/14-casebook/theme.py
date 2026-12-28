"""CASEBOOK: the site as a photographer's working table. Film carries the pictures, paper carries the words,
yellow grease pencil points. Read DESIGN.md first: every helper below is one of its components.

build.py calls one function per page type: page_home(ctx, d) ... page_404(ctx, d).
"""
from kit import *
import math as _math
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


# one frame ringed; a frame crossed out; a big tick
RING1 = RING.replace('mark--ring', 'mark--ring mark--ring1')
XMARK = _svg('mark mark--x', '0 0 200 300', '<path pathLength="1" d="M22 34C66 98 122 188 180 270"/><path pathLength="1" d="M182 26C128 104 74 186 18 272"/>',
             'preserveAspectRatio="none" data-draw ' + GREASE)
BIGTICK = _svg('mark mark--tick', '0 0 120 100', '<path pathLength="1" d="M8 54C20 62 32 76 40 92 56 58 80 28 114 6"/>', 'data-draw ' + GREASE)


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
    # on the booking page the dock's button is the page's own (demo-safe) booking button
    dock_book = demo_book('Book Now', 'dock-book') if ctx.kind == 'booking' else book_link(ctx, 'Book Now', 'dock-book')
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
  {dock_book}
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
<script src="{ctx.asset('script.js')}" defer onerror="document.documentElement.classList.remove('js')"></script>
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


def rating_link(ctx, d):
    return '<a class="hero-rating" href="%s">%s<span>%s</span></a>' % (ctx.url('/reviews/'), STARS, esc(d['booking']['rating']))


def later(html):
    """A photo further down the page. On phones the browser asks for it only when it comes near (script.js adds .near);
    the wrapper keeps its place. Without the script it is an ordinary lazy photo."""
    return '<span class="later">%s</span>' % html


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


def job_photos(d, *names):
    """Gallery records by number: job_photos(d, 32, 41)."""
    by = dict((f['img']['src'], f) for f in d['gallery']['figs'])
    return [by['g-%02d.webp' % n] for n in names]


NUM = '<span class="edge edge-num" aria-hidden="true">%d</span>'


def photo_frames(ctx, figs, group='photos', eager=0, start=1, wide_from=None, big=None, rings=()):
    """Film cells for single job photos. figs: records with img {src, alt, w, h} and an optional caption (cap).
    big: index of the one frame printed at four times the size. rings: indexes that get a grease-pencil ring."""
    out = []
    for i, f in enumerate(figs):
        im = f['img'] if 'img' in f else f
        cap = f.get('cap') or im.get('alt', '')
        lazy = i >= eager
        img = ctx.img(im, '', lazy, 'data-wide-eager' if lazy and wide_from is not None else '')
        cls = ' class="wide-only"' if wide_from is not None and i >= wide_from else (' class="is-big"' if big == i else '')
        out.append('<li%s><a class="frame" href="%s" data-group="%s" data-caption="%s">'
                   '%s<span class="frame-pic">%s</span>%s</a></li>' % (
                       cls, ctx.pic(im['src']), esc(group), esc(cap), NUM % (start + i) if start is not None else '', img, RING1 if i in rings else ''))
    return ''.join(out)


def sheet(cells, head='', foot='', loupe=True, cls=''):
    """A contact sheet: strips of film cells (six to a row, four on phones), an optional typed paper header and footer.
    The loupe works on every sheet that has data-loupe."""
    return ('<div class="sheet %s"%s><div class="sheet-body">%s<ul class="strip">%s</ul></div>%s</div>' % (
        cls, ' data-loupe' if loupe else '', '<ul class="sheet-head">%s</ul>' % head if head else '', cells,
        '<div class="sheet-foot">%s</div>' % foot if foot else ''))


def band(ctx, d, names, eager=4, foot=''):
    """The band of job frames in a page header: six real gallery photos chosen for the page (four on phones)."""
    return sheet(photo_frames(ctx, job_photos(d, *names), 'band', eager=eager, wide_from=4), foot=foot, cls='sheet--band')


def slide(ctx, im, label='', lazy=True):
    """A mounted slide: the landscape pictures of places. Job proof is film or a print, a place is always a slide."""
    pic = ctx.img(im, lazy=lazy)
    return '<span class="slide"><span class="slide-pic">%s</span>%s</span>' % (pic, '<span class="slide-label">%s</span>' % esc(label) if label else '')


# ------------------------------------------------------------------ pieces used on many pages
def page_header(ctx, d, trail, h1, sub='', actions=True, btn='Book Now', extra='', side='', strip=None, tone='film', cls=''):
    """Top of an inner page: breadcrumb, the page's h1, its intro and actions. side: what lies beside the copy (a print, a
    slide, a card). strip: gallery numbers for the band of job frames. tone: 'film', or 'paper' for pages that are read or filled in."""
    size = ' h1--long' if len(h1) > 46 else (' h1--mid' if len(h1) > 26 else '')
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    # a stray space before a question mark or colon must not start a new line
    title = _re.sub(r' (?=[?:])', '\u00a0', esc(h1))
    return f'''<section class="page-header on-{tone}{' has-side' if side else ''} {cls}">
  <div class="wrap page-header-grid">
    <div class="page-header-copy">
      {crumbs(ctx, trail)}
      <h1 class="page-title{size}">{title}</h1>
      {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {act}{extra}
    </div>
    {'<div class="page-side">%s</div>' % side if side else ''}
  </div>
  {'<div class="wrap">%s</div>' % band(ctx, d, strip) if strip else ''}
</section>'''


def section(title, body, sid='', lead='', cls='', tone='paper'):
    return f'''<section class="section on-{tone} {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <header class="sec-head{' sec-head--split' if lead else ''}"><h2>{esc(title)}</h2>{'<div class="sec-side"><p class="lead">%s</p></div>' % lead if lead else ''}</header>
    {body}
  </div>
</section>'''


def plain_section(body, cls='', tone='paper'):
    return '<section class="section on-%s %s"><div class="wrap">%s</div></section>' % (tone, cls, body)


def cta(ctx, h2, p='', btn='Book Now', first=None, demo=False, sid='', call=True):
    """The closing band: grease yellow, like the film carton. On the booking page the button is the demo-safe one."""
    b = demo_book(btn, 'btn btn--ink') if demo else book_link(ctx, btn, 'btn btn--ink')
    return f'''<section class="closing"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <h2>{esc(h2)}</h2>
    {'<p class="lead">%s</p>' % esc(p) if p else ''}
    <p class="actions">{first or b} {call_link() if call else ''} <a class="more" href="{WA}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
  </div>
</section>'''


def faq_list(ctx, items, name, open_all=False):
    """Typed questions and answers."""
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        if len(it['a']) > 3 and it['a'][0].endswith(':'):   # "You may require a cleaning if:" and its list
            ans = '<p>%s</p><ul class="typed-list typed-list--checks">%s</ul>' % (
                ctx.rich(it['a'][0]), ''.join('<li>%s<span>%s</span></li>' % (TICK, ctx.rich(a)) for a in it['a'][1:]))
        out.append('<details class="qa" id="q%d"%s><summary><span class="qa-q" aria-hidden="true">Q.</span><span class="qa-text">%s</span></summary>'
                   '<div class="answer"><span class="qa-a" aria-hidden="true">A.</span>%s</div></details>' % (
                       i + 1, ' open' if (open_all or i == 0) else '', esc(it['q']), ans))
    return '<div class="faq" data-faq="%s">%s</div>' % (esc(name), ''.join(out))


def compare_inner(ctx, before, after, lazy=True):
    return (f'''{ctx.img(after, 'compare-after', lazy)}<span class="compare-clip">{ctx.img(before, 'compare-before', lazy)}</span>'''
            f'''<span class="chip chip--before">Before</span><span class="chip chip--after">After</span>'''
            f'''<input class="compare-range" type="range" min="0" max="100" value="50" step="0.5" aria-label="Slide between the before and after photo">'''
            f'''<span class="compare-line" aria-hidden="true"><span class="compare-grip">{GRIP}</span></span>''')


def before_after(ctx, d, lazy=True, pairs=None, tilt=''):
    """A print with the before/after divider over real jobs: all 18, or the pairs named. script.js moves the divider and
    changes the job. Jobs keep their number of the roll everywhere on the site."""
    pairs, alt, total = pairs or d['ba'], d['ba_alt'], len(d['ba'])
    n = d['ba'].index(pairs[0]) + 1
    im = [{'src': '%s-%s.webp' % (pairs[0], s), 'alt': alt[s] if n == 1 else 'Job %d of %d, %s' % (n, total, s)} for s in ('before', 'after')]
    nav = (f'''<span class="proof-nav"><button type="button" class="tool tool--back proof-prev" aria-label="Previous job">{ARROW}</button><button type="button" class="tool proof-next" aria-label="Next job">{ARROW}</button></span>'''
           if len(pairs) > 1 else '<span class="proof-hint">Drag to compare</span>')
    return f'''<div class="proof" data-proof data-total="{total}" data-pairs="{','.join(pairs)}">
  <figure class="print proof-print"{' style="--tilt: %s"' % tilt if tilt else ''}>
    <div class="compare" data-compare>{compare_inner(ctx, im[0], im[1], lazy)}</div>
    <figcaption class="print-cap"><span class="proof-count" aria-live="polite">Job {n} of {total}</span>
      {nav}</figcaption>
  </figure>
</div>'''


# the words of each review that the grease pencil marks (the text itself is never changed)
MARKED = ('Dryer runs faster, less heat in the laundry room', 'left the area cleaner than he found it', 'come back the next day to finish the job',
          'walked me through what was stopping my dryer', 'Very thorough work.', 'Dryer is working great!!',
          'educated me on how to keep the lint from backing up', 'Prompt and on time', 'kept informed about what was needed', 'came on time')


def index_card(r):
    """One real Google review, typed on an index card. The shorter the review, the larger
    it is typed (--k scales size and ruling together), so that every card is filled."""
    n, text = len(r['text']), esc(r['text'])
    for m in MARKED:
        text = text.replace(esc(m), '<mark>%s</mark>' % esc(m))
    size = min(1.42, max(1, _math.sqrt(300 / n)))
    return ('<figure class="index-card" style="--k: %.2f"><figcaption><b>%s</b><span>%s</span></figcaption><blockquote>%s</blockquote>'
            '<p class="index-card-foot"><span>Google</span>%s</p></figure>') % (size, esc(reviewer(r)), esc(r['when']), text, STARS)


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page) as index cards laid out on the table."""
    items = rev['items'][:limit] if limit else rev['items']
    if len(items) == 10:   # three columns of even height: long cards left and right, the four short ones between them
        items = [items[i] for i in (0, 1, 2, 5, 6, 7, 9, 3, 4, 8)]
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


def reasons(ctx, items):
    """A list whose items open with a bold name ("Fire Prevention: ..."): the name is set as a headline, so the list reads in a scan."""
    out = ''
    for i in items:
        m = _re.match(r'<strong>(.*?):</strong>\s*(.*)', i, _re.S)
        body = '<strong>%s<span class="sr">:</span></strong> <span>%s</span>' % (m.group(1), ctx.rich(m.group(2))) if m else '<span>%s</span>' % ctx.rich(i)
        out += '<li>%s<div>%s</div></li>' % (TICK, body)
    return '<ul class="reasons typed-list--checks">%s</ul>' % out


def film_steps(ctx, steps, photos):
    """The process as a strip of film hung upright: one landscape frame per step, its text beside it."""
    out = ''
    for i, (st, f) in enumerate(zip(steps, photos)):
        im, cap = f['img'] if 'img' in f else f, f.get('cap') or f.get('alt', '')
        out += (f'''<li><a class="frame frame--v" href="{ctx.pic(im['src'])}" data-group="steps" data-caption="{esc(cap)}"><span class="edge edge-num" aria-hidden="true">{i + 1}</span>'''
                f'''<span class="frame-pic">{ctx.img(im)}</span></a><div class="vstep">{numeral(i + 1)}<h3>{esc(st['h'])}</h3><p>{esc(st['p'])}</p></div></li>''')
    return '<ol class="vstrip">%s</ol>' % out


def step_list(items):
    return '<ol class="steps">%s</ol>' % ''.join('<li>%s<h3>%s</h3><p>%s</p></li>' % (numeral(i + 1) if i < 3 else '', esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def card_grid(ctx, items, eager=0, kind='wide', count=True, heading='strong'):
    """Assignment cards: an index card with its print clipped on. kind 'tall' = portrait job print beside the text
    (services), 'wide' = landscape picture on top (areas, articles)."""
    n, out = len(items), []
    for i, c in enumerate(items):
        no = '<p class="card-no">%d/%d</p>' % (i + 1, n) if count else ''
        out.append(f'''<li><a class="card card--{kind}" href="{ctx.url(c['href'])}">
  <div class="card-print">{ctx.img(c['img'], lazy=False) if i < eager else later(ctx.img(c['img']))}{CLIP}</div>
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


def van_picture(ctx, im, lazy=True):
    """The van, with its smaller file for phones."""
    return '<picture><source media="(max-width: 699px)" srcset="%s" width="900" height="600">%s</picture>' % (ctx.pic('van-900.webp'), ctx.img(im, lazy=lazy))


def reel(ctx, title, lead, steps, photos):
    """One big strip: a title frame, then one frame per step, each with its typed caption slip (home: the process)."""
    cells = ''
    for i, (s, im) in enumerate(zip(steps, photos)):
        cells += f'''<li class="reel-cell">
  <a class="frame" href="{ctx.pic(im['src'])}" data-group="reel" data-caption="{esc(im.get('alt', ''))}"><span class="edge edge-num" aria-hidden="true">{i + 1}</span><span class="frame-pic later">{ctx.img(im)}</span>{numeral(i + 1)}</a>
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
                       foot='<p>Enlarge any frame</p>' + more_link(ctx, '/gallery/', 'See more photos'), cls='sheet--hero')

    service_cards = ''
    for i, c in enumerate(si['rows']):
        service_cards += f'''<li><a class="card card--tall" href="{ctx.url(c['href'])}">
  <div class="card-print">{later(ctx.img(c['img']))}{CLIP}</div>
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
      <figure class="van"><div class="print print--van">{later(van_picture(ctx, ab['img']))}</div>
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


# What proves each service: its own before/after jobs, the photos of its three steps, and six related job photos.
CASES = {
    'cleaning': dict(pairs=['ba13', 'ba01', 'ba16', 'ba03', 'ba18', 'ba02', 'ba11', 'ba17'], steps=['svc-inspection', 38, 11], roll=(32, 19, 44, 15, 37, 28)),
    'repairs': dict(pairs=['ba04', 'ba15'], steps=[7, 26, 6], roll=(22, 9, 17, 24, 27, 4)),
    'installations': dict(pairs=['ba05', 'ba04'], steps=[20, 45, 5], roll=(8, 24, 31, 23, 10, 43)),
    'inspection': dict(pairs=[], steps=[34, 6, 11], roll=(35, 12, 33, 41, 29, 45)),
    'bird-nest': dict(pairs=['ba07'], steps=[25, 38, 21], roll=(18, 14, 13, 10, 31, 23)),
    'bird-guard': dict(pairs=['ba08'], steps=[29, 34, 10], roll=(23, 18, 31, 14, 21, 13)),
}


def page_services(ctx, d):
    """The job board: one ruled entry per service, with that service's own film (its photo and a real before/after job)."""
    si, rows = d['services_index'], ''
    for i, c in enumerate(si['rows']):
        slug = c['href'].strip('/').split('/')[-1]
        pairs = CASES[slug]['pairs'][:1]
        film = photo_frames(ctx, [dict(img=c['img'])], 'services', eager=1 if i == 0 else 0, start=None)
        film += pair_frames(ctx, d, pairs, eager=2 if i == 0 else 0) if pairs else photo_frames(ctx, job_photos(d, 34, 45), 'services', start=None)
        rows += f'''<li class="job">
  <div class="job-film">{sheet(film, loupe=False)}</div>
  <a class="job-copy" href="{ctx.url(c['href'])}"><h2 class="card-title"><span>{esc(c['title'])}</span></h2><p>{esc(c['desc'])}</p>{ARROW}</a>
</li>'''
    body = page_header(ctx, d, [('', 'Services')], si['h1'], si['sub'], cls='page-header--split') + f'''
<section class="section on-paper jobs-section"><div class="wrap"><ul class="jobs">{rows}</ul></div></section>
<section class="section on-film"><div class="wrap duo">
  <div class="duo-copy"><h2>Before and After</h2><p class="lead">Drag the slider to see the difference.</p>{more_link(ctx, '/gallery/', 'See more photos')}</div>
  {before_after(ctx, d)}
</div></section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, d, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services: its proof first, the reasons as a scan, the process on upright film, the other five.
    s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    rows, case = d['services_index']['rows'], CASES[s['slug']]
    me = [r for r in rows if r['href'].endswith('/%s/' % s['slug'])][0]
    others = [r for r in rows if r is not me]
    photos = [rows[3]['img'] if x == 'svc-inspection' else job_photos(d, x)[0] for x in case['steps']]
    # the inspection has no before/after of its own: its print is the reading being taken
    if case['pairs']:
        side, why_pic = before_after(ctx, d, lazy=False, pairs=case['pairs'], tilt='1.4deg'), s['why']['img']
    else:
        side, why_pic = '<figure class="print page-print">%s</figure>' % ctx.img(s['why']['img'], lazy=False), job_photos(d, 37)[0]['img']
    minis = ''.join('<li><a class="mini" href="%s"><span class="mini-print">%s</span><strong>%s</strong>%s</a></li>' % (
        ctx.url(r['href']), later(ctx.img(r['img'])), esc(r['title']), ARROW) for r in others)
    body = page_header(ctx, d, [('/services/', 'Services'), ('', me['title'])], s['h1'], s['sub'], side=side, extra=rating_link(ctx, d)) + f'''
<section class="section on-paper"><div class="wrap why">
  <div class="why-copy"><h2>{esc(s['why']['h2'])}</h2>
    <div class="why-text"><span class="card-print why-print">{ctx.img(why_pic)}{CLIP}</span><div>{''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p'])}</div></div></div>
  {reasons(ctx, s['why']['list'])}
</div></section>
<section class="section on-film process-v"><div class="wrap">
  <div class="process-grid">
    <header class="process-copy"><h2>{esc(s['process']['h2'])}</h2><p class="lead">{esc(s['process']['p'])}</p><p class="actions">{book_link(ctx)}</p></header>
    {film_steps(ctx, s['process']['steps'], photos)}
  </div>
  {sheet(photo_frames(ctx, job_photos(d, *case['roll']), 'roll', wide_from=4), foot='<p class="sheet-cap" data-cap>Enlarge any frame</p>' + more_link(ctx, '/gallery/', 'See more photos'), cls='sheet--band')}
</div></section>
<section class="section on-paper"><div class="wrap">
  <header class="sec-head sec-head--split"><h2>{esc(d['services_index']['h1'])}</h2><div class="sec-side">{more_link(ctx, '/services/', 'View All Services')}</div></header>
  <ul class="minis">{minis}</ul>
</div></section>
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, d, s['meta'], body, '/services/')


def page_areas(ctx, d):
    """Two trays of mounted slides: New York on paper, New Jersey on the dark table."""
    ai, trays = d['areas_index'], ''
    for k, g in enumerate(ai['groups']):
        items = ''.join('<li><a class="place" href="%s">%s<span class="place-copy"><h3 class="card-title"><span>%s</span></h3><p>%s</p>%s</span></a></li>' % (
            ctx.url(c['href']), slide(ctx, c['img'], lazy=k > 0 or i > 1), esc(c['title']), esc(c['desc']), ARROW) for i, c in enumerate(g['cards']))
        trays += f'''<section class="section on-{'film' if k else 'paper'} tray"><div class="wrap tray-grid">
  <header class="tray-copy"><h2>{esc(g['h2'])}</h2><p class="lead">{esc(g['p'])}</p></header>
  <ul class="places">{items}</ul>
</div></section>'''
    body = page_header(ctx, d, [('', 'Service Areas')], ai['h1'], ai['sub'], strip=(35, 18, 12, 30, 43, 31)) + trays + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, d, ai['meta'], body, '/areas/')


AREA_BANDS = [(12, 24, 38, 21, 15, 43), (35, 5, 19, 18, 11, 30), (20, 28, 33, 10, 37, 8), (43, 13, 2, 31, 45, 17)]


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    cards = [c for g in d['areas_index']['groups'] for c in g['cards']]
    n = [i for i, c in enumerate(cards) if c['href'].endswith('/%s/' % a['slug'])][0]
    zones = ''.join('<li class="zone"><h3>%s</h3><ul>%s</ul></li>' % (esc(z['name']), ''.join('<li>%s<span>%s</span></li>' % (TICK, esc(p)) for p in z['places'])) for z in a['serve']['zones'])
    side = slide(ctx, {'src': a['photo'], 'alt': cards[n]['img']['alt']}, a['label'], lazy=False)
    body = page_header(ctx, d, [('/areas/', 'Service Areas'), ('', cards[n]['title'])], a['h1'], a['sub'], side=side, btn=a['btn'] or 'Book Now',
                       strip=AREA_BANDS[n % 4], cls='page-header--area') + f'''
<section class="section on-paper"><div class="wrap">
  <header class="sec-head sec-head--split"><h2 class="h2--mid">{esc(a['serve']['h2'])}</h2><div class="sec-side"><p>{esc(a['serve']['p'])}</p></div></header>
  <ul class="zone-sheets zone-sheets--{len(a['serve']['zones'])}">{zones}</ul>
</div></section>
<section class="section on-film"><div class="wrap local">
  <div class="local-why"><h2>{esc(a['why']['h3'])}</h2>{reasons(ctx, a['why']['list'])}<p class="actions">{book_link(ctx, a['why']['btn'] or 'Book Now')} {call_link()}</p></div>
  <div class="map-print"><h2>{esc(a['map']['h2'])}</h2><p>{esc(a['map']['p'])}</p><div class="map-sheet">{MAP}{ctx.embed(a['map']['src'], 'Map of the coverage area')}</div></div>
</div></section>
<section class="section on-paper"><div class="wrap areas-grid">
  <header class="sec-head"><h2>{esc(d['areas_index']['h1'])}</h2>{more_link(ctx, '/areas/', 'All service areas')}</header>
  {area_groups(ctx, d['areas_index']['groups'], skip=a['slug'])}
</div></section>
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, d, a['meta'], body, '/areas/')


# the sheet the map lies on: folds and a ringed cross, drawn (no streets, no data)
MAP = _svg('map-lines', '0 0 400 400', '<path d="M100 0v400M200 0v400M300 0v400M0 100h400M0 200h400M0 300h400"/>', 'preserveAspectRatio="none"') + \
    _svg('mark mark--map', '0 0 200 200', '<path pathLength="1" d="M108 8c56 2 88 44 84 96-4 54-46 90-98 86C40 186 6 146 10 92 14 44 54 8 116 14"/><path pathLength="1" d="M84 82c12 12 24 24 34 36M118 80c-12 12-24 26-36 38"/>', 'data-draw ' + GREASE)


def story(ctx, c, kind, eager=False):
    """One article on the index. kind: 'lead' (the picture large), 'card' (picture on top), 'row' (a line with a small picture)."""
    img = ctx.img(c['img'], lazy=not eager)
    return (f'''<li class="story story--{kind}"><a href="{ctx.url(c['href'])}"><span class="story-pic">{img if eager else later(img)}</span>'''
            f'''<span class="story-copy"><h2 class="card-title"><span>{esc(c['title'])}</span></h2><p>{esc(c['desc'])}</p>{ARROW}</span></a></li>''')


def page_articles(ctx, d):
    """The reading table: one lead story, three beside each other, then the index, with a second lead
    halfway and three more side by side at the end (every row is full)."""
    ax = d['articles_index']
    cards = ax['cards']
    kinds = ['lead'] + ['card'] * 3 + ['row'] * 10 + ['lead'] + ['row'] * (len(cards) - 18) + ['card'] * 3
    items = ''.join(story(ctx, c, k, eager=i == 0) for i, (c, k) in enumerate(zip(cards, kinds)))
    find = ('<div class="find"><label for="find">Find an article</label><input id="find" type="search" autocomplete="off" placeholder="Lint, birds, towels">'
            '<p class="find-count" aria-live="polite">%d articles</p></div>' % len(cards))
    body = page_header(ctx, d, [('', 'Articles')], ax['h1'], ax['sub'], actions=False, tone='paper', cls='page-header--split page-header--read', extra=find) + f'''
<section class="section on-paper stories-section"><div class="wrap"><ul class="stories" data-find>{items}</ul><p class="find-none" hidden>No article matches. Try another word, or call us and ask.</p></div></section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, d, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles, set for reading. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}],
    a['box'] = h3, p, btn, a['related'] = [{href, title}], a['final'] = h2, p."""
    parts, toc, first_img = [], [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append('<figure>%s<figcaption aria-hidden="true">%s</figcaption></figure>' % (ctx.img(b['img'], lazy=not first_img), esc(b['img']['alt'])))
            first_img = False
        elif b['t'] == 'h2':
            sid = _re.sub(r'[^a-z0-9]+', '-', plain(b['html']).lower()).strip('-')
            toc.append((sid, plain(b['html'])))
            parts.append('<h2 id="%s">%s</h2>' % (sid, ctx.rich(b['html'])))
        elif b['t'] == 'h3':
            parts.append('<h3>%s</h3>' % ctx.rich(b['html']))
        elif b['t'] == 'p':
            parts.append('<p>%s</p>' % ctx.rich(b['html']))
        elif b['t'] == 'ul':
            parts.append(check_list(ctx, b['items']))
        elif b['t'] == 'ol':
            parts.append('<ol>%s</ol>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in b['items']))
        elif b['t'] == 'quote':
            parts.append('<blockquote>%s</blockquote>' % ctx.rich(b['html']))
    box = a['box'] or {'h3': 'Book Now', 'p': '', 'btn': 'Book Now'}
    cards = dict((c['href'], c) for c in d['articles_index']['cards'])
    related = ''
    for r in a['related']:
        c = cards.get(r['href'])
        related += '<li class="story story--card"><a href="%s">%s<span class="story-copy"><h3 class="card-title"><span>%s</span></h3>%s%s</span></a></li>' % (
            ctx.url(r['href']), '<span class="story-pic">%s</span>' % ctx.img(c['img']) if c else '', esc(r['title']), '<p>%s</p>' % esc(c['desc']) if c else '', ARROW)
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    toc_html = ''.join('<li><a href="#%s">%s</a></li>' % (sid, esc(t)) for sid, t in toc)
    title = _re.sub(r' (?=[?:])', '\u00a0', esc(a['h1']))
    body = f'''<div class="progress" aria-hidden="true"><span></span></div>
<div class="on-paper reading">
  <header class="wrap read-head">
    {crumbs(ctx, [('/articles/', 'Articles')])}
    <h1 class="page-title h1--read">{title}</h1>
    <p class="read-lead">{esc(a['lead'])}</p>
  </header>
  <div class="wrap read-grid">
    <details class="toc" open><summary>In this article</summary><ol>{toc_html}</ol></details>
    <article class="prose">{''.join(parts)}</article>
    <aside class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></aside>
  </div>
</div>
{'<nav class="section on-film keep" aria-label="Keep reading"><div class="wrap duo duo--keep"><div class="duo-copy"><h2>Keep Reading</h2>%s</div><ul class="stories stories--keep">%s</ul></div></nav>' % (more_link(ctx, '/articles/', 'All articles'), related) if related else ''}
{cta(ctx, fin['h2'], fin['p'])}'''
    return layout(ctx, d, a['meta'], body, '/articles/')


def page_about(ctx, d):
    """The van first, then the story told beside the stamped figures, the way of working, and a typed business card."""
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return ''.join('<span>%s</span>' % esc(x.strip()) for x in v.split('·'))
    rows = '<dl class="details">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    st = ab['story']
    side = '<figure class="print print--van">%s</figure>' % van_picture(ctx, ab['img'], lazy=False)
    body = page_header(ctx, d, [('', 'About')], ab['h1'], ab['sub'], side=side, cls='page-header--van') + f'''
<section class="section on-paper story-section"><div class="wrap">
  <div class="story-top"><p class="story-lead">{ctx.rich(st[0])}</p>{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</div>
  <div class="story-cols">{''.join('<p>%s</p>' % ctx.rich(p) for p in st[1:-1])}</div>
  <p class="label">{esc(ab['card']['h3'])}. {esc(ab['card']['p'])}</p>
</div></section>
<section class="section on-film"><div class="wrap">
  <div class="way"><h2>{esc(ab['way']['h2'])}</h2><div>{check_list(ctx, ab['way']['list'])}<p class="actions">{book_link(ctx)} {call_link()}</p></div></div>
  {sheet(photo_frames(ctx, job_photos(d, 12, 38, 11, 35, 23, 36), 'band', wide_from=4), foot='<p class="sheet-cap" data-cap>Enlarge any frame</p>' + more_link(ctx, '/gallery/', 'See more photos'), cls='sheet--band')}
</div></section>
<section class="section on-paper"><div class="wrap bizcard-wrap">
  <div class="bizcard"><h2>{esc(ab['details']['h2'])}</h2>{rows}{ctx.img({'src': 'logo.webp', 'alt': ''}, 'bizcard-mark')}</div>
</div></section>
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, d, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    """The interview: all questions as a typed index on the left, the transcript on the right."""
    f = d['faq']
    index = ''.join('<li><a href="#q%d">%s</a></li>' % (i + 1, esc(it['q'])) for i, it in enumerate(f['items']))
    body = page_header(ctx, d, [('', 'FAQ')], f['h1'], f['sub'], actions=False, strip=(16, 38, 6, 11, 28, 25)) + f'''
<section class="section on-paper"><div class="wrap interview">
  <nav class="q-index" aria-label="Questions"><h2>Jump to a question</h2><ol>{index}</ol></nav>
  {faq_list(ctx, f['items'], 'faq', open_all=True)}
</div></section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="btn btn--ink" href="%s"><span>Contact Us</span>%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, d, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """All 44 real job photos on three contact sheets, each with one frame blown up, then the 18 before/after jobs.
    Every frame opens in the print viewer."""
    g = d['gallery']
    figs, sheets, at = g['figs'], '', 0
    # (frames on the sheet, the one blown up, the ringed ones): each fills whole strips of six, or of three on a phone
    plan = [(15, 0, (6,)), (15, 4, (7,)), (len(figs) - 30, 6, (1,))]
    for k, (n, big, rings) in enumerate(plan):
        head = '<li>Sheet %d of %d</li><li>Frames %d to %d</li>' % (k + 1, len(plan), at + 1, at + n)
        cells = photo_frames(ctx, figs[at:at + n], 'gallery', eager=6 if k == 0 else 0, start=at + 1, big=big, rings=rings)
        if (n + 3) % 6:
            cells += '<li class="end-cell" aria-hidden="true"><span class="frame"><span class="edge edge-num">End</span><span class="frame-pic">%s</span></span></li>' % LEADER
        sheets += sheet(cells, head=head, foot='<p class="sheet-cap" data-cap>Enlarge any frame</p>', cls='sheet--gallery')
        at += n
    pairs = ''
    for i in range(0, len(d['ba']), 6):
        pairs += sheet(pair_frames(ctx, d, d['ba'][i:i + 6]), head='<li>Jobs %d to %d</li><li>Before / After</li>' % (i + 1, i + 6),
                       foot='<p>Enlarge any frame</p>' if i + 6 >= len(d['ba']) else '', cls='sheet--gallery sheet--pairs')
    jump = '<p class="actions jump"><a class="btn" href="#photos"><span>%d photos</span></a> <a class="btn btn--line" href="#before-after">%d before and after jobs</a></p>' % (len(figs), len(d['ba']))
    body = page_header(ctx, d, [('', 'Gallery')], g['h1'], g['sub'], actions=False, cls='page-header--gallery', extra=jump) + f'''
<section class="section on-film gallery" id="photos"><div class="wrap">{sheets}</div></section>
<section class="section on-paper gallery-pairs" id="before-after"><div class="wrap">
  <header class="sec-head sec-head--split"><h2>Before and After</h2><div class="sec-side"><p class="lead">Enlarge any job, then drag the slider to see the difference.</p></div></header>
  {pairs}
</div></section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, d, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    """The score, the ten cards laid out on the table with the telling words marked, the live widget, the request for a rating."""
    r, bk = d['reviews'], d['booking']
    rate = '<a class="btn btn--ink" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    score = '<p class="bigscore"><b>%s</b>%s<span>%s</span></p>' % (esc(r['stats'][0][0]), STARS, esc(r['stats'][0][1]))
    body = page_header(ctx, d, [('', 'Reviews')], r['h1'], r['sub'], side=score, cls='page-header--score') + f'''
<section class="section on-film wall-section"><div class="wrap">
  <header class="wall-head"><h2>{esc(bk['reviews']['h2'])}</h2><p class="lead">{esc(bk['reviews']['p'])}</p></header>
  {review_list(bk['reviews'])}
</div></section>
<section class="section on-paper"><div class="wrap live">
  <div class="live-copy"><h2>{esc(r['h2'])}</h2>{stat_list(r['stats'])}</div>
  <div class="live-sheet">{ctx.embed(r['iframe'], 'Live Google reviews')}</div>
</div></section>
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, d, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    served = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    faq = ''.join('<div class="qa-col"><h3><span class="qa-q" aria-hidden="true">Q.</span>%s</h3>%s</div>' % (
        esc(it['q']), ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])) for it in b['faq']['items'])
    body = f'''<section class="page-header on-film has-side page-header--book">
  <div class="wrap page-header-grid">
    <div class="page-header-copy">
      {crumbs(ctx, [('', 'Book Online')])}
      <h1 class="page-title h1--mid">{esc(b['h1'])}</h1>
      <p class="lead">{esc(b['promise'])}</p>
      <p class="actions">{demo_book(b['btn'], 'btn btn--big')} {call_link()} <a class="more" href="{esc(b['wa'])}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
    </div>
    <div class="page-side"><div class="order">
      <p class="order-head">{STARS}<span>{esc(b['rating'])}</span></p>
      <ul class="typed-list typed-list--checks">{''.join('<li>%s<span>%s</span></li>' % (TICK, esc(x)) for x in b['assurances'])}</ul>
      <p class="note">{esc(b['note'])}</p>
    </div></div>
  </div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), cls='book-steps')}
<section class="section on-film"><div class="wrap duo duo--included">
  {before_after(ctx, d, pairs=['ba16', 'ba13', 'ba01', 'ba18', 'ba07', 'ba15'])}
  <div class="duo-copy"><h2>{esc(b['included']['h2'])}</h2><p class="lead">{esc(b['included']['p'])}</p>{check_list(ctx, b['included']['items'])}<p class="note">{esc(b['included']['note'])}</p></div>
</div></section>
<section class="section on-paper"><div class="wrap reviews-grid">
  <div class="reviews-copy"><h2>{esc(b['reviews']['h2'])}</h2>
    <p class="score"><b>{esc(b['reviews']['score'])}</b><span>{STARS}<span>{esc(b['reviews']['count'])}</span></span></p>
    <p class="lead">{esc(b['reviews']['p'])}</p>
    {more_link(ctx, '/reviews/', 'Read All Reviews')}</div>
  {review_stack(b['reviews'])}
  <div class="served"><p>Proudly serving</p><ul>{served}</ul></div>
</div></section>
<section class="section on-film"><div class="wrap">
  <header class="sec-head sec-head--split"><h2>{esc(b['faq']['h2'])}</h2><div class="sec-side"><p class="lead">{esc(b['faq']['p'])}</p></div></header>
  <div class="qa-cols">{faq}</div>
</div></section>
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo=True)}'''
    return layout(ctx, d, b['meta'], body)


def page_contact(ctx, d):
    """The contact form on a sheet of paper, the three direct ways beside it. The demo guard stops it from sending.
    Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<li><a class="way-card" href="%s"%s><h3>%s</h3><strong>%s</strong><span>%s</span>%s</a></li>' % (
        esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['label']),
        esc(w['big']).replace('@', '<wbr>@'), esc(w['desc']), ARROW) for w in c['ways'])

    def field(fid, label, typ, more='', cls=''):
        return ('<div class="field %s"><label for="%s">%s</label><input id="%s" name="%s" type="%s" %s required aria-describedby="%s-err"><p class="err" id="%s-err" hidden></p></div>' % (
            cls, fid, label, fid, fid, typ, more, fid, fid))

    def box(fid, val, label):
        return '<label class="tickbox"><input type="checkbox" id="%s" name="service" value="%s"><span class="tickbox-box">%s</span> <span>%s</span></label>' % (fid, val, TICK, label)
    body = f'''<section class="on-paper contact-page">
  <div class="wrap contact-grid">
    <div class="contact-ways">
      {crumbs(ctx, [('', 'Contact')])}
      <h1 class="page-title">{esc(c['h1'])}</h1>
      <h2>Other Ways to Reach Us</h2><ul class="ways">{ways}</ul>
    </div>
    <div class="contact-form">
      <form class="form" id="contact-form" novalidate>
        <header><h2>{esc(c['form_h2'])}</h2><p class="note">{esc(c['form_note'])}</p></header>
        {field('name', 'Full Name *', 'text', 'autocomplete="name"', 'field--full')}
        {field('email', 'Email *', 'email', 'autocomplete="email" inputmode="email"')}
        {field('zip', 'ZIP code *', 'text', 'inputmode="numeric" autocomplete="postal-code"')}
        {field('phone', 'Phone *', 'tel', 'autocomplete="tel"')}
        {field('phone2', 'Confirm Phone *', 'tel')}
        <fieldset><legend>Which service do you need? (select at least one) *</legend>
          <div class="tickboxes">{box('svc-cleaning', 'cleaning', 'Dryer Vent Cleaning')}{box('svc-repair', 'repair', 'Repair')}{box('svc-install', 'install', 'New Installation')}</div>
          <p class="err" id="service-err" hidden></p>
        </fieldset>
        <div class="field field--full"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="4"></textarea></div>
        <button class="btn" type="submit"><span>{esc(c['submit'])}</span>{ARROW}</button>
      </form>
    </div>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, d, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    """The job is ticked off; the van is on its print."""
    t = d['thanks']
    side = '<div class="ticked"><figure class="print print--van">%s</figure>%s</div>' % (van_picture(ctx, d['about']['img'], lazy=False), BIGTICK)
    body = page_header(ctx, d, [('', 'Thank You')], t['h1'], t['sub'], actions=False, side=side, cls='page-header--thanks') + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
<section class="section on-film"><div class="wrap way way--tips"><div><h2>{esc(t['tips']['h2'])}</h2><p class="lead">{esc(t['tips']['p'])}</p></div>{reasons(ctx, t['tips']['items'])}</div></section>
{cta(ctx, t['help']['h'], t['help']['p'], call=False, first='<a class="btn btn--ink" href="%s"><span>Call %s</span>%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, d, t['meta'], body)


def page_404(ctx, d):
    """A strip with one frame that did not come out."""
    n = d['notfound']
    figs = job_photos(d, 44, 40, 38, 11)
    cells = photo_frames(ctx, figs[:2], 'lost', eager=2, start=402)
    cells += ('<li class="lost-cell"><span class="frame"><span class="edge edge-num" aria-hidden="true">404</span><span class="frame-pic">%s<span class="lost-word">Error 404</span></span>%s'
              '<span class="edge edge-word" aria-hidden="true">Blank</span></span></li>' % (LEADER, XMARK))
    cells += photo_frames(ctx, figs[2:], 'lost', eager=2, start=405)
    body = f'''<section class="page-header on-film page-header--lost">
  <div class="wrap">{sheet(cells, loupe=False, cls='sheet--lost')}</div>
  <div class="wrap lost-copy">
    <h1 class="page-title h1--mid">{esc(n['h1'])}</h1>
    <div><p class="lead">{esc(n['sub'])}</p>
    <p class="actions"><a class="btn" href="{ctx.url('/')}"><span>Back to Home</span>{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p></div>
  </div>
</section>
<section class="section on-paper"><div class="wrap areas-grid">
  <header class="sec-head"><h2>{esc(n['popular']['h2'])}</h2><p class="lead">{esc(n['popular']['p'])}</p></header>
  {link_list(ctx, n['popular']['links'])}
</div></section>
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, d, n['meta'], body)
