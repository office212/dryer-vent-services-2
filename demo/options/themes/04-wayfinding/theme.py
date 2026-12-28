"""04 · WAYFINDING: the station.

Black enamel signs on a tiled wall. The six services are lines with route bullets, the twelve service areas are
stations on a line map, the facts arrive on a split-flap board. DESIGN.md holds the system; this file holds the
templates. Every page is built from the shared pieces in the first half of the file:

    layout(ctx, d, meta, body, current)   the document: header sign, phone directory, footer
    bullet(slug) / line_label(...)        route bullet of a service (always followed by its name)
    book_link / call_link / more_link     sign buttons and the arrow link
    station_sign / page_top / intro_row   inner pages: the station sign (crumbs, h1, module row) and what hangs under it
    section(...) / sign_head(...)         a block on the wall under a heading sign
    lines_table / poster / before_after / step_list / plates / check_list / car_cards / line_map / faq_list / cta
"""
from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Overpass:wght@400..900&family=Overpass+Mono:wght@400..700&display=swap'
THEME_COLOR = '#111111'
HEAD_EXTRA = '<script>document.documentElement.className += " js";</script>\n'

# The six lines. Letters come from the service names; none pairs a letter with the colour a real line uses.
LINES = {'cleaning': 'C', 'repairs': 'R', 'installations': 'N', 'inspection': 'A', 'bird-nest': 'B', 'bird-guard': 'G'}

# The line map is a diagram, not geography. Station positions in a 1000 x 410 box (wide) and a 360 x 424 box (phone),
# each with the side its label sits on.
MAP_BOX = {'d': (1000, 410), 'm': (360, 424)}
MAP_STN = {
    'staten-island': ((218, 140, 'n'), (150, 90, 'w')),
    'brooklyn': ((350, 140, 'n'), (150, 140, 'w')),
    'queens': ((482, 140, 'n'), (150, 190, 'w')),
    'five-towns': ((614, 140, 'n'), (150, 240, 'w')),
    'monsey': ((806, 66, 'n'), (110, 342, 'w')),
    'upstate-ny': ((930, 66, 'n'), (110, 392, 'w')),
    'lakewood': ((218, 272, 's'), (210, 90, 'e')),
    'linden': ((350, 272, 's'), (210, 140, 'e')),
    'clifton': ((482, 272, 's'), (210, 190, 'e')),
    'edison': ((614, 272, 's'), (210, 240, 'e')),
    'teaneck': ((806, 346, 's'), (250, 342, 'e')),
    'fair-lawn': ((930, 346, 's'), (250, 392, 'e')),
}
MAP_PATHS = {
    'd': {'ny': 'M150 140H658L732 66H930', 'nj': 'M150 272H658L732 346H930', 'x': 'M218 140L350 272'},
    'm': {'ny': 'M150 46V266L110 304V392', 'nj': 'M210 46V266L250 304V392', 'x': 'M150 90L210 140'},
}
MAP_INTERCHANGE = ('staten-island', 'linden')


# ------------------------------------------------------------------ drawn details
def arrow(cls=''):
    """The sign arrow: shaft and open head in one stroke weight, square ends. Directions: '' east, s, n, w, ne."""
    return ('<svg class="arrow%s" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false">'
            '<path d="M2 12h18M11.5 3.5 20 12l-8.5 8.5" fill="none" stroke="currentColor" stroke-width="3.2"/></svg>') % (' ' + cls if cls else '')


ARROW = arrow()
PHONE_ICON = ('<svg class="ico" viewBox="0 0 24 24" width="22" height="22" aria-hidden="true" focusable="false">'
              '<path d="M7.2 2.6 10.4 7 8.3 9.5c1.3 2.6 3.5 4.800 6.200 6.200L17 13.600l4.400 3.200-1.300 3.600c-.3.800-1.100 1.300-2 1.200C9.900 20.700 3.300 14.100 2.400 5.900c-.1-.9.400-1.700 1.200-2z" fill="currentColor"/></svg>')
STAR = '<svg viewBox="0 0 20 20" width="18" height="18" aria-hidden="true" focusable="false"><path d="m10 1.200 2.700 5.700 6.200.800-4.600 4.300 1.200 6.200L10 15.100l-5.500 3.100 1.200-6.200L1.100 7.700l6.200-.800z" fill="currentColor"/></svg>'


def stars():
    return '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)


def slug_of(href):
    return href.strip('/').split('/')[-1]


def bullet(slug, cls=''):
    """The route bullet of a service: a coloured disc with its letter. Decorative: the service name always follows as text."""
    letter = LINES.get(slug)
    if not letter:
        return ''
    return '<span class="bullet b-%s%s" aria-hidden="true">%s</span>' % (letter.lower(), ' ' + cls if cls else '', letter)


def line_label(slug, title, cls=''):
    return '<span class="line-label%s">%s<span>%s</span></span>' % (' ' + cls if cls else '', bullet(slug), esc(title))


def tag(key, name):
    """The rectangular tag of a map line: key is 'ny' or 'nj'."""
    return '<span class="tag tag--%s">%s</span>' % (key, esc(name))


def area_line(d, slug):
    """('ny' | 'nj', 'New York' | 'New Jersey') for an area slug."""
    for key, g in zip(('ny', 'nj'), d['areas_index']['groups']):
        if any(slug_of(c['href']) == slug for c in g['cards']):
            return key, g['h2'].replace(' Service Zones', '')
    return '', ''


# ------------------------------------------------------------------ the document
def layout(ctx, d, meta, body, current=''):
    """Head, the header sign with the real logo and navigation, the phone directory, main, footer, scripts."""
    rows = d['services_index']['rows']
    nav = ''.join('<li><a href="%s"%s><span>%s</span>%s</a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n, ARROW) for h, n in NAV)
    lines = ''.join('<li><a href="%s">%s<span>%s</span></a></li>' % (ctx.url(r['href']), bullet(slug_of(r['href'])), esc(r['title'])) for r in rows)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s<span>%s</span></a></li>' % (ctx.url(h), bullet(slug_of(h)) if h.startswith('/services/') else '', n) for h, n in FOOT_SERVICES)
    hours = ''.join('<li>%s</li>' % esc(x.strip()) for x in d['about']['details']['rows'][0][1].split('·'))
    book_now = ' aria-current="page"' if ctx.kind == 'booking' else ''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, HEAD_EXTRA)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="hdr">
  <div class="hdr-in wrap">
    <a class="hdr-logo" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
    <nav class="hdr-nav" id="site-nav" aria-label="Main">
      <ul class="nav-list">{nav}</ul>
      <div class="nav-extra">
        <ul class="nav-lines">{lines}</ul>
        <p class="nav-actions">{call_link()}{book_link(ctx, 'Book Online')}</p>
      </div>
    </nav>
    <a class="hdr-tel" href="{TEL}">{PHONE_ICON}<span>{PHONE}</span></a>
    <a class="hdr-book" href="{ctx.url('/booking/')}"{book_now}><span>Book<i> Now</i></span>{ARROW}</a>
    <button class="hdr-menu" type="button" aria-expanded="false" aria-controls="site-nav"><span class="hdr-menu-bars" aria-hidden="true"><i></i><i></i><i></i></span><span class="hdr-menu-txt">Menu</span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="ftr">
  <div class="ftr-edge" aria-hidden="true"></div>
  <div class="wrap">
    <div class="ftr-grid">
      <div class="ftr-brand">
        <a class="ftr-logo" href="{ctx.url('/')}">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
        <p>Staten Island, New York<br>Serving homes across the area</p>
      </div>
      <nav class="ftr-col" aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
      <nav class="ftr-col ftr-col--lines" aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
      <div class="ftr-col ftr-col--touch"><h2>Get in touch</h2><ul>
        <li><a class="ftr-tel" href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul>
        <ul class="ftr-hours">{hours}</ul>
      </div>
    </div>
    <p class="ftr-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
      <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ buttons and links
def book_link(ctx, label='Book Now', cls=''):
    """The booking action is always the red exit module."""
    return '<a class="btn btn--exit%s" href="%s"><span>%s</span>%s</a>' % (' ' + cls if cls else '', ctx.url('/booking/'), esc(label), ARROW)


def demo_book_button(label, cls=''):
    """Booking page only: the demo-safe button."""
    return '<button class="btn btn--exit%s" type="button" data-demo-book><span>%s</span>%s</button>' % (' ' + cls if cls else '', esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls=''):
    return '<a class="btn btn--plate%s" href="%s">%s<span>%s</span></a>' % (' ' + cls if cls else '', TEL, PHONE_ICON, esc(label))


def wa_link(label='Chat on WhatsApp', href=WA):
    return '<a class="more" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(href), esc(label), arrow('ne'))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def sign_button(href, label, cls='', ext=False):
    return '<a class="btn%s" href="%s"%s><span>%s</span>%s</a>' % (' ' + cls if cls else '', esc(href), ' target="_blank" rel="noopener"' if ext else '', esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span class="crumbs-sep" aria-hidden="true">/</span> '.join(parts)


# ------------------------------------------------------------------ signs, sections, posters
def station_sign(ctx, trail, h1, mark='', module='', cls='', dir='s'):
    """The station sign of every inner page: crumbs, an optional bullet or line tag, the page's h1, an arrow, and
    an optional module row along the bottom edge (the other lines, the stations of a line, the figures ...)."""
    title = esc(h1).replace(' ?', '&nbsp;?')
    return f'''<div class="sign sign--station{' ' + cls if cls else ''}">
      <div class="station-main">
        {crumbs(ctx, trail) if trail else ''}
        <div class="station-title">{mark}<h1>{title}</h1>{arrow(dir)}</div>
      </div>
      {'<div class="station-module">%s</div>' % module if module else ''}
    </div>'''


def page_top(sign, wall='', cls=''):
    """Top of an inner page: the station sign, and directly under it on the wall whatever that page needs first."""
    return '''<section class="station%s">
  <div class="wrap">
    %s
    %s
  </div>
</section>''' % (' ' + cls if cls else '', sign, wall)


def intro_row(ctx, sub, actions=True, btn='Book Now'):
    """The intro line with the two sign buttons beside it."""
    return '<div class="intro-row"><p class="lead">%s</p>%s</div>' % (esc(sub), '<p class="actions">%s%s</p>' % (book_link(ctx, btn), call_link()) if actions else '')


def sign_head(title, lead='', dir='s', inv=False, extra=''):
    """A section heading as a sign plate with an arrow; the intro line sits on the wall beside it."""
    return f'''<header class="sec-head">
    <div class="sign sign-head{' sign--inv' if inv else ''}"><h2>{esc(title)}</h2>{arrow(dir)}</div>
    {'<p class="lead">%s</p>' % lead if lead else ''}{extra}
  </header>'''


def section(title, body, sid='', lead='', cls='', dir='s'):
    return f'''<section class="section{' ' + cls if cls else ''}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
  {sign_head(title, lead, dir)}
  {body}
  </div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The exit sign that closes a page and leads to booking. On the booking page the button is the demo-safe one."""
    b = demo_book_button(btn) if demo_book else book_link(ctx, btn)
    return f'''<section class="exit"{' id="%s"' % sid if sid else ''}>
  <div class="wrap exit-in">
    <p class="exit-tag" aria-hidden="true"><span>Exit</span>{arrow('ne')}</p>
    <div class="exit-body">
      <h2>{esc(h2)}</h2>
      {'<p class="lead">%s</p>' % esc(p) if p else ''}
      <p class="actions">{first or b}{call_link()}{wa_link()}</p>
    </div>
  </div>
</section>'''


def faq_list(ctx, items, name):
    """Customer information: questions as enamel rows that open."""
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        if it.get('points'):
            ans += '<ul>%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(x) for x in it['points'])
        out.append('<details name="%s"%s><summary><span>%s</span><i class="info-mark" aria-hidden="true"></i></summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="info">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True):
    """Before and after as two platform posters over the 18 real jobs. script.js rolls both posters to the chosen job."""
    first, alt, n = d['ba'][0], d['ba_alt'], len(d['ba'])
    stops = '<span class="jobline-stop" aria-hidden="true"></span>' * n
    return f'''<div class="ba" data-pairs="{','.join(d['ba'])}">
  <div class="ba-posters">
    <figure class="poster ba-poster">
      <div class="poster-frame"><div class="ba-roll">{ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}</div></div>
      <figcaption class="poster-cap"><b>Before</b></figcaption>
    </figure>
    <span class="ba-to" aria-hidden="true">{ARROW}</span>
    <figure class="poster ba-poster">
      <div class="poster-frame"><div class="ba-roll">{ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}</div></div>
      <figcaption class="poster-cap"><b>After</b></figcaption>
    </figure>
  </div>
  <div class="ba-ctrl">
    <button type="button" class="key ba-prev" aria-label="Previous job">{arrow('w')}</button>
    <div class="jobline" style="--n:{n}"><span class="jobline-marker" aria-hidden="true"></span>{stops}</div>
    <button type="button" class="key ba-next" aria-label="Next job">{ARROW}</button>
    <p class="ba-count" aria-live="polite">Job 1 of {n}</p>
  </div>
</div>'''


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page) as car cards in a grid."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="reviews">%s</div>' % ''.join(car_card(r) for r in items)


def car_card(r):
    return ('<figure class="carcard"><div class="carcard-top">%s<span class="carcard-src">Google</span></div><blockquote>%s</blockquote>'
            '<figcaption><b>%s</b> <span>%s</span></figcaption></figure>') % (stars(), esc(r['text']), esc(reviewer(r)), esc(r['when']))


def car_cards(rev, limit=None):
    """The same reviews in a rail that scrolls sideways (homepage)."""
    items = rev['items'][:limit] if limit else rev['items']
    return '''<div class="cars">
  <div class="cars-track" tabindex="0" role="group" aria-label="Customer reviews">%s</div>
</div>''' % ''.join(car_card(r) for r in items)


def stat_list(stats, cls=''):
    """Number plates. stats: (value, label) pairs, all real figures from the live site."""
    return '<dl class="plates%s">%s</dl>' % (' ' + cls if cls else '', ''.join('<div class="plate"><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats))


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def step_list(items, slug=''):
    """A process as a strip map: one line, one numbered stop per step. slug colours the line with a service's colour."""
    letter = LINES.get(slug, '')
    stops = ''.join('<li class="stop"><span class="stop-dot" aria-hidden="true">%d</span><h3>%s</h3><p>%s</p></li>' % (i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(items))
    return '<ol class="strip%s" style="--n:%d">%s</ol>' % (' strip--' + letter.lower() if letter else '', len(items), stops)


def index_rows(d):
    """The services index rows by slug."""
    return {slug_of(r['href']): r for r in d['services_index']['rows']}


def lines_table(ctx, rows, eager=0):
    """The six services as a lines table: bullet, name, description, arrow. The photo of the row under the pointer
    shows in the poster beside the table; on a phone each row carries its own small poster."""
    out = []
    for i, r in enumerate(rows):
        slug = slug_of(r['href'])
        out.append(f'''<li class="line{' is-on' if i == 0 else ''}" style="--line: var(--{LINES[slug].lower()})">
    <a class="line-link" href="{ctx.url(r['href'])}">
      {bullet(slug)}
      <span class="line-name">{esc(r['title'])}</span>
      <span class="line-desc">{esc(r['desc'])}</span>
      {ARROW}
      <span class="line-photo poster"><span class="poster-frame">{ctx.img(r['img'], lazy=i >= eager)}</span><span class="poster-cap" aria-hidden="true">{bullet(slug)}<b data-cap="{esc(r['title'])}"></b></span></span>
    </a>
  </li>''')
    return '<ul class="lines">%s</ul>' % ''.join(out)


def area_groups(ctx, groups, skip=''):
    """The twelve service areas as two line lists (inner pages; the homepage shows the line map instead)."""
    out = ''
    for key, g in zip(('ny', 'nj'), groups):
        links = ''.join('<li><a href="%s"><span class="stn-dot" aria-hidden="true"></span>%s</a></li>' % (ctx.url(c['href']), esc(c['title'])) for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div class="area-line area-line--%s"><h3>%s</h3><ul>%s</ul></div>' % (key, tag(key, g['h2'].replace(' Service Zones', '')), links)
    return '<div class="area-groups">%s</div>' % out


def line_map(ctx, groups):
    """Signature 2. Two lines, twelve stations. The lines are SVG; the stations are real links laid over them, so
    their names stay crisp at any size. Each station has a station sign (name, description, exit link); script.js
    rolls the sign to the chosen station and slides the marker along the line."""
    total = sum(len(g['cards']) for g in groups)
    stations, signs, tags = [], [], []
    i = 0
    for key, g in zip(('ny', 'nj'), groups):
        name = g['h2'].replace(' Service Zones', '')
        tags.append('<span class="map-tag map-tag--%s">%s</span>' % (key, tag(key, name)))
        for c in g['cards']:
            slug = slug_of(c['href'])
            (dx, dy, ds), (mx, my, ms) = MAP_STN[slug]
            short = c['title'].split(',')[0]
            cls = 'stn stn--%s stn--m%s stn--%s' % (ds, ms, key)
            if slug in MAP_INTERCHANGE:
                cls += ' stn--x'
            if '(' in c['title']:
                cls += ' stn--part'
            if i == 0:
                cls += ' is-on'
            pos = '--x:%.2f%%;--y:%.2f%%;--mx:%.2f%%;--my:%.2f%%' % (100.0 * dx / MAP_BOX['d'][0], 100.0 * dy / MAP_BOX['d'][1], 100.0 * mx / MAP_BOX['m'][0], 100.0 * my / MAP_BOX['m'][1])
            stations.append('<a class="%s" href="%s" data-i="%d" data-line="%s" aria-describedby="stn-d-%d" style="%s"><span class="stn-dot" aria-hidden="true"></span><span class="stn-name">%s</span></a>' % (
                cls, ctx.url(c['href']), i, key, i, pos, esc(short)))
            signs.append(f'''<article class="stnsign{' is-on' if i == 0 else ''}" data-i="{i}" style="--n:{i}">
        <div class="stnsign-id"><p class="stnsign-meta">{tag(key, name)}<span class="count">Station {i + 1} of {total}</span></p>
        <h3>{esc(c['title'])}</h3></div>
        <p class="stnsign-desc" id="stn-d-{i}">{esc(c['desc'])}</p>
        <a class="btn btn--plate btn--sm" href="{ctx.url(c['href'])}"><span>Exit to {esc(short)}</span>{arrow('ne')}</a>
      </article>''')
            i += 1

    def svg(k):
        w, h = MAP_BOX[k]
        p = MAP_PATHS[k]
        return ('<svg class="map-svg map-svg--%s" viewBox="0 0 %d %d" aria-hidden="true" focusable="false">'
                '<path class="map-x" d="%s"/><path class="map-line map-line--ny" data-line="ny" d="%s"/><path class="map-line map-line--nj" data-line="nj" d="%s"/></svg>') % (k, w, h, p['x'], p['ny'], p['nj'])
    return f'''<div class="linemap" data-map>
    <div class="stnboard">
      <div class="sign roll">
      {''.join(signs)}
      </div>
      <p class="roll-nav"><button type="button" class="key roll-prev" aria-label="Previous station">{arrow('w')}</button><button type="button" class="key roll-next" aria-label="Next station">{ARROW}</button></p>
    </div>
    <div class="map-panel">
      <div class="map-canvas">
        {svg('d')}{svg('m')}
        {''.join(tags)}
        {''.join(stations)}
      </div>
    </div>
  </div>'''


def flap_board(d):
    """Signature 1. Four slots of real facts. Without JavaScript this is the plain list of all of them;
    script.js turns each slot into a row of flaps that cycles through its facts."""
    h, ab, rv = d['home'], d['about'], d['reviews']
    hours = [x.strip() for x in ab['details']['rows'][0][1].split('·')]
    slots = [
        [h['trust'][0], h['trust'][1]],
        [h['trust'][2], ' '.join(rv['stats'][0]), ' '.join(rv['stats'][1])],
        [h['trust'][3], ab['way']['list'][0]],
        hours,
    ]
    items = ''.join('<li data-slot="%d">%s</li>' % (i, esc(f)) for i, facts in enumerate(slots) for f in facts)
    return f'''<div class="board" data-board>
      <div class="board-top"><span>{esc(ab['details']['h2'])}</span><button type="button" class="board-key"><span>Flip</span></button></div>
      <div class="board-face"><ul class="board-list">{items}</ul></div>
    </div>'''


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    words = h['h1'].split(' ')
    h1 = '<span>%s</span> <span>%s</span>' % (esc(' '.join(words[:3])), esc(' '.join(words[3:])))
    sign_lines = ''.join('<li><a href="%s">%s<span>%s</span></a></li>' % (ctx.url(r['href']), bullet(slug_of(r['href'])), esc(r['title'])) for r in si['rows'])
    hero = f'''<section class="hero">
  <div class="wrap">
    <div class="sign sign--hero">
      <div class="sign-main">
        <h1>{h1}</h1>
        <a class="sign-go" href="#lines" aria-label="Go to the services">{arrow('s')}</a>
      </div>
      <ul class="sign-lines">{sign_lines}</ul>
    </div>
    <div class="hero-wall">
      <div class="hero-copy">
        <p class="lead">{esc(h['sub'])}</p>
        <p class="actions">{book_link(ctx)}{call_link()}</p>
        <p class="rating">{stars()}{'<span>%s</span> <span class="rating-n">%s</span>' % tuple(esc(x) for x in bk['rating'].split(' · '))}</p>
      </div>
      {flap_board(d)}
    </div>
  </div>
</section>'''

    services = f'''<section class="section lines-sec" id="lines">
  <div class="wrap">
  {sign_head('What We Do', esc(si['sub']))}
  {lines_table(ctx, si['rows'])}
  <p class="sec-more">{more_link(ctx, '/services/', 'View All Services')}</p>
  </div>
</section>'''

    work = f'''<section class="section band-black ba-sec" id="work">
  <div class="wrap ba-grid">
    <div class="ba-side">
      {sign_head('Before and After', dir='', inv=True)}
      <p class="sec-more">{more_link(ctx, '/gallery/', 'See more photos')}</p>
    </div>
    {before_after(ctx, d)}
  </div>
</section>'''

    process = f'''<section class="section process-sec" id="process">
  <div class="wrap">
  {sign_head(cl['process']['h2'], esc(cl['process']['p']))}
  <div class="strip-panel">
    <p class="strip-line"><a href="{ctx.url(si['rows'][0]['href'])}">{line_label('cleaning', si['rows'][0]['title'])}</a></p>
    {step_list(cl['process']['steps'], 'cleaning')}
  </div>
  </div>
</section>'''

    plates = stat_list([(n['value'], n['label']) for n in ab['numbers'][:2]], 'plates--cap')
    about = f'''<section class="section about-sec" id="about">
  <div class="wrap about-grid">
    <div class="about-photo">
      <figure class="poster poster--wide"><div class="poster-frame">{ctx.img(ab['img'])}</div>
        <figcaption class="poster-cap poster-cap--plates">{plates}</figcaption></figure>
    </div>
    <div class="about-copy">
      {sign_head(ab['h1'], dir='w')}
      <p class="lead">{ctx.rich(ab['story'][1])}</p>
      <h3 class="about-way">{esc(ab['way']['h2'])}</h3>
      {check_list(ctx, ab['way']['list'])}
      <p class="sec-more">{more_link(ctx, '/about/', ab['h1'])}</p>
    </div>
  </div>
</section>'''

    reviews = f'''<section class="section band-steel reviews-sec" id="reviews">
  <div class="wrap">
    <div class="cars-head">
      {sign_head('Customer Reviews', esc(bk['reviews']['p']))}
      {stat_list(rv['stats'][:2], 'plates--row')}
      <p class="cars-nav"><button type="button" class="key cars-prev" aria-label="Previous reviews">{arrow('w')}</button><button type="button" class="key cars-next" aria-label="Next reviews">{ARROW}</button></p>
    </div>
  </div>
  {car_cards(bk['reviews'], 6)}
  <div class="wrap"><p class="sec-more">{more_link(ctx, '/reviews/', 'Read All Reviews')}</p></div>
</section>'''

    areas = f'''<section class="section areas-sec" id="areas">
  <div class="wrap">
  {sign_head(ai['h1'], esc(ai['sub']))}
  {line_map(ctx, ai['groups'])}
  </div>
</section>'''

    faq = f'''<section class="section info-sec" id="faq">
  <div class="wrap info-grid">
    <div class="info-side">
      <p class="info-label"><i aria-hidden="true">i</i><span>Customer information</span></p>
      {sign_head('Frequently Asked Questions', 'Common questions about dryer vent maintenance.', dir='')}
      <p class="sec-more">{more_link(ctx, '/faq/', 'View All FAQs')}</p>
    </div>
    {faq_list(ctx, h['faq'], 'home-faq')}
  </div>
</section>'''

    body = '\n'.join([hero, services, work, process, about, reviews, areas, faq, cta(ctx, ab['cta']['h2'], sid='book')])
    return layout(ctx, d, h['meta'], body, '/')


def ba_band(ctx, d):
    """The before/after posters as a black band (services, gallery, booking)."""
    return f'''<section class="section band-black ba-sec">
  <div class="wrap ba-grid">
    <div class="ba-side">{sign_head('Before and After', dir='', inv=True)}</div>
    {before_after(ctx, d)}
  </div>
</section>'''


def page_services(ctx, d):
    """The line directory: every service drawn as its line, with the stops of its real process on it."""
    si = d['services_index']
    steps = {s['slug']: s['process']['steps'] for s in d['services']}
    out = []
    for i, r in enumerate(si['rows']):
        slug = slug_of(r['href'])
        stops = ''.join('<span class="route-stop"><i aria-hidden="true"></i><span>%s</span></span> ' % esc(x['h']) for x in steps[slug])
        out.append(f'''<li class="route" style="--line: var(--{LINES[slug].lower()})"><a href="{ctx.url(r['href'])}">
      <span class="route-main">{bullet(slug)}<strong class="route-name">{esc(r['title'])}</strong><span class="route-desc">{esc(r['desc'])}</span></span>
      <span class="route-stops">{stops}</span>
      <span class="route-photo poster"><span class="poster-frame">{ctx.img(r['img'], lazy=i > 1)}</span></span>
      <span class="route-go">{ARROW}</span>
    </a></li>''')
    body = page_top(station_sign(ctx, [('', 'Services')], si['h1']), intro_row(ctx, si['sub']) + '<ul class="routes">%s</ul>' % ''.join(out)) + f'''
{ba_band(ctx, d)}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, d, si['meta'], body, '/services/')


def reasons(ctx, items):
    """Reasons with a bold lead-in ("<strong>Fire Prevention:</strong> ...") as a two-column list: what, and why."""
    import re as _re
    out = []
    for it in items:
        m = _re.match(r'\s*<strong>(.*?)</strong>\s*(.*)$', it, _re.S)
        out.append('<li><strong>%s</strong> <span>%s</span></li>' % (ctx.rich(m.group(1)), ctx.rich(m.group(2))) if m else '<li><span>%s</span></li>' % ctx.rich(it))
    return '<ul class="reasons">%s</ul>' % ''.join(out)


def page_service(ctx, d, s):
    """One of the six services: a line page. The line drops out of the bullet in the sign and runs down the page;
    the reasons, the numbered steps of the process and the transfers to the other lines are stops on it."""
    rows = d['services_index']['rows']
    letter = LINES[s['slug']].lower()
    name = index_rows(d)[s['slug']]['title']
    others = ''.join('<li><a href="%s">%s<span>%s</span>%s</a></li>' % (ctx.url(r['href']), bullet(slug_of(r['href'])), esc(r['title']), ARROW) for r in rows if slug_of(r['href']) != s['slug'])
    steps = ''.join('<li><span class="stop-dot" aria-hidden="true">%d</span><h3>%s</h3><p>%s</p></li>' % (i + 1, esc(x['h']), esc(x['p'])) for i, x in enumerate(s['process']['steps']))
    im = s['why']['img']
    body = page_top(station_sign(ctx, [('/services/', 'Services'), ('', name)], s['h1'], bullet(s['slug'], 'bullet--xl')), cls='station--line') + f'''
<div class="wrap"><div class="trunk" style="--line: var(--{letter})">
  <div class="trunk-top">
    <div class="trunk-intro">
      <p class="lead">{esc(s['sub'])}</p>
      <p class="actions">{book_link(ctx)}{call_link()}</p>
    </div>
    <figure class="poster trunk-photo"><div class="poster-frame">{ctx.img(im, lazy=False)}</div><figcaption class="poster-cap">{line_label(s['slug'], name)}</figcaption></figure>
    <section class="trunk-why trunk-at">
      {sign_head(s['why']['h2'])}
      {''.join('<p class="trunk-p">%s</p>' % ctx.rich(p) for p in s['why']['p'])}
      {reasons(ctx, s['why']['list'])}
    </section>
  </div>
  <section class="trunk-at">
    {sign_head(s['process']['h2'], esc(s['process']['p']))}
    <ol class="trunk-steps">{steps}</ol>
  </section>
  <section class="trunk-at trunk-end">
    {sign_head(d['services_index']['h1'])}
    <ul class="transfers">{others}<li class="transfers-all"><a href="{ctx.url('/services/')}"><span>View All Services</span>{ARROW}</a></li></ul>
  </section>
</div></div>
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, d, s['meta'], body, '/services/')


def page_areas(ctx, d):
    """The system map first, then both lines as rows of stations with their pictures."""
    ai = d['areas_index']
    out = ''
    for gi, (key, g) in enumerate(zip(('ny', 'nj'), ai['groups'])):
        cards = ''.join('<li><a href="%s"><span class="stn-dot" aria-hidden="true"></span><span class="poster"><span class="poster-frame">%s</span></span><strong>%s</strong><span class="stoprow-desc">%s</span></a></li>' % (
            ctx.url(c['href']), ctx.img(c['img']), esc(c['title']), esc(c['desc'])) for c in g['cards'])
        out += f'''<section class="section stoprow-sec">
  <div class="wrap">
  {sign_head(g['h2'], esc(g['p']))}
  <ul class="stoprow stoprow--{key}">{cards}</ul>
  </div>
</section>
'''
    body = page_top(station_sign(ctx, [('', 'Service Areas')], ai['h1']), intro_row(ctx, ai['sub']) + '<div class="areas-map">%s</div>' % line_map(ctx, ai['groups']).replace('<h3>', '<h2>').replace('</h3>', '</h2>')) + out + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, d, ai['meta'], body, '/areas/')


def platform(ctx, d, slug):
    """The bottom module of an area's station sign: the stations of its line, this one marked. A phone shows the
    three around it."""
    for key, g in zip(('ny', 'nj'), d['areas_index']['groups']):
        cards = g['cards']
        at = next((i for i, c in enumerate(cards) if slug_of(c['href']) == slug), -1)
        if at < 0:
            continue
        lo = min(max(at - 1, 0), len(cards) - 3)
        out = ''
        for i, c in enumerate(cards):
            near = ' class="is-near"' if lo <= i < lo + 3 else ''
            short = esc(c['title'].split(',')[0])
            inner = '<i class="stn-dot" aria-hidden="true"></i><span>%s</span>' % short
            out += '<li%s>%s</li>' % (near, '<span class="platform-at" aria-current="true">%s</span>' % inner if i == at else '<a href="%s">%s</a>' % (ctx.url(c['href']), inner))
        return '<ol class="platform platform--%s" aria-label="%s">%s</ol>' % (key, esc(g['h2']), out)
    return ''


def page_area(ctx, d, a):
    """One of the twelve areas: a station page. The places served are the stops of small local lines."""
    key, line_name = area_line(d, a['slug'])
    card = next(c for g in d['areas_index']['groups'] for c in g['cards'] if slug_of(c['href']) == a['slug'])
    zones = ''.join('<div class="local"><h3>%s</h3><ul>%s</ul></div>' % (esc(z['name']), ''.join('<li>%s</li>' % esc(p) for p in z['places'])) for z in a['serve']['zones'])
    label = '<p class="label">%s</p>' % esc(a['label']) if a['label'] else ''
    wall = f'''<div class="area-wall">
      <div class="area-copy">{label}<p class="lead">{esc(a['sub'])}</p><p class="actions">{book_link(ctx, a['btn'] or 'Book Now')}{call_link()}</p></div>
      <figure class="poster area-photo"><div class="poster-frame">{ctx.img({'src': a['photo'], 'alt': card['title']} if isinstance(a['photo'], str) else a['photo'], lazy=False)}</div></figure>
    </div>'''
    body = page_top(station_sign(ctx, [('/areas/', 'Service Areas'), ('', card['title'])], a['h1'], tag(key, line_name) if key else '', platform(ctx, d, a['slug'])), wall) + f'''
<section class="section serve-sec">
  <div class="wrap">
    {sign_head(a['serve']['h2'], esc(a['serve']['p']))}
    <div class="locals locals--{key} locals--n{len(a['serve']['zones'])}">{zones}</div>
  </div>
</section>
<section class="section band-black local-why">
  <div class="wrap local-why-grid">
    <div>{sign_head(a['why']['h3'], inv=True)}<p class="actions">{book_link(ctx, a['why']['btn'] or 'Book Now')}</p></div>
    {reasons(ctx, a['why']['list'])}
  </div>
</section>
<section class="section coverage">
  <div class="wrap coverage-grid">
    <div class="coverage-map">{sign_head(a['map']['h2'], esc(a['map']['p']))}{ctx.embed(a['map']['src'], 'Map of the coverage area')}</div>
    <div class="coverage-more">{sign_head(d['areas_index']['h1'])}{area_groups(ctx, d['areas_index']['groups'], skip=a['slug'])}</div>
  </div>
</section>
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, d, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    """The notice board: one big notice, four posters, then the rest as a two-column list, and a field that finds one."""
    ax = d['articles_index']
    items = ''.join('<li class="nb"><a href="%s"><span class="poster nb-photo"><span class="poster-frame">%s</span></span><strong class="nb-title">%s</strong><span class="nb-desc">%s</span></a></li>' % (
        ctx.url(c['href']), ctx.img(c['img'], lazy=i > 0), esc(c['title']), esc(c['desc'])) for i, c in enumerate(ax['cards']))
    find = '<div class="find"><label for="find">Find an article</label><input id="find" type="search" autocomplete="off" spellcheck="false" aria-controls="notices"><p class="find-count" role="status"></p></div>'
    body = page_top(station_sign(ctx, [('', 'Articles')], ax['h1']),
                    '<div class="intro-row"><p class="lead">%s</p>%s</div><ul class="notices" id="notices">%s</ul>' % (esc(ax['sub']), find, items)) + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, d, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles: a service notice. The white sheet hangs from the station sign; beside it the headings
    are the stops of a small line that fills while you read (on a phone: a line under the header)."""
    parts, stops, first_img = [], [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append('<figure>%s</figure>' % ctx.img(b['img'], lazy=not first_img))
            first_img = False
        elif b['t'] == 'h2':
            stops.append(plain(b['html']))
            parts.append('<h2 id="stop-%d">%s</h2>' % (len(stops), ctx.rich(b['html'])))
        elif b['t'] == 'h3':
            parts.append('<h3>%s</h3>' % ctx.rich(b['html']))
        elif b['t'] == 'p':
            parts.append('<p>%s</p>' % ctx.rich(b['html']))
        elif b['t'] in ('ul', 'ol'):
            parts.append('<%s>%s</%s>' % (b['t'], ''.join('<li>%s</li>' % ctx.rich(i) for i in b['items']), b['t']))
        elif b['t'] == 'quote':
            parts.append('<blockquote>%s</blockquote>' % ctx.rich(b['html']))
    box = a['box'] or {'h3': 'Book Now', 'p': '', 'btn': 'Book Now'}
    cards = {c['href']: c for c in d['articles_index']['cards']}
    related = ''
    for r in a['related']:
        c = cards.get(r['href'])
        related += '<li class="nb"><a href="%s">%s<strong class="nb-title">%s</strong></a></li>' % (
            ctx.url(r['href']), '<span class="poster nb-photo"><span class="poster-frame">%s</span></span>' % ctx.img(c['img']) if c else '', esc(r['title']))
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    toc = ''.join('<li><a href="#stop-%d"><i class="stn-dot" aria-hidden="true"></i><span>%s</span></a></li>' % (i + 1, esc(t)) for i, t in enumerate(stops))
    body = page_top(station_sign(ctx, [('/articles/', 'Articles')], a['h1']), cls='station--notice') + f'''
<div class="article-layout wrap">
  <article class="prose">
    <p class="prose-lead">{esc(a['lead'])}</p>
    {''.join(parts)}
  </article>
  <div class="article-aside">
    <nav class="toc" aria-label="In this article"><h2>In this article</h2><ol>{toc}</ol></nav>
    <aside class="sign aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')}{call_link()}</p></aside>
  </div>
</div>
{'<section class="section keep"><div class="wrap">%s<ul class="keep-list">%s</ul></div></section>' % (sign_head('Keep Reading', dir='', extra='<p class="sec-more">%s</p>' % more_link(ctx, '/articles/', 'All articles')), related) if related else ''}
{cta(ctx, fin['h2'], fin['p'])}'''
    return layout(ctx, d, a['meta'], body, '/articles/')


def page_about(ctx, d):
    """The van as a full-width poster with the figures under it, the story beside the way they work, the timetable."""
    ab = d['about']
    rows = ab['details']['rows']
    hours = ''.join('<li><b>%s:</b> <span>%s</span></li>' % tuple(esc(t.strip()) for t in x.split(':', 1)) for x in rows[0][1].split('·')).replace('</li><li>', '<span class="sr-only"> · </span></li><li>')

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return '<span>%s</span>' % esc(v)
    details = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in rows[1:])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_top(station_sign(ctx, [('', 'About')], ab['h1']), f'''{intro_row(ctx, ab['sub'])}
    <figure class="poster van"><div class="poster-frame">{ctx.img(ab['img'], lazy=False)}</div>
      <figcaption class="van-cap"><p><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p>{stat_list([(n['value'], n['label']) for n in ab['numbers']], 'plates--van')}</figcaption></figure>''') + f'''
<section class="section">
  <div class="wrap story-grid">
    <div class="story">{story}</div>
    <div class="story-way">{sign_head(ab['way']['h2'])}{check_list(ctx, ab['way']['list'])}<p class="actions">{book_link(ctx)}</p></div>
  </div>
</section>
<section class="section band-black timetable-sec">
  <div class="wrap">
    {sign_head(ab['details']['h2'], inv=True)}
    <div class="timetable">
      <div class="tt-hours"><h3>{esc(rows[0][0])}</h3><ul>{hours}</ul></div>
      <dl class="tt-rows">{details}</dl>
    </div>
  </div>
</section>
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, d, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    items = []
    for it in f['items']:
        a = it['a']
        if len(a) > 2 and a[0].rstrip().endswith(':'):   # an intro line followed by its points
            it = dict(it, a=[a[0]], points=a[1:])
        items.append(it)
    lst = faq_list(ctx, items, 'faq')
    body = page_top(station_sign(ctx, [('', 'FAQ')], f['h1']), f'''<div class="info-grid info-page">
      <div class="info-side"><p class="info-big" aria-hidden="true">i</p><p class="lead">{esc(f['sub'])}</p><p class="actions">{call_link()}</p></div>
      {lst}
    </div>''') + cta(ctx, f['cta']['h2'], f['cta']['p'], first=sign_button(ctx.url('/contact/'), 'Contact Us'))
    return layout(ctx, d, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption, as a tiled wall with white grout. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<li><button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button></li>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 5), esc(f['cap'])) for i, f in enumerate(g['figs']))
    first = g['figs'][0]
    body = page_top(station_sign(ctx, [('', 'Gallery')], g['h1']), '<p class="lead gallery-lead">%s</p><ul class="gallery">%s</ul>' % (esc(g['sub']), figs)) + f'''
{ba_band(ctx, d)}
<dialog class="lightbox" aria-label="Photo">
  <figure><div class="lightbox-frame"><img src="{ctx.pic(first['img']['src'])}" width="{first['img']['w']}" height="{first['img']['h']}" alt="{esc(first['img']['alt'])}" loading="lazy"></div>
  <figcaption><p class="lightbox-cap" aria-live="polite">{esc(first['cap'])}</p><p class="count">Photo 1 of {len(g['figs'])}</p></figcaption></figure>
  <div class="lightbox-keys"><button type="button" class="key lightbox-prev" aria-label="Previous photo">{arrow('w')}</button><button type="button" class="key lightbox-next" aria-label="Next photo">{ARROW}</button><button type="button" class="btn btn--plate btn--sm lightbox-close"><span>Close</span></button></div>
</dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, d, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    """The figures in the sign itself, all ten reviews as car cards in the car, the live stand-in, the rating exit."""
    r, bk = d['reviews'], d['booking']
    rate = sign_button(r['rate']['href'], r['rate']['btn'], ext=True)
    figures = '<dl class="figures">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(l), esc(v)) for v, l in r['stats'])
    body = page_top(station_sign(ctx, [('', 'Reviews')], r['h1'], module=figures), intro_row(ctx, r['sub'])) + f'''
<section class="section band-steel reviews-all">
  <div class="wrap">
    {sign_head(bk['reviews']['h2'], esc(bk['reviews']['p']))}
    {review_list(bk['reviews'])}
  </div>
</section>
<section class="section live-sec">
  <div class="wrap live-grid">{sign_head(r['h2'], dir='')}{ctx.embed(r['iframe'], 'Live Google reviews')}</div>
</section>
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, d, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The ticket machine: three big keys, the red one first. The main button must be <button type="button"
    data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    rating = '<span>%s</span><span class="sr-only"> · </span><span class="rating-n">%s</span>' % tuple(esc(x) for x in b['rating'].split(' · '))
    machine = f'''<div class="machine">
      <div class="machine-say"><p class="lead">{esc(b['promise'])}</p><p class="rating">{stars()}{rating}</p></div>
      <div class="machine-keys">
        {demo_book_button(b['btn'], 'mkey mkey--go')}
        {call_link(cls='mkey')}
        <a class="btn btn--plate mkey" href="{esc(b['wa'])}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{arrow('ne')}</a>
        <p class="note">{esc(b['note'])}</p>
      </div>
      <div class="machine-more">{check_list(ctx, [esc(x) for x in b['assurances']])}</div>
    </div>'''
    body = page_top(station_sign(ctx, [('', 'Book Online')], b['h1']), machine, 'station--machine') + f'''
{section(b['steps']['h2'], '<div class="strip-panel">%s</div>' % step_list(b['steps']['items']), '', esc(b['steps']['p']))}
<section class="section included-sec">
  <div class="wrap included">
    <figure class="poster included-photo"><div class="poster-frame">{ctx.img(index_rows(d)['inspection']['img'])}</div></figure>
    <div>{sign_head(b['included']['h2'])}<p class="lead">{esc(b['included']['p'])}</p>{check_list(ctx, b['included']['items'])}<p class="note">{esc(b['included']['note'])}</p></div>
  </div>
</section>
{ba_band(ctx, d)}
<section class="section band-steel reviews-sec">
  <div class="wrap"><div class="cars-head">
    {sign_head(b['reviews']['h2'], '%s <b>%s</b> %s' % (esc(b['reviews']['p']), esc(b['reviews']['score']), esc(b['reviews']['count'])))}
    <p class="cars-nav"><button type="button" class="key cars-prev" aria-label="Previous reviews">{arrow('w')}</button><button type="button" class="key cars-next" aria-label="Next reviews">{ARROW}</button></p>
  </div></div>
  {car_cards(b['reviews'])}
  <div class="wrap serving"><p>Proudly serving</p><ul>{band}</ul>{more_link(ctx, '/reviews/', 'Read all reviews')}</div>
</section>
<section class="section info-sec">
  <div class="wrap info-grid">
    <div class="info-side">{sign_head(b['faq']['h2'], esc(b['faq']['p']), dir='')}</div>
    {faq_list(ctx, b['faq']['items'], 'booking-faq')}
  </div>
</section>
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, d, b['meta'], body)


def page_contact(ctx, d):
    """The form as a white sheet, the three other ways as signs beside it. The demo guard stops the form from
    sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<li><a class="sign way" href="%s"%s><span class="way-label">%s</span><strong>%s</strong><span class="way-desc">%s</span>%s</a></li>' % (
        esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['label']), esc(w['big']).replace('@', '<wbr>@'), esc(w['desc']), arrow('ne')) for w in c['ways'])

    def svc(val, slug, name):
        return '<label><input type="checkbox" id="svc-%s" name="service" value="%s">%s <span>%s</span></label>' % (val, val, bullet(slug), name)
    body = page_top(station_sign(ctx, [('', 'Contact')], c['h1']), f'''<div class="contact">
    <div class="sheet">
    <div class="sheet-head"><h2>{esc(c['form_h2'])}</h2><p>{esc(c['form_note'])}</p></div>
    <form class="form" id="contact-form" novalidate>
      <div class="field field--full"><label for="name">Full Name *</label><input id="name" name="name" type="text" autocomplete="name" required></div>
      <div class="field"><label for="phone">Phone *</label><input id="phone" name="phone" type="tel" autocomplete="tel" required></div>
      <div class="field"><label for="phone2">Confirm Phone *</label><input id="phone2" name="phone2" type="tel" autocomplete="off" required></div>
      <div class="field"><label for="email">Email *</label><input id="email" name="email" type="email" autocomplete="email" required></div>
      <div class="field"><label for="zip">ZIP code *</label><input id="zip" name="zip" type="text" inputmode="numeric" autocomplete="postal-code" required></div>
      <fieldset><legend>Which service do you need? (select at least one) *</legend>
        {svc('cleaning', 'cleaning', 'Dryer Vent Cleaning')}
        {svc('repair', 'repairs', 'Repair')}
        {svc('install', 'installations', 'New Installation')}
      </fieldset>
      <div class="field field--full"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="4"></textarea></div>
      <button class="btn btn--exit" type="submit"><span>{esc(c['submit'])}</span>{ARROW}</button>
    </form>
    </div>
    <div class="ways-col"><h2>Other Ways to Reach Us</h2><ul class="ways">{ways}</ul></div>
  </div>''') + f'''
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, d, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    """Arrival: the three things that happen next as a strip map, the tips as three plates."""
    t = d['thanks']
    check = '<span class="arrived" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M5 12.500l4.600 4.600L19 7" fill="none" stroke="currentColor" stroke-width="3.400"/></svg></span>'
    tips = '<div class="tips">%s</div>' % reasons(ctx, t['tips']['items'])
    body = page_top(station_sign(ctx, [('', 'Thank You')], t['h1'], check), '<div class="intro-row"><p class="lead">%s</p></div>' % esc(t['sub'])) + f'''
{section(t['next']['h2'], '<div class="strip-panel">%s</div>' % step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], tips, '', esc(t['tips']['p']))}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="btn" href="%s"><span>Call %s</span>%s</a>' % (TEL, PHONE, ARROW)).replace(call_link(), '', 1)}'''
    return layout(ctx, d, t['meta'], body)


def page_404(ctx, d):
    """The line that took a wrong turn: it leaves the route and runs into a buffer stop. The popular pages are the
    stops that are still served."""
    n = d['notfound']
    dead_end = ('<svg class="deadend" viewBox="0 0 1200 150" preserveAspectRatio="xMinYMid slice" aria-hidden="true" focusable="false">'
                '<path d="M430 112H1200" fill="none" stroke="#fff" stroke-width="5" stroke-dasharray="5 13"/>'
                '<path d="M0 112H290L364 38H540" fill="none" stroke="#ff6319" stroke-width="18"/>'
                '<path d="M546 12V64" stroke="#fff" stroke-width="12"/>'
                '<circle cx="130" cy="112" r="13" fill="#fff" stroke="#111" stroke-width="5"/><circle cx="244" cy="112" r="13" fill="#fff" stroke="#111" stroke-width="5"/></svg>')
    links = ''.join('<li><a href="%s"><i class="stn-dot" aria-hidden="true"></i><span>%s</span>%s</a></li>' % (ctx.url(l['href']), esc(l['title']), ARROW) for l in n['popular']['links'])
    mark = '<p class="e404"><span class="sr-only">Error </span><span class="flaps" data-flaps="404">404</span></p>'
    wall = f'''<div class="lost">
      <div class="lost-copy"><p class="lead">{esc(n['sub'])}</p><p class="actions">{sign_button(ctx.url('/'), 'Back to Home')}{more_link(ctx, '/services/', 'View Services')}</p></div>
      <section class="lost-stops"><h2>{esc(n['popular']['h2'])}</h2><p>{esc(n['popular']['p'])}</p><ul>{links}</ul></section>
    </div>'''
    body = page_top(station_sign(ctx, [], n['h1'], mark, dead_end, 'sign--404', 'ne'), wall) + cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')
    return layout(ctx, d, n['meta'], body)
