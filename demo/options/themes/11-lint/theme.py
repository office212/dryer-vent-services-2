"""LINT: blow it away.  Design option 11 for Dryer Vent Services.

The system is described in DESIGN.md. In short: the site is made of laundry-room materials.
    care label   .care-label   woven label with a stitched seam: services, information panels
    swatch       .swatch       fabric sample with pinked edges: reviews
    stitched     .stitched     name tape with a dashed stitch: areas, tags
    thread       .step-thread  thin teal line: steps, underlines
    photo        .frame / .porthole
    lint         data-lint="hero" (first screen of the homepage) / data-lint="dust" (inner page headers)

Every page is built from the helpers in the first half of this file, so 58 pages stay in one language.
All text comes from `d` (the live site). Interface wording added here: Menu, Close, Airflow, Blocked, Flowing, Clear,
Blow it clear, Clog it again, Before, After, Job N of 18, Previous job, Next job, View service, More about us.
"""
import re

from kit import *

FONTS = ('https://fonts.googleapis.com/css2?family=Figtree:wght@300..800'
         '&family=Fraunces:ital,opsz,wght,SOFT@0,9..144,300..700,100;1,9..144,300..700,100&display=swap')
THEME_COLOR = '#faf7f2'

# ------------------------------------------------------------------ drawn details (one hand: 2px stroke, round joins)
_SVG = '<svg class="%s" viewBox="0 0 %d %d" width="%d" height="%d" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">%s</svg>'


def _svg(cls, body, box=24, size=None, sw='2'):
    return _SVG % (cls, box, box, size or box, size or box, sw, body)


ARROW = _svg('arrow', '<path d="M4 12h15M13 6l6 6-6 6"/>', 24, 20)
ARROW_L = _svg('arrow', '<path d="M20 12H5M11 6l-6 6 6 6"/>', 24, 20)
CHECK = _svg('tick', '<path d="M5 12.5l4.5 4.5L19 7.5"/>', 24, 20)
PHONE_GLYPH = _svg('glyph', '<path d="M6.8 3.6h2.9l1.6 4.1-2 1.5a12 12 0 0 0 5.5 5.5l1.5-2 4.1 1.6v2.9a2 2 0 0 1-2.2 2A16.4 16.4 0 0 1 4.8 5.8a2 2 0 0 1 2-2.2z"/>', 24, 20, '1.8')
STAR = '<svg class="star" viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 2.6l2.75 5.9 6.35.8-4.67 4.42 1.2 6.38L12 16.98 6.37 20.1l1.2-6.38L2.9 9.3l6.35-.8z"/></svg>'
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)
HANDLE = _svg('handle-glyph', '<path d="M9 7l-5 5 5 5M15 7l5 5-5 5"/>', 24, 22)

# Care symbols: the grammar of a laundry care label (square, circle in a square, bars, dots, cross-out), one per service.
SYM = {
    # the tumble-dry sign with air leaving it
    'cleaning': '<rect x="4" y="9" width="30" height="30" rx="1.5"/><circle cx="19" cy="24" r="9.5"/><path d="M38.5 18h4M38.5 24h6.5M38.5 30h4"/>',
    # a duct taken round a corner, with two joints
    'repairs': '<path d="M5 14h23a9 9 0 0 1 9 9v20"/><path d="M5 26h17a3 3 0 0 1 3 3v14"/><path d="M14 14v12M25 34h12"/>',
    # a louvered wall cover
    'installations': '<rect x="7" y="7" width="34" height="34" rx="1.5"/><path d="M14 17.5h20M14 24h20M14 30.5h20"/>',
    # the round sign with the vanes of an airflow meter
    'inspection': '<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="2.2"/><path id="v" d="M24 20.6c-.4-4.6 1.9-8 6.3-9.3"/><path d="M24 20.6c-.4-4.6 1.9-8 6.3-9.3" transform="rotate(120 24 24)"/><path d="M24 20.6c-.4-4.6 1.9-8 6.3-9.3" transform="rotate(240 24 24)"/>',
    # a nest, crossed out the way a care label says "do not"
    'bird-nest': '<path d="M9 23c1.2 8.6 7 13.5 15 13.5S37.8 31.6 39 23"/><path d="M6 23h36"/><path d="M15 28.5l6 2.5M24 27.5l7 3"/><path d="M8 7l32 34M40 7L8 41"/>',
    # a cage guard
    'bird-guard': '<path d="M7 40V17a8 8 0 0 1 8-8h18a8 8 0 0 1 8 8v23z"/><path d="M15.5 9v31M24 9v31M32.5 9v31"/>',
    # extras in the same hand
    'label': '<rect x="7" y="7" width="34" height="34" rx="1.5"/><path d="M14 17.5h20M14 24h20M14 30.5h12"/>',
    'pin': '<circle cx="24" cy="24" r="17"/><circle cx="24" cy="24" r="6"/>',
}


def sym(name, size=48, cls='sym'):
    return _SVG % (cls, 48, 48, size, size, '2', SYM.get(name, SYM['label']).replace(' id="v"', ''))


# the three states of the thread that joins a row of steps: tangled, loosening, straight
_TH = '<svg class="step-thread %s" viewBox="0 0 %s" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" vector-effect="non-scaling-stroke" d="%s"/></svg>'
THREAD_H = [
    'M0 30 H26 C44 30 50 8 66 10 C84 12 84 46 66 48 C50 50 46 22 64 16 C86 9 104 34 96 47 C88 58 70 50 78 34 C86 18 112 12 124 26 C134 38 122 54 110 46 C100 38 116 22 134 24 C152 26 156 30 176 30 H300',
    'M0 30 H22 C34 30 36 16 48 16 S62 44 74 44 S88 19 100 19 S114 40 126 40 S140 23 152 23 S166 36 178 36 S192 27 204 27 S218 32 232 31 S252 30 262 30 H300',
    'M0 30 H300',
]
THREAD_V = [
    'M20 0 V20 C20 34 4 38 6 50 C8 64 34 64 35 50 C36 38 14 36 10 50 C5 66 24 80 33 74 C41 68 35 54 23 60 C11 66 7 86 17 96 C26 104 38 94 32 86 C26 78 14 90 16 104 C18 118 20 122 20 136 V300',
    'M20 0 V18 C20 28 10 30 10 40 S30 52 30 62 S12 73 12 83 S27 94 27 104 S14 114 14 124 S24 133 24 143 S17 151 17 160 S20 172 20 184 V300',
    'M20 0 V300',
]


def step_thread(i, n):
    """The piece of thread that leaves step i: tangled after the first, loosening in the middle, straight after the last."""
    k = 0 if i == 0 else (2 if i == n - 1 else 1)
    return (_TH % ('h', '300 60', THREAD_H[k])) + (_TH % ('v', '40 300', THREAD_V[k]))


# ------------------------------------------------------------------ pieces used on many pages
def layout(ctx, meta, body, current='', d=None):
    """The whole document: head, header with the real logo and navigation, main, footer, scripts."""
    nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    hours = ''
    if d:
        hrs = [r for r in d['about']['details']['rows'] if r[0] == 'Hours']
        if hrs:
            hours = '<li class="foot-hours"><span class="caps">%s</span> %s</li>' % (esc(hrs[0][0]), esc(hrs[0][1]))
    js = '<script>document.documentElement.classList.add("js")</script>\n'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, js)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="header-in">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home" data-lint-none>{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <div class="nav-links">{nav}</div>
      <div class="nav-extra">
        {book_link(ctx, 'Book Now')}
        {call_link()}
      </div>
    </nav>
    <a class="header-phone" href="{TEL}">{PHONE}</a>
    {book_link(ctx, 'Book Now', 'button small header-book')}
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-icon" aria-hidden="true"><i></i><i></i></span><span class="menu-word">Menu</span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <p class="foot-tagline" aria-hidden="true"><span>Cleaning</span> <span>Repairs</span> <span>Installations</span></p>
    <div class="footer-grid">
      <div class="foot-brand">
        <a class="foot-logo" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
        <p>Staten Island, New York<br>Serving homes across the area</p>
        {book_link(ctx, 'Book Online Now', 'button small')}
      </div>
      <nav aria-label="Explore"><h2 class="caps">Explore</h2><ul>{explore}</ul></nav>
      <nav aria-label="Services"><h2 class="caps">Services</h2><ul>{services}</ul></nav>
      <div class="foot-contact"><h2 class="caps">Get in touch</h2><ul>
        <li><a class="foot-phone" href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li>
        {hours}</ul></div>
    </div>
    <p class="footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
      <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


def book_link(ctx, label='Book Now', cls='button'):
    return '<a class="%s" href="%s"><span>%s</span>%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='phone-link'):
    return '<a class="%s" href="%s">%s<span>%s</span></a>' % (cls, TEL, PHONE_GLYPH, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span class="crumb-sep" aria-hidden="true">/</span> '.join(parts)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', cls=''):
    """Top of every inner page: breadcrumb, the page's h1, its intro line, and a photo where the live page has one.
    A light dusting of lint lies on it and drifts off as the page loads (script.js, data-lint="dust")."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    fig = '<figure class="ph-photo frame" data-lint-dense>%s</figure>' % ctx.img(photo, lazy=False) if photo else ''
    return f'''<section class="page-header{' has-photo' if photo else ''}{' ' + cls if cls else ''}" data-lint="dust">
  <div class="wrap">
    {crumbs(ctx, trail)}
    <div class="ph-grid">
      <div class="ph-copy" data-lint-light>
        <h1>{esc(h1)}</h1>
        {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
        {extra}{act}
      </div>
      {fig}
    </div>
  </div>
</section>'''


def section(title, body, sid='', lead='', cls='', more=''):
    """A section with the standard head: h2 on the left, the lead (already escaped HTML) on the right."""
    return f'''<section class="section{' ' + cls if cls else ''}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <header class="section-head">
      <h2>{esc(title)}</h2>
      {'<p class="lead">%s</p>' % lead if lead else ''}
    </header>
    {body}
    {'<p class="section-more">%s</p>' % more if more else ''}
  </div>
</section>'''


def block(body, cls='', sid=''):
    """A section without a heading of its own."""
    return '<section class="section%s"%s><div class="wrap">%s</div></section>' % (' ' + cls if cls else '', ' id="%s"' % sid if sid else '', body)


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing band. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="button" type="button" data-demo-book><span>%s</span>%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn)
    return f'''<section class="cta"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <h2>{esc(h2)}</h2>
    {'<p class="lead">%s</p>' % esc(p) if p else ''}
    <p class="actions">{first or b} {call_link()} <a class="more" href="{WA}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span><i class="faq-plus" aria-hidden="true"></i></summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True, pairs=None):
    """Before/after comparison over the 18 real jobs. script.js moves the seam and swaps the pair.
    `pairs` may give the same 18 jobs in another order (the homepage opens on the clearest one)."""
    pairs = pairs or d['ba']
    first = pairs[0]
    alt = d['ba_alt']
    n = len(pairs)
    return f'''<figure class="ba" data-pairs="{','.join(pairs)}">
  <div class="ba-view frame">
    {ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}
    {ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}
    <span class="tag before">Before</span><span class="tag after">After</span>
    <span class="ba-seam" aria-hidden="true"><span class="ba-handle">{HANDLE}</span></span>
    <input type="range" min="0" max="100" value="50" step="1" aria-label="Slide between the before and after photo">
  </div>
  <figcaption class="ba-bar">
    <span class="ba-count" aria-live="polite">Job <b>1</b> of {n}</span>
    <span class="ba-nav"><button type="button" class="round ba-prev" aria-label="Previous job">{ARROW_L}</button><button type="button" class="round ba-next" aria-label="Next job">{ARROW}</button></span>
  </figcaption>
</figure>'''


def job_picker(ctx, pairs, count=6):
    """Round portholes of the first jobs: press one and the comparison shows that job."""
    return '<div class="ba-picks" role="group" aria-label="Choose a job">%s</div>' % ''.join(
        '<button type="button" class="pick" data-job="%d" aria-pressed="%s" aria-label="Show job %d">%s</button>' % (
            i, 'true' if i == 0 else 'false', i + 1, ctx.img({'src': p + '-before.webp', 'alt': ''}))
        for i, p in enumerate(pairs[:count]))


SWATCH_TONES = ['t-linen', 't-mint', 't-paper', 't-teal']


def swatch(r, tone='t-linen'):
    """One real Google review as a fabric swatch with pinked edges."""
    return ('<figure class="swatch %s"><div class="swatch-in">%s<blockquote>%s</blockquote>'
            '<figcaption><b>%s</b><span>%s on Google</span></figcaption></div></figure>') % (
        tone, STARS, esc(r['text']), esc(reviewer(r)), esc(r['when']))


def review_list(rev, limit=None, pick=None):
    """Real Google reviews (the ten on the live booking page)."""
    items = rev['items']
    if pick:
        items = [items[i] for i in pick]
    elif limit:
        items = items[:limit]
    return '<div class="swatches">%s</div>' % ''.join(swatch(r, SWATCH_TONES[i % len(SWATCH_TONES)]) for i, r in enumerate(items))


def stat_list(stats):
    """stats: (value, label) pairs. All are real figures from the live site."""
    return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (CHECK, ctx.rich(i)) for i in items)


def step_list(items):
    n = len(items)
    return '<ol class="steps">%s</ol>' % ''.join(
        '<li>%s<span class="step-n" aria-hidden="true">%d</span><h3>%s</h3><p>%s</p></li>' % (step_thread(i, n), i + 1, esc(s['h']), esc(s['p']))
        for i, s in enumerate(items))


def care_label(ctx, row, lazy=True):
    """One service as a care label: its drawn symbol, a porthole of its real photo, title, text."""
    key = row['href'].strip('/').split('/')[-1]
    return ('<a class="care-label" href="%s"><span class="cl-top"><span class="cl-sym">%s</span><span class="porthole">%s</span></span>'
            '<h3>%s</h3><p>%s</p><span class="cl-foot caps"><span>View service</span>%s</span></a>') % (
        ctx.url(row['href']), sym(key), ctx.img(row['img'], lazy=lazy), esc(row['title']), esc(row['desc']), ARROW)


def care_labels(ctx, rows, eager=0):
    return '<div class="care-labels">%s</div>' % ''.join(care_label(ctx, r, lazy=i >= eager) for i, r in enumerate(rows))


def card_grid(ctx, items, eager=0, cls=''):
    """Cards with photo, title and one line: areas, articles."""
    return '<div class="cards%s">%s</div>' % (' ' + cls if cls else '', ''.join(
        '<a class="card" href="%s"><span class="frame">%s</span><strong>%s</strong><span class="card-text">%s</span></a>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']))
        for i, c in enumerate(items)))


def area_groups(ctx, groups, skip='', intro=True):
    """The twelve service areas as stitched labels, in two panels sewn together: New York and New Jersey."""
    out = ''
    for g in groups:
        links = ''.join('<li><a class="stitched" href="%s">%s</a></li>' % (ctx.url(c['href']), esc(c['title'])) for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div class="area-group"><h3>%s</h3>%s<ul class="labels">%s</ul></div>' % (
            esc(g['h2'].replace(' Service Zones', '')), '<p>%s</p>' % esc(g['p']) if intro else '', links)
    return '<div class="area-groups">%s</div>' % out


def spec(rows, cls=''):
    """A definition list in care-label style: (term, html) rows."""
    return '<dl class="spec%s">%s</dl>' % (' ' + cls if cls else '', ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(t), v) for t, v in rows))


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    w = h['h1'].split()
    lines = [' '.join(w[0:2]), ' '.join(w[2:4]), ' '.join(w[4:])] if len(w) == 6 else [h['h1']]
    h1 = ' '.join('<span class="l%s">%s</span>' % (' it' if i == 2 else '', esc(t)) for i, t in enumerate(lines))
    trust = ''.join('<li>%s</li>' % esc(t) for t in h['trust'])
    best = ['ba13', 'ba16', 'ba07', 'ba15', 'ba18', 'ba01']      # the clearest pairs first, then the rest in order
    jobs = [p for p in best if p in d['ba']] + [p for p in d['ba'] if p not in best]
    numbers = stat_list([(n['value'], n['label']) for n in ab['numbers']])
    body = f'''<section class="hero" data-lint="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy" data-lint-light>
      <h1>{h1}</h1>
      <p class="lead">{esc(h['sub'])}</p>
      <p class="actions">{book_link(ctx)} {call_link()}</p>
      <div class="airflow" data-airflow data-state="clear">
        <span class="caps airflow-name">Airflow</span>
        <ol class="airflow-scale" aria-hidden="true"><li>Blocked</li><li>Flowing</li><li>Clear</li></ol>
        <span class="sr" role="status">Airflow: Clear</span>
        <button type="button" class="airflow-btn">Clog it again</button>
      </div>
    </div>
    <figure class="hero-photo frame" data-lint-dense>
      {ctx.img({'src': 'ba15-after.webp', 'alt': d['ba_alt']['after']}, lazy=False)}
      <figcaption class="tag">After</figcaption>
    </figure>
  </div>
</section>
<section class="ribbon" aria-label="Dryer Vent Services">
  <ul class="trust wrap">{trust}</ul>
</section>
<section class="section services" id="services">
  <div class="wrap">
    <header class="section-head">
      <h2>What We Do</h2>
      <p class="lead">{esc(si['sub'])}</p>
    </header>
    {care_labels(ctx, si['rows'])}
    <p class="section-more">{more_link(ctx, '/services/', 'View All Services')}</p>
  </div>
</section>
<section class="section tone-teal proof" id="work">
  <div class="wrap proof-grid">
    <header class="proof-copy">
      <h2>Before and After</h2>
      <p class="lead">Drag the slider to see the difference.</p>
      <p class="section-more">{more_link(ctx, '/gallery/', 'See more photos')}</p>
    </header>
    {before_after(ctx, d, pairs=jobs)}
    {job_picker(ctx, jobs)}
  </div>
</section>
<section class="section process" id="process">
  <div class="wrap">
    <header class="section-head">
      <h2>{esc(cl['process']['h2'])}</h2>
      <p class="lead">{esc(cl['process']['p'])}</p>
    </header>
    {step_list(cl['process']['steps'])}
  </div>
</section>
<section class="section tone-linen about" id="about">
  <div class="wrap about-grid">
    <div class="about-media">
      <figure class="about-photo">
        <span class="frame">{ctx.img(ab['img'])}</span>
        <figcaption class="care-label panel"><strong>{esc(ab['card']['h3'])}</strong><span>{esc(ab['card']['p'])}</span></figcaption>
      </figure>
      {numbers}
    </div>
    <div class="about-copy">
      <h2>{esc(ab['h1'])}</h2>
      <p class="lead">{ctx.rich(ab['story'][1])}</p>
      <h3>{esc(ab['way']['h2'])}</h3>
      {check_list(ctx, ab['way']['list'])}
      <p class="section-more">{more_link(ctx, '/about/', 'More about us')}</p>
    </div>
  </div>
</section>
<section class="section reviews-sec" id="reviews">
  <div class="wrap reviews-grid">
    <header class="reviews-copy">
      <h2>Customer Reviews</h2>
      <p class="lead">{esc(bk['reviews']['p'])}</p>
      <p class="score"><b>{esc(bk['reviews']['score'])}</b>{STARS}<span>{esc(bk['reviews']['count'])}</span></p>
      <p class="section-more">{more_link(ctx, '/reviews/', 'Read All Reviews')}</p>
    </header>
    {review_list(bk['reviews'], pick=[0, 3, 7, 5])}
  </div>
</section>
<section class="section tone-linen areas" id="areas">
  <div class="wrap">
    <header class="section-head">
      <h2>{esc(ai['h1'])}</h2>
      <p class="lead">{esc(ai['sub'])}</p>
    </header>
    {area_groups(ctx, ai['groups'])}
  </div>
</section>
<section class="section faq-sec" id="faq">
  <div class="wrap faq-grid">
    <header class="faq-copy">
      <h2>Frequently Asked Questions</h2>
      <p class="lead">Common questions about dryer vent maintenance.</p>
      <p class="section-more">{more_link(ctx, '/faq/', 'View All FAQs')}</p>
    </header>
    {faq_list(ctx, h['faq'], 'home-faq')}
  </div>
</section>
{cta(ctx, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, h['meta'], body, '/', d)


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
{block(care_labels(ctx, si['rows'], eager=3), 'services')}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'tone-teal ba-section')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/', d)


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = '<div class="prose">%s</div>' % ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why, '', '', 'tone-linen split')}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), 'process')}
{section(d['services_index']['h1'], care_labels(ctx, others[:3]), '', '', 'tone-linen services', more_link(ctx, '/services/', 'View All Services'))}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/', d)


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p']), 'tone-linen' if i else '') for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, '/areas/', d)


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = spec([(z['name'], ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones']], 'zones care-label panel')
    extra = '<p class="tag label">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']))}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', 'tone-linen split')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']))}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug'], intro=False), '', '', 'tone-linen areas')}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/', d)


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
{block(card_grid(ctx, ax['cards'], eager=3, cls='articles'))}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, '/articles/', d)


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
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False, cls='article-header') + f'''
<div class="section article-sec"><div class="wrap article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box care-label panel"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav class="keep-reading" aria-label="Keep reading"><h2 class="caps">Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
  </aside>
</div></div>
{cta(ctx, fin['h2'], fin['p'])}'''
    return layout(ctx, a['meta'], body, '/articles/', d)


def page_about(ctx, d):
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return esc(v)
    rows = spec([(r[0], cell(r[1])) for r in ab['details']['rows']], 'details care-label panel')
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
{block(stat_list([(n['value'], n['label']) for n in ab['numbers']]), 'stats-sec')}
{block('<div class="prose story">%s<p class="callout"><strong>%s</strong> %s</p></div>' % (story, esc(ab['card']['h3']), esc(ab['card']['p'])), 'tone-linen')}
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', 'split')}
{section(ab['details']['h2'], rows, '', '', 'tone-linen split')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/', d)


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
{block(faq_list(ctx, f['items'], 'faq'), 'faq-sec narrow')}
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="button" href="%s"><span>Contact Us</span>%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, '/faq/', d)


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s"><span class="frame">%s</span><span class="shot-cap">%s</span></button>' % (
        esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
{block('<div class="gallery">%s</div>' % figs)}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'tone-teal ba-section')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="button small"><span>Close</span></button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/', d)


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="button" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
{block(stat_list(r['stats']), 'stats-sec')}
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), 'reviews-all')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), '', '', 'tone-linen')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/', d)


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band = ''.join('<li><span class="stitched">%s</span></li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header booking-header" data-lint="dust">
  <div class="wrap">
    {crumbs(ctx, [('', 'Book Online')])}
    <div class="ph-grid">
      <div class="ph-copy" data-lint-light>
        <h1>{esc(b['h1'])}</h1>
        <p class="lead">{esc(b['promise'])}</p>
        <p class="actions"><button class="button" type="button" data-demo-book><span>{esc(b['btn'])}</span>{ARROW}</button> {call_link()} <a class="more" href="{esc(b['wa'])}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
        <p class="note">{esc(b['note'])}</p>
      </div>
      <div class="care-label panel booking-panel">
        <p class="rating">{STARS} <span>{esc(b['rating'])}</span></p>
        <ul class="checks">{''.join('<li>%s<span>%s</span></li>' % (CHECK, esc(x)) for x in b['assurances'])}</ul>
      </div>
    </div>
  </div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), 'process')}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'tone-teal ba-section')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), 'split')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="band"><p>Proudly serving</p><ul class="labels">%s</ul></div>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')), 'tone-linen reviews-all')}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), 'faq-sec')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body, '', d)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="section contact-sec"><div class="wrap contact">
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
  <div class="care-label panel ways-panel"><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</div></section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/', d)


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), 'process')}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), 'tone-linen split')}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="button" href="%s"><span>Call %s</span>%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, t['meta'], body, '', d)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="labels link-list">%s</ul>' % ''.join('<li><a class="stitched" href="%s">%s</a></li>' % (ctx.url(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="page-header notfound-header" data-lint="dust">
  <div class="wrap">
    <div class="ph-grid">
      <div class="ph-copy" data-lint-light>
        <p class="tag label">Error 404</p>
        <h1>{esc(n['h1'])}</h1>
        <p class="lead">{esc(n['sub'])}</p>
        <p class="actions"><a class="button" href="{ctx.url('/')}"><span>Back to Home</span>{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
      </div>
    </div>
  </div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']), 'tone-linen')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body, '', d)
