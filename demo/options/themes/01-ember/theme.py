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
DOWN = _ico('down', '<path d="M12 3v17M6 14l6 6 6-6"/>')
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
            t = (seen[0] - 1) / (total - 1) if total > 1 else 1.0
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
    if ctx.kind != 'home':
        js_flag = '<link rel="stylesheet" href="%s">\n' % ctx.asset('inner.css') + js_flag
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
      <nav class="footer-nav" aria-label="Explore"><h2 class="mono">Explore</h2><ul>{explore}</ul></nav>
      <nav class="footer-nav" aria-label="Services"><h2 class="mono">Services</h2><ul>{services}</ul></nav>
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


def page_header(ctx, trail, h1, sub='', actions=True, btn='Book Now', extra='', side='', cls='', h1_html=''):
    """The dark band at the top of an inner page: mono breadcrumb, the page's h1, intro, actions, and the temperature line.
    `side` is what stands at the right of it (a photo, the rating); `cls` picks the layout; `h1_html` sets the h1 in parts."""
    act = '<p class="actions%s" data-dock-hide>%s %s</p>' % (' actions--pair' if len(btn) < 10 else '', book_link(ctx, btn), call_link()) if actions else ''
    size = ' band-title--long' if len(h1) > 40 else ''
    return f'''<section class="band {cls}">
  <div class="wrap band-grid">
    <div class="band-copy">
      {crumbs(ctx, trail)}
      <h1 class="band-title{size}">{h1_html or esc(unwidow(h1))}</h1>
      {extra}{'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {act}
    </div>
    {side}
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
    <h2 class="closing-title rv">{esc(unwidow(h2))}</h2>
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
        if len(it['a']) > 2 and it['a'][0].rstrip().endswith(':'):
            ans = '<p>%s</p><ul>%s</ul>' % (ctx.rich(it['a'][0]), ''.join('<li>%s</li>' % ctx.rich(a) for a in it['a'][1:]))
        else:
            ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span>%s</summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), PLUS, ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def thermo(ctx, d, lazy=True, intro=False, more='', start=''):
    """The thermal compare over the 18 real jobs: the after photo opens through the before photo as an iris, driven by
    the rail (CLOGGED .. CLEAR). script.js does the rest. `intro` plays it once on load (the hero)."""
    n = len(d['ba'])
    first = start if start in d['ba'] else d['ba'][0]
    job = d['ba'].index(first) + 1
    alt = d['ba_alt'] if job == 1 else {'before': 'Before, job %d' % job, 'after': 'After, job %d' % job}
    fx, fy = BA_FOCUS.get(first, (50, 44))
    focus = ';'.join('%s:%d,%d' % (k, v[0], v[1]) for k, v in sorted(BA_FOCUS.items()))
    return f'''<figure class="thermo" data-thermo{' data-intro' if intro else ''} data-pairs="{','.join(d['ba'])}" data-start="{job - 1}" data-focus="{focus}">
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
    <span class="thermo-jobs"><button type="button" class="thermo-prev" aria-label="Previous job">{CHEV_L}</button><button type="button" class="thermo-next" aria-label="Next job">{CHEV_R}</button><span class="thermo-count mono" aria-live="polite">Job {job} of {n}</span></span>
    {more}
  </figcaption>
</figure>'''


def proof(ctx, d, start='', sid='before-after'):
    """Before/after on an inner page: heading, rail and job buttons at the left, the photo at the right. The whole
    section is the heat host: it cools as the photo clears. `start` is the job shown first."""
    more = more_link(ctx, '/gallery/', 'See more photos') if ctx.kind != 'gallery' else ''
    return f'''<section class="sec proof" id="{sid}" data-heat-host>
  <div class="haze" aria-hidden="true"><i class="haze-a"></i><i class="haze-wash"></i><i class="haze-c"></i></div>
  <div class="wrap">
    {sec_label('Gallery')}
    <div class="proof-grid">
      <header class="proof-head"><h2 class="sec-title">Before and After</h2><p class="sec-lead">Drag the slider to see the difference.</p></header>
      {thermo(ctx, d, more=more, start=start)}
    </div>
  </div>
</section>'''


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


def review_list(rev):
    """The ten real Google reviews as a wall of coal plates of uneven width (inner.css sets the spans)."""
    return '<div class="wall">%s</div>' % ''.join(
        '<figure class="note-card lit">%s<blockquote>%s</blockquote><figcaption><b>%s</b><span class="mono">%s <i aria-hidden="true">/</i> Google</span></figcaption></figure>' % (
            STARS, esc(r['text']), esc(reviewer(r)), esc(r['when'])) for r in rev['items'])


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


def area_groups(ctx, groups):
    """The twelve service areas in their two groups, as burner rows with description and picture (the homepage)."""
    return '<div class="area-cols">%s</div>' % ''.join(
        '<div class="area-col"><h3 class="mini mono">%s</h3><p class="area-note">%s</p>%s</div>' % (
            esc(g['h2']), esc(g['p']), burner_list(ctx, g['cards'], numbered=False, tag='span', tap=True, cls='burners--sm')) for g in groups)


def name_links(links):
    """A run of large linked names, set like a sentence: the other areas, the other services, the popular pages.
    links: (url, name) pairs."""
    return '<ul class="names">%s</ul>' % ''.join('<li><a href="%s">%s</a></li>' % (u, esc(n)) for u, n in links)


def unwidow(text):
    """The live headlines carry a space before some question marks: keep the mark on the line of its word."""
    return re.sub(r' ([?!:])', '\u00a0\\1', text)


def reason(ctx, item):
    """'<strong>Name:</strong> text' -> heading and text. The colon stays in the document but is not drawn."""
    m = re.match(r'\s*<strong>(.*?):?</strong>:?\s*(.*)$', item, re.S)
    if not m:
        return '<p>%s</p>' % ctx.rich(item)
    return '<h3>%s<span class="colon">:</span></h3> <p>%s</p>' % (m.group(1), ctx.rich(m.group(2)))


def ladder(items):
    """Steps as tall rungs on an upright heat line (service pages, thank you)."""
    n = len(items)
    return '<ol class="ladder">%s</ol>' % ''.join(
        '<li style="--tc:%s"><p class="mono"><b>%02d</b></p><h3>%s</h3><p>%s</p></li>' % (ramp(i / (n - 1) if n > 1 else 0), i + 1, esc(x['h']), esc(x['p']))
        for i, x in enumerate(items))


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
    {area_groups(ctx, ai['groups'])}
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
    """A bank of six upright burners: one is open, the others are narrow until the pointer or the focus reaches them."""
    si = d['services_index']
    bank = ''.join(
        '<li class="slot%s"><a href="%s"><span class="slot-photo">%s</span><span class="slot-text"><strong class="slot-title">%s</strong><span class="slot-desc">%s</span></span><span class="slot-go" aria-hidden="true">%s</span></a></li>' % (
            ' is-on' if i == 0 else '', ctx.url(r['href']), ctx.img(r['img'], lazy=i > 0), esc(r['title']), esc(r['desc']), ARROW)
        for i, r in enumerate(si['rows']))
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub'], cls='band--wide') + f'''
<section class="bank-sec" aria-label="Services"><div class="wrap"><ul class="bank" data-bank>{bank}</ul></div></section>
{proof(ctx, d, 'ba16')}
{cta(ctx, d, d['about']['cta']['h2'])}'''
    return layout(ctx, d, si['meta'], body, '/services/')


# The real job each service page opens its before/after with (all 18 stay reachable from there).
SERVICE_JOB = {'cleaning': 'ba01', 'repairs': 'ba04', 'installations': 'ba05', 'inspection': 'ba18', 'bird-nest': 'ba07', 'bird-guard': 'ba08'}


def page_service(ctx, d, s):
    """One of the six services: photo band, then the reasons and the process beside a sticky index, proof, other services.
    s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    rows = d['services_index']['rows']
    name = next((r['title'] for r in rows if r['href'].endswith('/%s/' % s['slug'])), s['h1'])
    others = [(ctx.url(r['href']), r['title']) for r in rows if not r['href'].endswith('/%s/' % s['slug'])]
    btn = s['cta']['btn'] or 'Book Now'
    index = [('why', s['why']['h2']), ('process', s['process']['h2']), ('before-after', 'Before and After'), ('book', s['cta']['h2'])]
    toc = ''.join('<li style="--tc:%s"><a href="#%s">%s</a></li>' % (ramp(i / (len(index) - 1)), k, esc(unwidow(t))) for i, (k, t) in enumerate(index))
    photo = '<figure class="band-photo frame">%s</figure>' % ctx.img(s['why']['img'], lazy=False)
    body = page_header(ctx, [('/services/', 'Services'), ('', name)], s['h1'], s['sub'], side=photo, cls='band--photo') + f'''
<div class="wrap side">
  <nav class="side-index" aria-label="On this page" data-spy><ol>{toc}</ol></nav>
  <div class="side-main">
    <section class="side-sec" id="why">
      {sec_label('Why')}
      <h2 class="sec-title">{esc(s['why']['h2'])}</h2>
      {''.join('<p class="side-lead">%s</p>' % ctx.rich(p) for p in s['why']['p'])}
      <ul class="hob">{''.join('<li class="lit"><i class="hob-ring" aria-hidden="true"></i>%s</li>' % reason(ctx, x) for x in s['why']['list'])}</ul>
    </section>
    <section class="side-sec" id="process">
      {sec_label('Process')}
      <h2 class="sec-title">{esc(s['process']['h2'])}</h2>
      <p class="side-lead">{esc(s['process']['p'])}</p>
      {ladder(s['process']['steps'])}
    </section>
  </div>
</div>
{proof(ctx, d, SERVICE_JOB.get(s['slug'], ''))}
<section class="sec sec--names"><div class="wrap">
  {sec_label('Services')}
  <h2 class="sec-title sec-title--sm">{esc(d['services_index']['h1'])}</h2>
  {name_links(others)}
</div></section>
{cta(ctx, d, s['cta']['h2'], btn=btn, sid='book')}'''
    return layout(ctx, d, s['meta'], body, '/services/')


def page_areas(ctx, d):
    """Two mosaics of six: one area large, five around it; the New Jersey one is mirrored."""
    ai = d['areas_index']
    out, jump = '', ''
    for k, g in enumerate(ai['groups']):
        sid = 'zone-%d' % (k + 1)
        jump += '<a class="more" href="#%s"><span>%s</span>%s</a>' % (sid, esc(g['h2'].replace(' Service Zones', '')), DOWN)
        tiles = ''.join('<li class="tile"><a href="%s"><span class="tile-photo frame">%s</span><span class="tile-name">%s</span><span class="tile-desc">%s</span></a></li>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=k > 0 or i > 2), esc(c['title']), esc(c['desc'])) for i, c in enumerate(g['cards']))
        out += section(g['h2'], '<ul class="mosaic%s">%s</ul>' % (' mosaic--flip' if k % 2 else '', tiles), sid, esc(g['p']), 'sec--coal' if k % 2 else 'sec--flush', 'Service Areas')
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub'], extra='', side='<p class="band-jump">%s</p>' % jump, cls='band--row') + out + cta(ctx, d, d['about']['cta']['h2'])
    return layout(ctx, d, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas: the place name set large, the neighbourhoods as a field of names, the local reasons beside
    the map stand-in, the other areas. a['serve']['zones'] = [{name, places[]}], a['map'] = h2, p, src."""
    m = re.match(r'^(.*? in) (.+)$', a['h1'])
    h1 = '<span class="h1-pre">%s</span> <span class="h1-place">%s</span>' % (esc(m.group(1)), esc(m.group(2))) if m else ''
    crumb = next((c['title'] for g in d['areas_index']['groups'] for c in g['cards'] if c['href'].endswith('/%s/' % a['slug'])), a['h1'])
    zones = ''.join('<div class="zone"><h3 class="mono">%s</h3><ul class="places">%s</ul></div>' % (
        esc(z['name']), ' '.join('<li>%s</li>' % esc(p) for p in z['places'])) for z in a['serve']['zones'])
    others = ''.join('<div><h3 class="mono">%s</h3>%s</div>' % (
        esc(g['h2'].replace(' Service Zones', '')), name_links([(ctx.url(c['href']), c['title']) for c in g['cards'] if not c['href'].endswith('/%s/' % a['slug'])])) for g in d['areas_index']['groups'])
    btn = a['btn'] or 'Book Now'
    photo = '<figure class="band-photo frame">%s</figure>' % ctx.img({'src': a['photo'], 'alt': crumb}, lazy=False)
    label = '<p class="label mono">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', crumb)], a['h1'], a['sub'], extra=label, btn=btn, side=photo, cls='band--place', h1_html=h1) + f'''
<section class="sec sec--serve"><div class="wrap">
  {sec_label('Service Areas')}
  <div class="serve-head"><h2 class="sec-title">{esc(a['serve']['h2'])}</h2><p class="sec-lead">{esc(a['serve']['p'])}</p></div>
  <div class="zones">{zones}</div>
</div></section>
<section class="sec sec--coal"><div class="wrap">
  {sec_label('Local')}
  <div class="local">
    <div class="local-why">
      <h2 class="sec-title">{esc(a['why']['h3'])}</h2>
      <ul class="local-list">{''.join('<li>%s</li>' % reason(ctx, x) for x in a['why']['list'])}</ul>
      <p class="actions">{book_link(ctx, a['why']['btn'] or 'Book Now')}</p>
    </div>
    <div class="local-map">
      <div class="map-plate">{ctx.embed(a['map']['src'], 'Map of the coverage area')}</div>
      <h2>{esc(a['map']['h2'])}</h2><p>{esc(a['map']['p'])}</p>
    </div>
  </div>
</div></section>
<section class="sec sec--names"><div class="wrap">
  {sec_label('Service Areas')}
  <h2 class="sec-title sec-title--sm">{esc(d['areas_index']['h1'])}</h2>
  <div class="names-cols">{others}</div>
</div></section>
{cta(ctx, d, d['about']['cta']['h2'], btn=btn)}'''
    return layout(ctx, d, a['meta'], body, '/areas/')


# The articles index is set like a front page: a lead story, three cards, a run of rows, a second feature, and again.
ART_PLAN = ['lead'] + ['card'] * 3 + ['row'] * 8 + ['wide'] + ['card'] * 3


def page_articles(ctx, d):
    ax = d['articles_index']
    n = len(ax['cards'])
    items = ''.join('<li class="art art--%s"><a href="%s"><span class="art-photo frame">%s</span><span class="art-text"><strong class="art-title">%s</strong><span class="art-desc">%s</span></span></a></li>' % (
        ART_PLAN[i] if i < len(ART_PLAN) else 'row', ctx.url(c['href']), ctx.img(c['img'], lazy=i > 0), esc(unwidow(c['title'])), esc(c['desc'])) for i, c in enumerate(ax['cards']))
    find = f'''<div class="find" role="search"><label class="mono" for="find">Find an article</label><input id="find" type="search" autocomplete="off" placeholder="smell, lint, gas, winter" data-find="#stories"><output class="mono" for="find" data-find-count>{n} articles</output></div>'''
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False, side=find, cls='band--row') + f'''
<section class="sec sec--flush" aria-label="Articles"><div class="wrap">
  <ul class="stories" id="stories">{items}</ul>
  <p class="find-none" hidden>No article has that word. <button type="button" class="more" data-find-clear><span>Show all articles</span></button></p>
</div></section>
{cta(ctx, d, d['about']['cta']['h2'])}'''
    return layout(ctx, d, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles, on coal. The contents stand at the left with a line that cools as you read; the text keeps
    one measure; figures run wider than the text. a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}]."""
    parts, toc, figs = [], [], 0
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append('<figure>%s<figcaption>%s</figcaption></figure>' % ('<span class="frame">%s</span>' % ctx.img(b['img'], lazy=figs > 0), esc(b['img']['alt'])))
            figs += 1
        elif b['t'] in ('h2', 'h3'):
            sid = ''
            if b['t'] == 'h2':
                toc.append(plain(b['html']))
                sid = ' id="part-%d"' % len(toc)
            parts.append('<%s%s>%s</%s>' % (b['t'], sid, unwidow(ctx.rich(b['html'])), b['t']))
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
        pic = '<span class="art-photo frame">%s</span>' % ctx.img(c['img']) if c else ''
        desc = '<span class="art-desc">%s</span>' % esc(c['desc']) if c else ''
        related += '<li class="art art--next"><a href="%s">%s<span class="art-text"><strong class="art-title">%s</strong>%s</span></a></li>' % (ctx.url(r['href']), pic, esc(unwidow(r['title'])), desc)
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    n = max(1, len(toc) - 1)
    contents = ''.join('<li style="--tc:%s"><a href="#part-%d">%s</a></li>' % (ramp(i / n), i + 1, unwidow(t)) for i, t in enumerate(toc))
    body = page_header(ctx, [('/articles/', 'Articles')], a['h1'], a['lead'], actions=False, cls='band--read') + f'''
<i class="read-line" aria-hidden="true" data-read></i>
<div class="read"><div class="wrap read-grid">
  <nav class="side-index" aria-label="In this article" data-spy><ol>{contents}</ol></nav>
  <div class="read-main">
    <article class="prose" data-read-text>{''.join(parts)}</article>
    <aside class="read-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></aside>
  </div>
</div></div>
{'<section class="sec next"><div class="wrap">%s<h2 class="sec-title sec-title--sm">Keep Reading</h2><ul class="stories">%s</ul><p class="sec-foot">%s</p></div></section>' % (sec_label('Articles'), related, more_link(ctx, '/articles/', 'All articles')) if related else ''}
{cta(ctx, d, fin['h2'], fin['p'])}'''
    return layout(ctx, d, a['meta'], body, '/articles/')


def page_about(ctx, d):
    """The van across the whole screen, three figures, the story with its first paragraph as a statement."""
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return '<span class="colon"> · </span><br>'.join(esc(x.strip()) for x in v.split('·'))
    rows = '<dl class="details">%s</dl>' % ''.join('<div><dt class="mono">%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    van = 'srcset="%s 900w, %s 1620w" sizes="100vw"' % (ctx.pic('van-900.webp'), ctx.pic('van.webp'))
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], cls='band--wide band--about') + f'''
<figure class="van">{ctx.img(ab['img'], lazy=False, attrs=van)}<figcaption class="wrap"><b>{esc(ab['card']['h3'])}</b><span>{esc(ab['card']['p'])}</span></figcaption></figure>
<section class="sec story"><div class="wrap">
  <p class="statement">{ctx.rich(ab['story'][0])}</p>
  <div class="story-cols">{''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][1:-1])}</div>
  {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
</div></section>
<section class="sec sec--heat"><div class="wrap">
  {sec_label('Process')}
  <div class="way"><h2 class="sec-title">{esc(ab['way']['h2'])}</h2>
  <div><ul class="way-list">{''.join('<li>%s<span>%s</span></li>' % (TICK, ctx.rich(x)) for x in ab['way']['list'])}</ul><p class="actions">{book_link(ctx)}</p></div></div>
</div></section>
<section class="sec"><div class="wrap">
  {sec_label('Contact')}
  <div class="way"><h2 class="sec-title sec-title--sm">{esc(ab['details']['h2'])}</h2>{rows}</div>
</div></section>
{cta(ctx, d, ab['cta']['h2'])}'''
    return layout(ctx, d, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    """The title stays at the left while the eleven questions pass at the right: the first answer is in the first screen."""
    f = d['faq']
    body = f'''<section class="band band--ask">
  <div class="wrap ask">
    <div class="ask-copy">
      {crumbs(ctx, [('', 'FAQ')])}
      <h1 class="band-title">{esc(f['h1'])}</h1>
      <p class="lead">{esc(f['sub'])}</p>
      <p class="actions">{call_link()}</p>
    </div>
    {faq_list(ctx, f['items'], 'faq')}
  </div>
</section>
{cta(ctx, d, f['cta']['h2'], f['cta']['p'], first='<a class="btn" href="%s">Contact Us%s</a>' % (ctx.url('/contact/'), ARROW), label='Contact')}'''
    return layout(ctx, d, f['meta'], body, '/faq/')


GALLERY_BIG = ('g-32.webp', 'g-35.webp', 'g-25.webp', 'g-11.webp')
GALLERY_WORDS = [('', 'All'), ('lint', 'Lint'), ('duct', 'Ducts'), ('exterior', 'Exterior'), ('bird', 'Birds')]


def page_gallery(ctx, d):
    """44 real job photos with their captions, four of them large. Word buttons narrow them by what the caption says;
    script.js opens a photo in the lightbox (arrows, swipe, Escape)."""
    g = d['gallery']
    figs = ''.join('<li class="shot%s"><button type="button" aria-label="Open photo: %s"><span class="frame">%s</span></button><p class="shot-cap">%s</p></li>' % (
        ' shot--big' if f['img']['src'] in GALLERY_BIG else '', esc(f['cap']), ctx.img(f['img'], lazy=i > 2), esc(f['cap'])) for i, f in enumerate(g['figs']))
    words = ''.join('<button type="button" data-word="%s" aria-pressed="%s">%s</button>' % (w, 'false' if w else 'true', t) for w, t in GALLERY_WORDS)
    side = '<div class="words" role="group" aria-label="Show photos of" data-words>%s<output class="mono" data-words-count>%d photos</output></div>' % (words, len(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False, side=side, cls='band--row band--gallery') + f'''
<section class="sec sec--flush" aria-label="Photos"><div class="wrap"><ul class="gallery">{figs}</ul></div></section>
{proof(ctx, d)}
<dialog class="lightbox" aria-label="Photo">
  <div class="lightbox-in">
    <div class="lightbox-view"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt="" width="720" height="1559" loading="lazy"></div>
    <div class="lightbox-bar"><p class="lightbox-cap" aria-live="polite"></p><span class="mono lightbox-count"></span>
      <div class="lightbox-nav"><button type="button" class="lightbox-prev" aria-label="Previous photo">{CHEV_L}</button><button type="button" class="lightbox-next" aria-label="Next photo">{CHEV_R}</button><button type="button" class="lightbox-close">Close</button></div></div>
  </div>
</dialog>
{cta(ctx, d, d['about']['cta']['h2'])}'''
    return layout(ctx, d, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = out_link(r['rate']['href'], r['rate']['btn'], 'btn')
    (score, score_l), rest = r['stats'][0], r['stats'][1:]
    side = '<dl class="score"><div class="score-main"><dt class="mono">%s</dt><dd>%s%s</dd></div>%s</dl>' % (
        esc(score_l), esc(score), STARS, ''.join('<div><dt class="mono">%s</dt><dd>%s</dd></div>' % (esc(b), esc(a)) for a, b in rest))
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub'], side=side, cls='band--score') + f'''
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), 'sec--flush', 'Reviews')}
<section class="sec sec--coal"><div class="wrap">
  {sec_label('Google')}
  <div class="way"><h2 class="sec-title">{esc(r['h2'])}</h2><div class="widget-plate">{ctx.embed(r['iframe'], 'Live Google reviews')}</div></div>
</div></section>
{cta(ctx, d, r['rate']['text'][0], r['rate']['text'][1], first=rate, label='Reviews')}'''
    return layout(ctx, d, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band = ''.join('<li>%s</li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    pic = next(r['img'] for r in d['services_index']['rows'] if r['href'].endswith('/inspection/'))
    body = f'''<section class="band band--book">
  <div class="wrap book">
    <div class="book-copy">
      {crumbs(ctx, [('', 'Book Online')])}
      <h1 class="band-title">{esc(b['h1'])}</h1>
      <p class="lead">{esc(b['promise'])}</p>
    </div>
    <div class="book-panel" data-dock-hide>
      <p class="rated">{STARS} <span>{esc(b['rating'])}</span></p>
      <button class="btn btn--xl" type="button" data-demo-book>{esc(b['btn'])}{ARROW}</button>
      <p class="note">{esc(b['note'])}</p>
      <p class="actions">{call_link()} {out_link(b['wa'], 'Chat on WhatsApp')}</p>
    </div>
    <ul class="book-sure">{''.join('<li>%s<span>%s</span></li>' % (TICK, esc(x)) for x in b['assurances'])}</ul>
  </div>
</section>
<section class="sec sec--heat"><div class="wrap">
  {sec_head('Process', b['steps']['h2'], esc(b['steps']['p']))}
  {step_list(b['steps']['items'], states=('Send', 'Schedule', 'Clean'))}
</div></section>
<section class="sec"><div class="wrap">
  {sec_label('Services')}
  <div class="included">
    <figure class="included-photo frame">{ctx.img(pic)}</figure>
    <div><h2 class="sec-title">{esc(b['included']['h2'])}</h2><p class="sec-lead">{esc(b['included']['p'])}</p>
    {check_list(ctx, b['included']['items'])}<p class="note">{esc(b['included']['note'])}</p></div>
  </div>
</div></section>
<section class="sec sec--coal"><div class="wrap">
  {sec_head('Reviews', b['reviews']['h2'], esc(b['reviews']['p']))}
  <div class="reviews-grid">
    <div class="rating-col"><dl class="rating rating--one"><div><dt class="mono">{esc(b['reviews']['count'])}</dt><dd>{esc(b['reviews']['score'])}{STARS}</dd></div></dl>{more_link(ctx, '/reviews/', 'Read all reviews')}
      <div class="serving"><p class="mono">Proudly serving</p><ul>{band}</ul></div></div>
    {review_stage(b['reviews'])}
  </div>
</div></section>
{proof(ctx, d, 'ba13')}
<section class="sec sec--faq2"><div class="wrap faq-grid">
  {sec_head('FAQ', b['faq']['h2'], esc(b['faq']['p']))}
  {faq_list(ctx, b['faq']['items'], 'booking-faq')}
</div></section>
{cta(ctx, d, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, d, b['meta'], body)


def page_contact(ctx, d):
    """The three direct ways across the first screen, then the form on its own plate. The demo guard stops it from sending.
    Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<li class="lit"><a href="%s"%s><span class="mono">%s</span><strong>%s</strong><span class="way-desc">%s</span><span class="more"><span>%s</span>%s</span></a></li>' % (
        esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['label']),
        re.sub(r'(\S+@)(\S+)', r'\1<wbr><span class="nowrap">\2</span>', esc(w['big'])), esc(w['desc']), esc(w['link'].replace('→', '').strip()), ARROW_OUT if w['href'].startswith('http') else ARROW) for w in c['ways'])

    def field(fid, label, typ, attrs='', cls=''):
        return '<div class="field %s"><label for="%s">%s</label><input id="%s" name="%s" type="%s" %s required aria-describedby="%s-err"><p class="field-err" id="%s-err" hidden></p></div>' % (cls, fid, esc(label), fid, fid, typ, attrs, fid, fid)
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False, side='<ul class="lines">%s</ul>' % ways, cls='band--contact') + f'''
<section class="sec sec--flush"><div class="wrap contact">
  <div class="contact-head">{sec_label('Contact')}<h2 class="sec-title">{esc(c['form_h2'])}</h2><p class="note">{esc(c['form_note'])}</p></div>
  <form class="form" id="contact-form" novalidate data-check>
    {field('name', 'Full Name *', 'text', 'autocomplete="name"', 'field--full')}
    {field('email', 'Email *', 'email', 'autocomplete="email" inputmode="email"', 'field--full')}
    {field('phone', 'Phone *', 'tel', 'autocomplete="tel" inputmode="tel"')}
    {field('phone2', 'Confirm Phone *', 'tel', 'inputmode="tel" autocomplete="off"')}
    {field('zip', 'ZIP code *', 'text', 'inputmode="numeric" autocomplete="postal-code"', 'field--zip')}
    <fieldset aria-describedby="service-err"><legend>Which service do you need? (select at least one) *</legend>
      <label><input type="checkbox" id="svc-cleaning" name="service" value="cleaning"> <span>Dryer Vent Cleaning</span></label>
      <label><input type="checkbox" id="svc-repair" name="service" value="repair"> <span>Repair</span></label>
      <label><input type="checkbox" id="svc-install" name="service" value="install"> <span>New Installation</span></label>
      <p class="field-err" id="service-err" hidden></p>
    </fieldset>
    <div class="field field--full"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="4"></textarea></div>
    <button class="btn btn--xl" type="submit">{esc(c['submit'])}{ARROW}</button>
  </form>
</div></section>
{cta(ctx, d, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, d, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    """The one page that is cool from the first pixel: the vent is as good as clear."""
    t = d['thanks']
    ring = '<div class="clear-ring" aria-hidden="true"><i></i><i></i><i></i>%s</div>' % TICK
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False, side=ring, cls='band--clear') + f'''
<section class="sec sec--flush"><div class="wrap">
  {sec_label('Process')}
  <div class="way"><div><h2 class="sec-title">{esc(t['next']['h2'])}</h2><p class="sec-lead">{esc(t['next']['p'])}</p></div>{ladder(t['next']['steps'])}</div>
</div></section>
<section class="sec sec--coal"><div class="wrap">
  {sec_head('Your visit', t['tips']['h2'], esc(t['tips']['p']))}
  <ul class="tips">{''.join('<li>%s</li>' % reason(ctx, x) for x in t['tips']['items'])}</ul>
</div></section>
{cta(ctx, d, t['help']['h'], t['help']['p'], first='<a class="btn" href="%s">Call %s%s</a>' % (TEL, PHONE, ARROW), label='Contact')}'''
    return layout(ctx, d, t['meta'], body)


def page_404(ctx, d):
    """404 with a clogged duct for a zero. The rail clears it, and the page cools."""
    n = d['notfound']
    links = name_links([(ctx.url(l['href']), l['title']) for l in n['popular']['links']])
    fig = thermo(ctx, d, lazy=False, start='ba13').replace('<div class="thermo-view', '<span class="lost-4" aria-hidden="true">4</span><div class="thermo-view', 1).replace('<div class="rail">', '<span class="lost-4" aria-hidden="true">4</span><div class="rail">', 1)
    body = f'''<section class="band band--lost" data-heat-host>
  <div class="haze" aria-hidden="true"><i class="haze-a"></i><i class="haze-wash"></i><i class="haze-c"></i></div>
  <div class="wrap lost">
    <div class="lost-copy">
      <p class="label mono">Error 404</p>
      <h1 class="band-title">{esc(n['h1'])}</h1>
      <p class="lead">{esc(n['sub'])}</p>
      <p class="actions"><a class="btn" href="{ctx.url('/')}">Back to Home{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
    </div>
    {fig}
  </div>
</section>
<section class="sec sec--names"><div class="wrap">
  {sec_head('Pages', n['popular']['h2'], esc(n['popular']['p']))}
  {links}
</div></section>
{cta(ctx, d, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, d, n['meta'], body)
