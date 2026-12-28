"""EMBER: thermal, refined. Read DESIGN.md first.

One idea: heat. Restricted things glow ember, clear things turn cool, and the visitor does the cooling.
Every page is composed from the helpers in the first half of this file; the page functions follow.

    build.py calls one function per page type:  page_home(ctx, d) ... page_404(ctx, d)
    d    the content of the live site (CONTENT.md)
    ctx  the current page: ctx.url(), ctx.asset(), ctx.pic(), ctx.img(), ctx.rich(), ctx.shared(), ctx.kind, ctx.path
"""
import re

from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,100..900&family=JetBrains+Mono:wght@400..700&display=swap'
THEME_COLOR = '#14110f'


# ------------------------------------------------------------------ drawn details
def _ico(name, body, size=20, extra=''):
    return ('<svg class="ico ico-%s" viewBox="0 0 24 24" width="%d" height="%d" fill="none" stroke="currentColor" '
            'stroke-width="2" aria-hidden="true" focusable="false"%s>%s</svg>') % (name, size, size, extra, body)


ARROW = _ico('arrow', '<path d="M3 12h17M14 6l6 6-6 6"/>')
ARROW_OUT = _ico('out', '<path d="M7 17 17 7M8.5 7H17v8.5"/>')
CHEV_L = _ico('chev', '<path d="M14.5 5.5 8 12l6.5 6.5"/>')
CHEV_R = _ico('chev', '<path d="M9.5 5.5 16 12l-6.5 6.5"/>')
PLUS = _ico('plus', '<path class="ico-plus-v" d="M12 4.5v15"/><path d="M4.5 12h15"/>')
TICK = _ico('tick', '<path d="M4.5 12.5 9.5 17.5 19.5 6.5"/>')
PHONE_ICO = _ico('phone', '<path d="M6.2 3.5h3.1l1.6 4.3-2.1 1.5a12.6 12.6 0 0 0 5.9 5.9l1.5-2.1 4.3 1.6v3.1a1.9 1.9 0 0 1-2 1.9A16.6 16.6 0 0 1 4.3 5.5a1.9 1.9 0 0 1 1.9-2z"/>', 20, ' stroke-linejoin="round"')
GRIP = _ico('grip', '<path d="M9.5 7.5 5 12l4.5 4.5M14.5 7.5 19 12l-4.5 4.5"/>', 22)
STAR = '<svg class="ico ico-star" viewBox="0 0 24 24" width="18" height="18" fill="currentColor" aria-hidden="true" focusable="false"><path d="M12 2.6l2.85 6.2 6.75.8-5 4.65 1.35 6.7L12 17.6l-5.95 3.35 1.35-6.7-5-4.65 6.75-.8z"/></svg>'
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)

# Where the middle of each real job photo sits (percent from the left, from the top): the iris opens from there
# and the crop keeps it in view. Eyeballed from the photos; anything not listed opens from 50 / 44.
BA_FOCUS = {'ba01': (42, 34), 'ba02': (50, 40), 'ba03': (55, 33), 'ba04': (48, 55), 'ba05': (52, 45), 'ba06': (47, 48),
            'ba07': (50, 50), 'ba08': (48, 60), 'ba09': (55, 35), 'ba10': (50, 30), 'ba11': (60, 32), 'ba12': (50, 50),
            'ba13': (45, 45), 'ba14': (57, 45), 'ba15': (50, 45), 'ba16': (43, 52), 'ba17': (45, 50), 'ba18': (48, 38)}

# The cooling curve: ember -> glow -> pale -> cool. Section markers take a step of it each (see layout()).
_RAMP = [(0.0, (255, 106, 26)), (0.38, (255, 179, 71)), (0.7, (232, 220, 198)), (1.0, (127, 200, 217))]


def ramp(t):
    """Colour of the cooling curve at t (0 = ember, 1 = cool), as #rrggbb."""
    t = max(0.0, min(1.0, t))
    for (a, ca), (b, cb) in zip(_RAMP, _RAMP[1:]):
        if t <= b:
            k = (t - a) / (b - a)
            return '#%02x%02x%02x' % tuple(round(ca[i] + (cb[i] - ca[i]) * k) for i in range(3))
    return '#7fc8d9'


def hours_lines(d):
    """The real opening hours, one line per part."""
    row = d['about']['details']['rows'][0]
    return row[0], [p.strip() for p in row[1].split('·') if p.strip()]


# ------------------------------------------------------------------ the shell
def layout(ctx, d, meta, body, current=''):
    """The whole document: head, header with the real logo and navigation, main, footer, phone dock, scripts.
    Also numbers the section labels of the page and gives each its step on the cooling curve."""
    total = body.count('[[NUM]]')
    seen = [0]

    def fill(m):
        if m.group(0) == '[[SEC]]':
            seen[0] += 1
            t = (seen[0] - 1) / (total - 1) if total > 1 else 0.0
            return 'style="--tc:%s"' % ramp(t)
        return '%02d' % seen[0]
    body = re.sub(r'\[\[(?:SEC|NUM)\]\]', fill, body)

    nav = ''.join('<li><a href="%s"%s>%s</a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    hk, hv = hours_lines(d)
    hours = ''.join('<span>%s</span>' % esc(x) for x in hv)
    booking = ctx.kind == 'booking'
    dock_book = ('<button class="dock-book" type="button" data-demo-book>%s%s</button>' % (esc(d['booking']['btn']), ARROW) if booking
                 else '<a class="dock-book" href="%s">Book Now%s</a>' % (ctx.url('/booking/'), ARROW))
    js_flag = '<script>document.documentElement.className += " js";</script>\n'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, js_flag)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header" data-header>
  <div class="wrap header-in">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul class="nav-list">{nav}</ul>
      <div class="nav-foot">
        <p class="nav-actions">{book_link(ctx)} {call_link(cls='btn btn--ghost')}</p>
        <p class="nav-hours mono"><b>{esc(hk)}</b>{hours}</p>
      </div>
    </nav>
    <a class="header-phone" href="{TEL}">{PHONE_ICO}<span>{PHONE}</span></a>
    <a class="btn btn--sm header-book" href="{ctx.url('/booking/')}"{' aria-current="page"' if booking else ''}>Book{ARROW}</a>
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-button-word">Menu</span><span class="menu-button-bars" aria-hidden="true"><i></i><i></i></span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="brand brand--foot" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
        <p>Staten Island, New York<br>Serving homes across the area</p>
      </div>
      <nav aria-label="Explore"><h2 class="mono">Explore</h2><ul>{explore}</ul></nav>
      <nav aria-label="Services"><h2 class="mono">Services</h2><ul>{services}</ul></nav>
      <div><h2 class="mono">Get in touch</h2><ul>
        <li><a href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul>
        <p class="footer-hours mono"><b>{esc(hk)}</b>{hours}</p>
      </div>
    </div>
    <i class="temp-line" aria-hidden="true"></i>
    <p class="footer-base mono"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
      <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
</footer>
<div class="dock" data-dock><a class="dock-call" href="{TEL}">{PHONE_ICO}<span>Call {PHONE}</span></a>{dock_book}</div>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ small parts
def book_link(ctx, label='Book Now', cls='btn'):
    return '<a class="%s" href="%s">%s%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='btn btn--ghost'):
    return '<a class="%s" href="%s">%s<span>%s</span></a>' % (cls, TEL, PHONE_ICO, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def out_link(href, label, cls='btn btn--ghost'):
    """A link that leaves the site (WhatsApp, Google, terms). The demo guard stops it."""
    return '<a class="%s" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (cls, esc(href), esc(label), ARROW_OUT)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs mono" aria-label="Breadcrumb">%s</nav>' % ' <i aria-hidden="true">/</i> '.join(parts)


def sec_label(label=''):
    """The numbered label row of a section: '01 / Services'. layout() fills in the number and its temperature."""
    word = '<i aria-hidden="true">/</i><span>%s</span>' % esc(label) if label else ''
    return '<p class="sec-label mono" [[SEC]]><b>[[NUM]]</b>%s<i class="sec-rule" aria-hidden="true"></i></p>' % word


def sec_head(label, title, lead='', extra='', tag='h2'):
    """Label row, display heading and, in the right-hand columns, the lead. `lead` and `extra` are HTML."""
    side = ''
    if lead or extra:
        side = '<div class="sec-side">%s%s</div>' % ('<p class="sec-lead">%s</p>' % lead if lead else '', extra)
    return f'''<header class="sec-head rv">
  {sec_label(label)}
  <{tag} class="sec-title">{esc(title)}</{tag}>
  {side}
</header>'''


def section(title, body, sid='', lead='', cls='', label=''):
    """A numbered section. `lead` is HTML. `label` is the short word after the number (leave empty for the number alone)."""
    return f'''<section class="sec {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    {sec_head(label, title, lead)}
    {body}
  </div>
</section>'''


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra=''):
    """The dark band at the top of every inner page: mono breadcrumb, the page's h1, intro, actions, an optional framed
    photo, and the temperature line."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    fig = '<figure class="band-photo frame">%s</figure>' % ctx.img(photo, lazy=False) if photo else ''
    return f'''<section class="band{' band--photo' if photo else ''}">
  <div class="wrap band-grid">
    <div class="band-copy">
      {crumbs(ctx, trail)}
      <h1 class="band-title{' band-title--long' if len(h1) > 34 else ''}">{esc(h1)}</h1>
      {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {extra}{act}
    </div>
    {fig}
  </div>
  <div class="wrap"><i class="temp-line" aria-hidden="true"></i></div>
</section>'''


def cta(ctx, d, h2, p='', btn='Book Now', first=None, demo_book=False, sid='', label='Book'):
    """The closing band: the last heading of the page, the phone number set enormous, Book, WhatsApp and the hours.
    On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="btn" type="button" data-demo-book>%s%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn)
    hk, hv = hours_lines(d)
    return f'''<section class="closing"{' id="%s"' % sid if sid else ''} data-dock-hide>
  <i class="closing-haze" aria-hidden="true"></i>
  <div class="wrap">
    {sec_label(label)}
    <h2 class="closing-title rv">{esc(h2)}</h2>
    {'<p class="lead">%s</p>' % esc(p) if p else ''}
    <a class="mega" href="{TEL}" aria-label="Call {PHONE}" data-heat-text><span>{PHONE}</span></a>
    <div class="closing-foot">
      <p class="actions">{first or b} {out_link(WA, 'Chat on WhatsApp')}</p>
      <dl class="hours mono"><dt>{esc(hk)}</dt><dd>{''.join('<span>%s</span>' % esc(x) for x in hv)}</dd></dl>
    </div>
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span>%s</summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), PLUS, ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def thermo(ctx, d, lazy=True, intro=False, more=''):
    """The thermal compare over the 18 real jobs: the after photo opens through the before photo as an iris, driven by
    the rail (CLOGGED .. CLEAR). script.js does the rest. `intro` plays it once on load (the hero)."""
    first, alt, n = d['ba'][0], d['ba_alt'], len(d['ba'])
    fx, fy = BA_FOCUS.get(first, (50, 44))
    focus = ';'.join('%s:%d,%d' % (k, v[0], v[1]) for k, v in sorted(BA_FOCUS.items()))
    return f'''<figure class="thermo" data-thermo{' data-intro' if intro else ''} data-pairs="{','.join(d['ba'])}" data-focus="{focus}">
  <div class="thermo-view frame" style="--fx:{fx}%;--fy:{fy}%">
    {ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'thermo-before', lazy)}
    {ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'thermo-after', lazy)}
    <i class="thermo-ring" aria-hidden="true"></i>
    <span class="thermo-tag is-before mono">Before</span><span class="thermo-tag is-after mono">After</span>
    <p class="thermo-read mono"><span>Airflow</span><output class="thermo-state">Restricted</output></p>
  </div>
  <div class="rail">
    <div class="rail-track">
      <i class="rail-ticks" aria-hidden="true"></i><i class="rail-ticks is-cool" aria-hidden="true"></i>
      <input class="rail-input" type="range" min="0" max="100" value="0" step="5" aria-label="Slide between the before and after photo">
      <span class="rail-thumb" aria-hidden="true"><i>{GRIP}</i></span>
    </div>
    <span class="rail-end is-hot mono">Clogged</span><span class="rail-end is-cool mono">Clear</span>
  </div>
  <figcaption class="thermo-cap">
    <span class="thermo-jobs"><button type="button" class="thermo-prev" aria-label="Previous job">{CHEV_L}</button><button type="button" class="thermo-next" aria-label="Next job">{CHEV_R}</button><span class="thermo-count mono" aria-live="polite">Job 1 of {n}</span></span>
    {more}
  </figcaption>
</figure>'''


def before_after(ctx, d, lazy=True):
    """Before/after on an inner page: the same thermal compare, on a coal plate with its own small haze."""
    return '<div class="compare">%s</div>' % thermo(ctx, d, lazy, more=more_link(ctx, '/gallery/', 'See more photos') if ctx.kind != 'gallery' else '')


def review_stage(rev):
    """Real Google reviews, one large quote at a time (arrows, drag, swipe, arrow keys). Without JavaScript: a list."""
    items = rev['items']
    quotes = ''.join(
        '<li class="quote%s"><figure><blockquote>%s</blockquote><figcaption><b>%s</b><span class="mono">%s <i aria-hidden="true">/</i> Google</span></figcaption></figure></li>' % (
            ' is-on' if i == 0 else '', esc(r['text']), esc(reviewer(r)), esc(r['when'])) for i, r in enumerate(items))
    ticks = '<i class="is-on"></i>' + '<i></i>' * (len(items) - 1)
    return f'''<div class="stage" data-stage tabindex="0" role="group" aria-roledescription="carousel" aria-label="Customer Reviews">
  <ol class="stage-list">{quotes}</ol>
  <div class="stage-nav">
    <button type="button" class="stage-prev" aria-label="Previous review">{CHEV_L}</button><button type="button" class="stage-next" aria-label="Next review">{CHEV_R}</button>
    <span class="stage-count mono" aria-live="polite">1 / {len(items)}</span>
    <span class="stage-ticks" aria-hidden="true">{ticks}</span>
  </div>
</div>'''


def review_list(rev, limit=None):
    """Real Google reviews as a plain list (the ten on the live booking page)."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="reviews">%s</div>' % ''.join(
        '<figure class="review lit">%s<blockquote>%s</blockquote><figcaption><b>%s</b><span class="mono">%s <i aria-hidden="true">/</i> Google</span></figcaption></figure>' % (
            STARS, esc(r['text']), esc(reviewer(r)), esc(r['when'])) for r in items)


def stat_list(stats, cls=''):
    """stats: (value, label) pairs, all real figures from the live site, as huge display numerals."""
    return '<dl class="numerals %s">%s</dl>' % (cls, ''.join(
        '<div class="rv"><dt class="mono">%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats))


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (TICK, ctx.rich(i)) for i in items)


def step_list(items, states=None):
    """Steps on the heat line: ember at the first, cool at the last. `states` are the mono words over each heading;
    by default they count the steps."""
    n = len(items)
    out = []
    for i, s in enumerate(items):
        word = states[i] if states and i < len(states) else 'Step %d of %d' % (i + 1, n)
        t = i / (n - 1) if n > 1 else 0
        out.append('<li class="heat-step" style="--tc:%s"><p class="heat-state mono"><b>%02d</b><i aria-hidden="true">/</i><span>%s</span></p><h3>%s</h3><p>%s</p></li>' % (
            ramp(t), i + 1, esc(word), esc(s['h']), esc(s['p'])))
    return '<ol class="heatline" data-heatline>%s</ol>' % ''.join(out)


def burner_list(ctx, items, numbered=True, tag='h3', tap=False, cls='', skip=''):
    """Burner rows: big display titles; one row is open and shows its description and a small photo.
    items: {href, title, desc, img}. `tap`: on touch screens the rows stay closed and get a plus button (areas);
    otherwise they are simply all open on touch (services)."""
    rows = []
    for i, c in enumerate(x for x in items if not (skip and x['href'].endswith('/%s/' % skip))):
        rid = 'row-' + re.sub(r'[^a-z0-9]+', '-', c['href'].lower()).strip('-')
        num = '<span class="burner-n mono">%02d</span>' % (i + 1) if numbered else ''
        toggle = ('<button class="burner-toggle" type="button" aria-expanded="false" aria-controls="%s" aria-label="%s">%s</button>' % (
            rid, esc(c['title']), PLUS)) if tap else ''
        photo = '<span class="burner-photo frame">%s</span>' % ctx.img(c['img']) if c.get('img') else ''
        more = ('<div class="burner-more" id="%s"><div class="burner-more-in"><p class="burner-desc">%s</p>%s</div></div>' % (rid, esc(c['desc']), photo)) if c.get('desc') else ''
        rows.append('<li class="burner%s"><a class="burner-link" href="%s">%s<%s class="burner-title">%s</%s><span class="burner-go" aria-hidden="true">%s</span></a>%s%s</li>' % (
            ' is-on' if i == 0 else '', ctx.url(c['href']), num, tag, esc(c['title']), tag, ARROW, toggle, more))
    return '<ul class="burners%s%s%s" data-burners>%s</ul>' % (' burners--n' if numbered else '', ' burners--tap' if tap else '', ' ' + cls if cls else '', ''.join(rows))


def card_grid(ctx, items, eager=0, cls=''):
    """Cards with photo, title and one line: services, areas, articles. Coal plates whose edge catches the pointer light."""
    return '<div class="cards %s">%s</div>' % (cls, ''.join(
        '<a class="card lit" href="%s"><span class="card-photo frame">%s</span><span class="card-body"><strong>%s</strong><span>%s</span></span><span class="card-go" aria-hidden="true">%s</span></a>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']), ARROW)
        for i, c in enumerate(items)))


def area_groups(ctx, groups, skip='', rich=False):
    """The twelve service areas in their two groups. `rich`: burner rows with description and picture (the homepage);
    otherwise plain rows of names."""
    out = ''
    for g in groups:
        head = '<h3 class="mini mono">%s</h3>' % esc(g['h2'] if rich else g['h2'].replace(' Service Zones', ''))
        if rich:
            out += '<div class="area-col">%s<p class="area-note">%s</p>%s</div>' % (head, esc(g['p']), burner_list(ctx, g['cards'], numbered=False, tag='span', tap=True, cls='burners--sm'))
        else:
            cards = [dict(c, desc='', img=None) for c in g['cards']]
            out += '<div class="area-col">%s%s</div>' % (head, burner_list(ctx, cards, numbered=False, tag='span', cls='burners--sm burners--plain', skip=skip))
    return '<div class="area-cols">%s</div>' % out


def h1_lines(text, pattern):
    """The headline in set lines (word counts per line). Falls back to the plain text if the words do not add up."""
    words = text.split()
    if sum(pattern) != len(words):
        return esc(text)
    out, i = [], 0
    for n in pattern:
        out.append('<span class="line">%s</span>' % esc(' '.join(words[i:i + n])))
        i += n
    return ' '.join(out)


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    van = 'srcset="%s 900w, %s 1620w" sizes="(min-width: 960px) 58vw, 92vw"' % (ctx.pic('van-900.webp'), ctx.pic('van.webp'))
    rating = ''.join('<div><dt class="mono">%s</dt><dd>%s%s</dd></div>' % (esc(label), esc(value), STARS if i == 0 else '') for i, (value, label) in enumerate(rv['stats'][:2]))
    body = f'''<section class="hero" data-heat-host>
  <div class="haze" aria-hidden="true"><i class="haze-a"></i><i class="haze-b"></i><i class="haze-wash"></i><i class="haze-c"></i><i class="haze-grain"></i></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <h1 class="hero-title">{h1_lines(h['h1'], (1, 2, 1, 2))}</h1>
      <div class="hero-pitch">
        <p class="lead">{esc(h['sub'])}</p>
        <p class="actions" data-dock-hide>{book_link(ctx)} {call_link()}</p>
      </div>
      <ul class="trust mono">{''.join('<li>%s</li>' % esc(t) for t in h['trust'])}</ul>
    </div>
    {thermo(ctx, d, lazy=False, intro=True, more=more_link(ctx, '/gallery/', 'See more photos'))}
  </div>
</section>
<section class="sec" id="services">
  <div class="wrap">
    {sec_head('Services', 'What We Do', esc(si['sub']))}
    {burner_list(ctx, si['rows'])}
    <p class="sec-foot">{more_link(ctx, '/services/', 'View All Services')}</p>
  </div>
</section>
<section class="sec sec--heat" id="process">
  <div class="wrap">
    {sec_head('Process', cl['process']['h2'], esc(cl['process']['p']))}
    {step_list(cl['process']['steps'], states=('Restricted', 'Clearing', 'Clear'))}
  </div>
</section>
<section class="sec sec--about" id="about">
  <div class="wrap">
    {sec_label('About')}
    <div class="about-grid">
      <figure class="about-photo rv"><span class="frame">{ctx.img(ab['img'], attrs=van)}</span><figcaption><b>{esc(ab['card']['h3'])}</b><span>{esc(ab['card']['p'])}</span></figcaption></figure>
      <div class="about-way rv">
        <h2 class="sec-title">{esc(ab['h1'])}</h2>
        <p class="sec-lead">{ctx.rich(ab['story'][1])}</p>
        <h3 class="mini mono">{esc(ab['way']['h2'])}</h3>
        {check_list(ctx, ab['way']['list'])}
        <p class="sec-foot">{more_link(ctx, '/about/', ab['h1'])}</p>
      </div>
    </div>
    {stat_list([(n['value'], n['label']) for n in ab['numbers'][:2]], 'numerals--2')}
  </div>
</section>
<section class="sec sec--coal" id="reviews">
  <div class="wrap">
    {sec_head('Reviews', 'Customer Reviews', esc(bk['reviews']['p']))}
    <div class="reviews-grid">
      <div class="rating-col"><dl class="rating">{rating}</dl>{more_link(ctx, '/reviews/', 'Read All Reviews')}</div>
      {review_stage(bk['reviews'])}
    </div>
  </div>
</section>
<section class="sec" id="areas">
  <div class="wrap">
    {sec_head('Service Areas', ai['h1'], esc(ai['sub']))}
    {area_groups(ctx, ai['groups'], rich=True)}
  </div>
</section>
<section class="sec sec--faq" id="faq">
  <div class="wrap faq-grid">
    {sec_head('FAQ', 'Frequently Asked Questions', 'Common questions about dryer vent maintenance.', extra='<p class="sec-foot">%s</p>' % more_link(ctx, '/faq/', 'View All FAQs'))}
    {faq_list(ctx, h['faq'], 'home-faq')}
  </div>
</section>
{cta(ctx, d, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, d, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="sec sec--flush"><div class="wrap">{card_grid(ctx, si['rows'], eager=3)}</div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'sec--coal', 'Gallery')}
{cta(ctx, d, d['about']['cta']['h2'])}'''
    return layout(ctx, d, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = '<div class="split"><div class="split-text">%s%s</div></div>' % (''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']), check_list(ctx, s['why']['list']))
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why)}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), 'sec--coal', 'Process')}
{section(d['services_index']['h1'], burner_list(ctx, others[:3]) + '<p class="sec-foot">%s</p>' % more_link(ctx, '/services/', 'View All Services'), '', '', '', 'Services')}
{cta(ctx, d, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, d, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p'])) for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d, d['about']['cta']['h2'])
    return layout(ctx, d, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones">%s</dl>' % ''.join('<div><dt class="mono">%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="label mono">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']))}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', 'sec--coal')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']))}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']), '', '', '', 'Service Areas')}
{cta(ctx, d, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, d, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
<section class="sec sec--flush"><div class="wrap">{card_grid(ctx, ax['cards'], eager=3, cls='cards--wide')}</div></section>
{cta(ctx, d, d['about']['cta']['h2'])}'''
    return layout(ctx, d, ax['meta'], body, '/articles/')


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
    related = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(r['href']), esc(r['title'])) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False) + f'''
<div class="sec sec--flush"><div class="wrap article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box plate lit"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav class="aside-nav" aria-label="Keep reading"><h2 class="mini mono">Keep Reading</h2><ul class="link-list">%s</ul></nav>' % related if related else ''}
  </aside>
</div></div>
{cta(ctx, d, fin['h2'], fin['p'])}'''
    return layout(ctx, d, a['meta'], body, '/articles/')


def page_about(ctx, d):
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return esc(v)
    rows = '<dl class="details">%s</dl>' % ''.join('<div><dt class="mono">%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="sec sec--flush"><div class="wrap">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</div></section>
<section class="sec story"><div class="wrap"><div class="prose">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', 'sec--coal')}
{section(ab['details']['h2'], rows)}
{cta(ctx, d, ab['cta']['h2'])}'''
    return layout(ctx, d, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="sec sec--flush"><div class="wrap">{faq_list(ctx, f['items'], 'faq')}</div></section>
{cta(ctx, d, f['cta']['h2'], f['cta']['p'], first='<a class="btn" href="%s">Contact Us%s</a>' % (ctx.url('/contact/'), ARROW), label='Contact')}'''
    return layout(ctx, d, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s"><span class="frame">%s</span><span class="shot-cap">%s</span></button>' % (
        esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="sec sec--flush"><div class="wrap"><div class="gallery">{figs}</div></div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'sec--coal')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="btn btn--sm btn--ghost">Close</button></form></dialog>
{cta(ctx, d, d['about']['cta']['h2'])}'''
    return layout(ctx, d, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = out_link(r['rate']['href'], r['rate']['btn'], 'btn')
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="sec sec--flush"><div class="wrap">{stat_list(r['stats'], 'numerals--4')}</div></section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), 'sec--coal')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, d, r['rate']['text'][0], r['rate']['text'][1], first=rate, label='Reviews')}'''
    return layout(ctx, d, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band = ''.join('<li>%s</li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="band band--book">
  <div class="wrap band-grid">
    <div class="band-copy">
      {crumbs(ctx, [('', 'Book Online')])}
      <h1 class="band-title">{esc(b['h1'])}</h1>
      <p class="lead">{esc(b['promise'])}</p>
      <p class="actions" data-dock-hide><button class="btn btn--xl" type="button" data-demo-book>{esc(b['btn'])}{ARROW}</button> {call_link()} {out_link(b['wa'], 'Chat on WhatsApp')}</p>
      <p class="note">{esc(b['note'])}</p>
      <p class="note rated">{STARS} <span>{esc(b['rating'])}</span></p>
      <ul class="trust mono">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
    </div>
  </div>
  <div class="wrap"><i class="temp-line" aria-hidden="true"></i></div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), '', 'Process')}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'sec--coal', 'Gallery')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']))}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="serving"><p class="mini mono">Proudly serving</p><ul class="trust mono">%s</ul></div>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')), 'sec--coal', 'Reviews')}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), '', 'FAQ')}
{cta(ctx, d, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, d, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div class="lit"><dt class="mono">%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="sec sec--flush"><div class="wrap contact">
  <div>
    <h2 class="sec-title sec-title--sm">{esc(c['form_h2'])}</h2><p class="note">{esc(c['form_note'])}</p>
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
      <button class="btn" type="submit">{esc(c['submit'])}{ARROW}</button>
    </form>
  </div>
  <div><h2 class="sec-title sec-title--sm">Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</div></section>
{cta(ctx, d, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, d, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), '', 'Process')}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), 'sec--coal')}
{cta(ctx, d, t['help']['h'], t['help']['p'], first='<a class="btn" href="%s">Call %s%s</a>' % (TEL, PHONE, ARROW), label='Contact')}'''
    return layout(ctx, d, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = [{'href': l['href'], 'title': l['title'], 'desc': '', 'img': None} for l in n['popular']['links']]
    body = f'''<section class="band band--lost">
  <div class="wrap band-grid">
    <div class="band-copy">
      <p class="label mono">Error 404</p>
      <h1 class="band-title">{esc(n['h1'])}</h1>
      <p class="lead">{esc(n['sub'])}</p>
      <p class="actions"><a class="btn" href="{ctx.url('/')}">Back to Home{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
    </div>
  </div>
  <div class="wrap"><i class="temp-line" aria-hidden="true"></i></div>
</section>
{section(n['popular']['h2'], burner_list(ctx, links, tag='span', cls='burners--sm burners--plain'), '', esc(n['popular']['p']))}
{cta(ctx, d, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, d, n['meta'], body)
