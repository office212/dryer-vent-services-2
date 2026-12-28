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
Blow it clear, Clog it again, Before, After, Job N of 18, Previous job, Next job, View service, More about us, In this article,
Find an article, Previous photo, Next photo, Photo N of 44, Please fill this in.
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


def tidy(h1):
    """Some live headings have a space before ? or :. Keep the text, but never let the mark start a line."""
    return re.sub(r' ([?:])', '\u00a0\\1', esc(h1))


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', cls='', on_photo='', side=''):
    """Top of every inner page: breadcrumb, the page's h1, its intro line, and a photo where the live page has one.
    A light dusting of lint lies on it and drifts off as the page loads (script.js, data-lint="dust")."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    fig = '<figure class="ph-photo"><span class="frame">%s</span>%s</figure>' % (ctx.img(photo, lazy=False), on_photo) if photo else side
    return f'''<section class="page-header{' has-photo' if photo else ''}{' ' + cls if cls else ''}" data-lint="dust">
  <div class="wrap">
    {crumbs(ctx, trail)}
    <div class="ph-grid">
      <div class="ph-copy" data-lint-light>
        <h1>{tidy(h1)}</h1>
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
  <figcaption class="ba-bar"{' hidden' if n == 1 else ''}>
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


def review_wall(rev):
    """All ten reviews in three columns of about the same height (each goes to the shortest column), tones never side by side."""
    cols, high = [[], [], []], [0, 0, 0]
    for i, r in enumerate(rev['items']):
        k = high.index(min(high))
        cols[k].append(r)
        high[k] += len(r['text']) * (1.35 if i == 0 else 1) + 130
    tones = [['t-linen', 't-mint', 't-paper', 't-teal', 't-linen'], ['t-teal', 't-paper', 't-linen', 't-mint', 't-paper'], ['t-mint', 't-linen', 't-teal', 't-paper', 't-linen']]
    return '<div class="swatches wall">%s</div>' % ''.join(
        '<div class="wall-col">%s</div>' % ''.join(swatch(r, tones[k][j]) for j, r in enumerate(c)) for k, c in enumerate(cols))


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


def care_label(ctx, row, lazy=True, big=False, tone='', tag='h3'):
    """One service as a care label: its drawn symbol, its real photo (a porthole, or half the label when big), title, text."""
    key = row['href'].strip('/').split('/')[-1]
    photo = ctx.img(row['img'], lazy=lazy)
    cls = 'care-label' + (' big' if big else '') + (' ' + tone if tone else '')
    if big:
        return ('<a class="%s" href="%s">%s<span class="cl-photo">%s</span><div class="cl-body"><span class="cl-top"><span class="cl-sym">%s</span></span>'
                '<%s>%s</%s><span class="cl-text">%s</span><span class="cl-foot caps"><span>View service</span>%s</span></div></a>') % (
            cls, ctx.url(row['href']), TABS, photo, sym(key), tag, esc(row['title']), tag, esc(row['desc']), ARROW)
    return ('<a class="%s" href="%s">%s<span class="cl-top"><span class="cl-sym">%s</span><span class="porthole">%s</span></span>'
            '<%s>%s</%s><span class="cl-text">%s</span><span class="cl-foot caps"><span>View service</span>%s</span></a>') % (
        cls, ctx.url(row['href']), TABS, sym(key), photo, tag, esc(row['title']), tag, esc(row['desc']), ARROW)


TABS = '<i class="cl-tabs" aria-hidden="true"></i>'
# a line under weight is a chain of straight pieces that bends where the labels hang (x: 1000 = the width of the wrap, y: px)
LINES = ['-300,-26 47,22 423,29 537,60 713,63 802,48 978,44 1300,-22', '-300,-22 22,42 198,46 287,64 463,65 577,34 953,27 1300,-30']


def washing_line(ctx, rows):
    """The six services as labels of different size, hung on two washing lines."""
    by = {r['href'].strip('/').split('/')[-1]: r for r in rows}
    first = [('cleaning', True, ''), ('repairs', False, ''), ('installations', False, 't-mint')]
    second = [('bird-nest', False, 't-linen'), ('bird-guard', False, ''), ('inspection', True, '')]
    out = ''
    for i, line in enumerate((first, second)):
        out += '<div class="care-labels line line-%d"><svg class="line-thread" viewBox="0 0 1000 100" preserveAspectRatio="none" aria-hidden="true"><polyline vector-effect="non-scaling-stroke" points="%s"/></svg>%s</div>' % (
            i + 1, LINES[i], ''.join(care_label(ctx, by[k], big=big, tone=tone) for k, big, tone in line))
    return '<div class="washing">%s</div>' % out


def reasons(ctx, items, tag='h3'):
    """The reasons of a page as the panels of one big care label. The live text is "<strong>Name:</strong> sentence"."""
    out = ''
    for it in items:
        m = re.match(r'\s*<strong>(.*?):?</strong>:?\s*(.*)$', it, re.S)
        out += ('<li><%s>%s<span class="colon">:</span></%s> <p>%s</p></li>' % (tag, ctx.rich(m.group(1)), tag, ctx.rich(m.group(2)))) if m else '<li><p>%s</p></li>' % ctx.rich(it)
    return '<ul class="reasons">%s</ul>' % out


def service_chips(ctx, rows, skip=''):
    """Short way to the other services: symbol and name."""
    return '<ul class="svc-chips">%s</ul>' % ''.join(
        '<li><a href="%s">%s<span>%s</span>%s</a></li>' % (ctx.url(r['href']), sym(r['href'].strip('/').split('/')[-1], 40), esc(r['title']), ARROW)
        for r in rows if not (skip and r['href'].endswith('/%s/' % skip)))


def proof(ctx, d, pairs, more=True, tone='tone-teal'):
    """Before/after on teal: words on the left, the comparison on the right."""
    link = '<p class="section-more">%s</p>' % more_link(ctx, '/gallery/', 'See more photos') if more else ''
    return f'''<section class="section {tone} proof">
  <div class="wrap proof-grid">
    <header class="proof-copy"><h2>Before and After</h2><p class="lead">Drag the slider to see the difference.</p>{link}</header>
    {before_after(ctx, d, pairs=pairs)}
    {job_picker(ctx, pairs) if len(pairs) > 2 else ''}
  </div>
</section>'''


def best_pairs(d):
    best = ['ba13', 'ba16', 'ba07', 'ba15', 'ba18', 'ba01']      # the clearest pairs first, then the rest in order
    return [p for p in best if p in d['ba']] + [p for p in d['ba'] if p not in best]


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
    jobs = best_pairs(d)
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
    {washing_line(ctx, si['rows'])}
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
    """One long woven label with six panels; beside it a photo that changes with the panel being read."""
    si = d['services_index']
    rows = [(r['href'].strip('/').split('/')[-1], r) for r in si['rows']]
    jump = '<nav class="sym-sheet" aria-label="Services on this page"><ul>%s</ul></nav>' % ''.join(
        '<li><a href="#%s">%s<span>%s</span></a></li>' % (k, sym(k), esc(r['title'])) for k, r in rows)
    panels = ''.join(
        '<article class="ll-panel" id="%s"><span class="ll-sym">%s</span><div class="ll-copy"><h2><a href="%s">%s</a></h2><p>%s</p><span class="more" aria-hidden="true"><span>View service</span>%s</span></div><span class="ll-thumb frame">%s</span></article>' % (
            k, sym(k, 72), ctx.url(r['href']), esc(r['title']), esc(r['desc']), ARROW, ctx.img(r['img'])) for k, r in rows)
    stack = ''.join(ctx.img({**r['img'], 'alt': ''}, 'on' if i == 0 else '', lazy=False) for i, (k, r) in enumerate(rows))
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub'], side=jump, cls='services-header') + f'''
<section class="section rack-sec">
  <div class="wrap rack">
    <div class="rack-photo" aria-hidden="true"><div class="frame">{stack}</div></div>
    <div class="longlabel">{panels}</div>
  </div>
</section>
{proof(ctx, d, best_pairs(d), tone='tone-linen')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/', d)


# the before/after jobs that show the work of each service (cleaning and inspection: all of them / the exterior hoods)
SERVICE_PAIRS = {'repairs': ['ba15', 'ba17'], 'installations': ['ba05', 'ba04'], 'inspection': ['ba16', 'ba06'], 'bird-nest': ['ba07'], 'bird-guard': ['ba08']}


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    pairs = [p for p in SERVICE_PAIRS.get(s['slug'], []) if p in d['ba']] or best_pairs(d)
    lead = ''.join('<p class="lead">%s</p>' % ctx.rich(p) for p in s['why']['p'])
    seal = '<span class="seal">%s</span>' % sym(s['slug'], 56)
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img'], on_photo=seal, cls='service-header') + f'''
<section class="section tone-linen why-sec">
  <div class="wrap">
    <header class="section-head"><h2>{esc(s['why']['h2'])}</h2>{lead}</header>
    <div class="care-label sheet">{reasons(ctx, s['why']['list'])}</div>
  </div>
</section>
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), 'process')}
{proof(ctx, d, pairs)}
<section class="section more-services">
  <div class="wrap chips-grid">
    <header><h2>{esc(d['services_index']['h1'])}</h2><p class="section-more">{more_link(ctx, '/services/', 'View All Services')}</p></header>
    {service_chips(ctx, d['services_index']['rows'], s['slug'])}
  </div>
</section>
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/', d)


def page_areas(ctx, d):
    """Two panels sewn together, New York and New Jersey: twelve name tapes, each with its picture in a porthole."""
    ai = d['areas_index']
    panels = ''
    for i, g in enumerate(ai['groups']):
        rows = ''.join('<li><a href="%s"><span class="porthole">%s</span><div class="tape-copy"><h3>%s</h3><span>%s</span></div>%s</a></li>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=j > 1), esc(c['title']), esc(c['desc']), ARROW) for j, c in enumerate(g['cards']))
        panels += '<section class="area-group"><h2>%s</h2><p>%s</p><ul class="tapes">%s</ul></section>' % (esc(g['h2']), esc(g['p']), rows)
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub'], cls='areas-header') + f'''
<section class="section areas-index"><div class="wrap"><div class="area-groups">{panels}</div></div></section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ai['meta'], body, '/areas/', d)


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = ''.join('<div class="zone"><h3 class="caps">%s</h3><ul>%s</ul></div>' % (
        esc(z['name']), ''.join('<li>%s</li>' % esc(p) for p in z['places'])) for z in a['serve']['zones'])
    tag = '<figcaption class="tag">%s</figcaption>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], on_photo=tag, btn=a['btn'] or 'Book Now', cls='area-header') + f'''
<section class="section zones-sec">
  <div class="wrap">
    <header class="section-head"><h2>{esc(a['serve']['h2'])}</h2><p>{esc(a['serve']['p'])}</p></header>
    <div class="zones n{len(a['serve']['zones'])}">{zones}</div>
  </div>
</section>
<section class="section tone-linen local-sec">
  <div class="wrap local-grid">
    <div class="local-why"><h2>{esc(a['why']['h3'])}</h2>{reasons(ctx, a['why']['list'])}<p class="actions">{book_link(ctx, a['why']['btn'] or 'Book Now')}</p></div>
    <div class="local-map"><div class="map-sheet">{MAP_ART}{ctx.embed(a['map']['src'], 'Map of the coverage area')}</div><h2>{esc(a['map']['h2'])}</h2><p>{esc(a['map']['p'])}</p></div>
  </div>
</section>
<section class="section areas">
  <div class="wrap">
    <header class="section-head"><h2>{esc(d['areas_index']['h1'])}</h2></header>
    {area_groups(ctx, d['areas_index']['groups'], skip=a['slug'], intro=False)}
  </div>
</section>
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/', d)


# the map stand-in: a folded sheet with a sewn circle and a pin. It shows no streets, so it cannot be taken for a map of the area.
MAP_ART = ('<svg class="map-art" viewBox="0 0 600 420" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><g fill="none" stroke="currentColor">'
           '<circle class="ring" cx="300" cy="160" r="118"/><circle class="ring" cx="300" cy="160" r="176"/><path d="M300 206c-26-30-39-49-39-68a39 39 0 0 1 78 0c0 19-13 38-39 68z"/><circle cx="300" cy="138" r="13"/></g></svg>')

# the rhythm of the articles index: what each of the 28 cards is
ART_KIND = ['lead'] + ['side'] * 3 + ['trio'] * 3 + ['row'] * 6 + ['wide'] + ['row'] * 6 + ['trio'] * 3 + ['wide rev'] + ['row'] * 4


def page_articles(ctx, d):
    ax = d['articles_index']
    out = ''
    for i, c in enumerate(ax['cards']):
        kind = ART_KIND[i] if i < len(ART_KIND) else 'row'
        out += '<a class="art %s" href="%s"><span class="frame">%s</span><div class="art-copy"><h2>%s</h2><span class="art-text">%s</span></div></a>' % (
            kind, ctx.url(c['href']), ctx.img(c['img'], lazy=i > 3), tidy(c['title']), esc(c['desc']))
    find = ('<div class="find"><label for="find">Find an article</label><input id="find" type="search" autocomplete="off" aria-controls="art-index">'
            '<p class="find-note" role="status"></p></div>')
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False, side=find, cls='articles-header') + f'''
<section class="section articles-sec"><div class="wrap"><div class="art-index" id="art-index">{out}</div></div></section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, '/articles/', d)


def page_article(ctx, d, a):
    """One of the 28 articles. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}], a['box'] = h3, p, btn,
    a['related'] = [{href, title}], a['final'] = h2, p. The opening picture sits beside the title; the text keeps one quiet column."""
    blocks = list(a['blocks'])
    opening = blocks.pop(0)['img'] if blocks and blocks[0]['t'] == 'img' else None
    parts, toc, first_p = [], [], True
    for b in blocks:
        if b['t'] == 'img':
            parts.append('<figure><span class="frame">%s</span><figcaption>%s</figcaption></figure>' % (ctx.img(b['img']), esc(b['img']['alt'])))
        elif b['t'] in ('h2', 'h3'):
            sid = 'part-%d' % (len(toc) + 1)
            if b['t'] == 'h2':
                toc.append((sid, plain(b['html'])))
                parts.append('<h2 id="%s">%s</h2>' % (sid, ctx.rich(b['html'])))
            else:
                parts.append('<h3>%s</h3>' % ctx.rich(b['html']))
        elif b['t'] == 'p':
            parts.append('<p%s>%s</p>' % (' class="opening"' if first_p else '', ctx.rich(b['html'])))
            first_p = False
        elif b['t'] in ('ul', 'ol'):
            parts.append('<%s>%s</%s>' % (b['t'], ''.join('<li>%s</li>' % ctx.rich(i) for i in b['items']), b['t']))
        elif b['t'] == 'quote':
            parts.append('<blockquote>%s</blockquote>' % ctx.rich(b['html']))
    box = a['box'] or {'h3': 'Book Now', 'p': '', 'btn': 'Book Now'}
    cards = {c['href']: c for c in d['articles_index']['cards']}
    related = ''
    for r in a['related']:
        c = cards.get(r['href'])
        related += '<a class="art row" href="%s">%s<div class="art-copy"><h3>%s</h3>%s</div></a>' % (
            ctx.url(r['href']), '<span class="frame">%s</span>' % ctx.img(c['img']) if c else '', tidy(r['title']), '<span class="art-text">%s</span>' % esc(c['desc']) if c else '')
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    toc_html = '<nav class="toc" aria-label="In this article"><p class="caps">In this article</p><ol>%s</ol></nav>' % ''.join('<li><a href="#%s">%s</a></li>' % t for t in toc) if toc else ''
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False, photo=opening, cls='article-header') + f'''
<div class="read-thread" aria-hidden="true"><i></i></div>
<div class="section article-sec"><div class="wrap article-layout">
  {toc_html}
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box care-label panel"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
  </aside>
</div></div>
{'<section class="section tone-linen keep-sec"><div class="wrap keep-grid"><h2>Keep Reading</h2><div class="keep">%s</div></div></section>' % related if related else ''}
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
    rows = spec([(r[0], cell(r[1])) for r in ab['details']['rows']], 'details')
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    way = ''.join('<li>%s</li>' % esc(x) for x in ab['way']['list'])
    body = f'''<section class="page-header about-header" data-lint="dust">
  <div class="wrap">
    {crumbs(ctx, [('', 'About')])}
    <div class="ph-grid">
      <div class="ph-copy" data-lint-light><h1>{esc(ab['h1'])}</h1></div>
      <div class="ph-side"><p class="lead">{esc(ab['sub'])}</p><p class="actions">{book_link(ctx)} {call_link()}</p></div>
    </div>
    <figure class="van"><span class="frame">{ctx.img(ab['img'], lazy=False)}</span>
      <figcaption class="care-label panel"><strong>{esc(ab['card']['h3'])}</strong><span>{esc(ab['card']['p'])}</span></figcaption></figure>
  </div>
</section>
<section class="section story-sec"><div class="wrap story-grid">
  {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
  <div class="story">{story}</div>
</div></section>
<section class="section tone-linen way-sec"><div class="wrap way-grid">
  <div><h2>{esc(ab['way']['h2'])}</h2><ol class="way">{way}</ol></div>
  <div class="care-label panel details-panel"><h2>{esc(ab['details']['h2'])}</h2>{rows}</div>
</div></section>
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/', d)


def page_faq(ctx, d):
    """The title stays beside the eleven questions while they are read."""
    f = d['faq']
    body = f'''<section class="page-header faq-header" data-lint="dust">
  <div class="wrap">
    {crumbs(ctx, [('', 'FAQ')])}
    <div class="faq-grid">
      <header class="faq-copy" data-lint-light><h1>{esc(f['h1'])}</h1><p class="lead">{esc(f['sub'])}</p><p class="actions">{call_link()}</p></header>
      {faq_list(ctx, f['items'], 'faq')}
    </div>
  </div>
</section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="button" href="%s"><span>Contact Us</span>%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, '/faq/', d)


def page_gallery(ctx, d):
    """44 real job photos in four sewn blocks of eleven (two large, one tall, eight small). script.js opens them in the <dialog>."""
    g = d['gallery']

    def shot(i, f):
        return '<button type="button" class="shot" data-n="%d" aria-label="Open photo: %s"><span class="frame">%s</span></button>' % (i, esc(f['cap']), ctx.img(f['img'], lazy=i > 10))
    figs = [shot(i, f) for i, f in enumerate(g['figs'])]
    cut = [''.join('<div class="patch%s">%s</div>' % (' flip' if k % 22 else '', ''.join(figs[k:k + 11])) for k in ks) for ks in (range(0, 22, 11), range(22, len(figs), 11))]
    im = g['figs'][0]['img']
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False, cls='gallery-header', side='<p class="ph-side actions">%s %s</p>' % (book_link(ctx), call_link())) + f'''
<section class="section gallery-sec"><div class="wrap gallery">{cut[0]}</div></section>
{proof(ctx, d, best_pairs(d), more=False)}
<section class="section gallery-sec"><div class="wrap gallery">{cut[1]}</div></section>
<dialog class="lightbox" aria-label="Photo">
  <figure><img src="{ctx.pic(im['src'])}" alt="" width="{im['w']}" height="{im['h']}"><figcaption><span class="lb-count" aria-live="polite"></span><span class="lb-cap"></span></figcaption></figure>
  <div class="lb-bar"><button type="button" class="round lb-prev" aria-label="Previous photo">{ARROW_L}</button><button type="button" class="round lb-next" aria-label="Next photo">{ARROW}</button><button type="button" class="button small lb-close"><span>Close</span></button></div>
</dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/', d)


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="button" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    big, rest = r['stats'][0], r['stats'][1:]
    side = '<div class="big-score">%s<p><b>%s</b><span class="caps">%s</span></p></div>' % (STARS, esc(big[0]), esc(big[1]))
    ribbon = ''.join('<li><b>%s</b> <span>%s</span></li>' % (esc(v), esc(l)) for v, l in rest)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub'], side=side, cls='reviews-header') + f'''
<section class="ribbon" aria-label="Figures"><ul class="trust figures wrap">{ribbon}</ul></section>
{section(bk['reviews']['h2'], review_wall(bk['reviews']), '', esc(bk['reviews']['p']), 'reviews-all')}
<section class="section tone-linen live-sec"><div class="wrap live-grid"><h2>{esc(r['h2'])}</h2>{ctx.embed(r['iframe'], 'Live Google reviews')}</div></section>
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/', d)


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything.
    One label carries everything needed to book and stays in view while the three steps are read."""
    b = d['booking']
    band = ''.join('<li><span class="stitched">%s</span></li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header booking-header" data-lint="dust">
  <div class="wrap">
    {crumbs(ctx, [('', 'Book Online')])}
    <div class="book-grid">
      <div class="book-copy" data-lint-light><h1>{esc(b['h1'])}</h1><p class="lead">{esc(b['promise'])}</p></div>
      <div class="care-label panel booking-panel"><i class="cl-tabs" aria-hidden="true"></i>
        <p class="rating">{STARS} <span>{esc(b['rating'])}</span></p>
        <button class="button" type="button" data-demo-book><span>{esc(b['btn'])}</span>{ARROW}</button>
        <p class="ways-row">{call_link()} <a class="more" href="{esc(b['wa'])}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span></a></p>
        <ul class="checks">{''.join('<li>%s<span>%s</span></li>' % (CHECK, esc(x)) for x in b['assurances'])}</ul>
        <p class="note">{esc(b['note'])}</p>
      </div>
      <div class="book-steps">
        <h2>{esc(b['steps']['h2'])}</h2><p>{esc(b['steps']['p'])}</p>
        {step_list(b['steps']['items'])}
      </div>
    </div>
  </div>
</section>
<section class="section tone-linen included-sec"><div class="wrap included-grid">
  <header><h2>{esc(b['included']['h2'])}</h2><p class="lead">{esc(b['included']['p'])}</p></header>
  <ul class="included">{''.join('<li>%s<span>%s</span></li>' % (CHECK, esc(x)) for x in b['included']['items'])}</ul>
  <p class="note">{esc(b['included']['note'])}</p>
</div></section>
{proof(ctx, d, best_pairs(d), more=False)}
<section class="section reviews-all"><div class="wrap">
  <header class="section-head"><h2>{esc(b['reviews']['h2'])}</h2><p class="lead">{esc(b['reviews']['p'])} <b>{esc(b['reviews']['score'])}</b> {esc(b['reviews']['count'])}. {more_link(ctx, '/reviews/', 'Read all reviews')}</p></header>
  {review_wall(b['reviews'])}
  <div class="band"><p>Proudly serving</p><ul class="labels">{band}</ul></div>
</div></section>
<section class="section tone-linen faq-sec"><div class="wrap faq-grid">
  <header class="faq-copy"><h2>{esc(b['faq']['h2'])}</h2><p class="lead">{esc(b['faq']['p'])}</p></header>
  {faq_list(ctx, b['faq']['items'], 'booking-faq')}
</div></section>
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body, '', d)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '',
        esc(w['big']).replace('@', '@<wbr>'), esc(w['desc'])) for w in c['ways'])
    body = f'''<section class="page-header contact-header" data-lint="dust">
  <div class="wrap">
    {crumbs(ctx, [('', 'Contact')])}
    <div class="contact">
      <div class="contact-copy" data-lint-light>
        <h1>{esc(c['h1'])}</h1>
        <h2 class="sr">Other Ways to Reach Us</h2>
        <dl class="ways">{ways}</dl>
      </div>
      <div class="care-label form-label">
        <h2>{esc(c['form_h2'])}</h2><p class="note">{esc(c['form_note'])}</p>
        <form class="form" id="contact-form" novalidate>
          <div class="field wide"><label for="name">Full Name *</label><input id="name" name="name" type="text" autocomplete="name" required></div>
          <div class="field"><label for="email">Email *</label><input id="email" name="email" type="email" inputmode="email" autocomplete="email" required></div>
          <div class="field"><label for="zip">ZIP code *</label><input id="zip" name="zip" type="text" inputmode="numeric" autocomplete="postal-code" required></div>
          <div class="field"><label for="phone">Phone *</label><input id="phone" name="phone" type="tel" autocomplete="tel" required></div>
          <div class="field"><label for="phone2">Confirm Phone *</label><input id="phone2" name="phone2" type="tel" autocomplete="tel" required></div>
          <fieldset class="wide"><legend>Which service do you need? (select at least one) *</legend>
            <label><input type="checkbox" id="svc-cleaning" name="service" value="cleaning">{sym('cleaning', 36)}<span>Dryer Vent Cleaning</span></label>
            <label><input type="checkbox" id="svc-repair" name="service" value="repair">{sym('repairs', 36)}<span>Repair</span></label>
            <label><input type="checkbox" id="svc-install" name="service" value="install">{sym('installations', 36)}<span>New Installation</span></label>
          </fieldset>
          <div class="field wide"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="4"></textarea></div>
          <button class="button wide" type="submit"><span>{esc(c['submit'])}</span>{ARROW}</button>
        </form>
      </div>
    </div>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/', d)


def page_thanks(ctx, d):
    t = d['thanks']
    seal = '<div class="done-seal" aria-hidden="true"><svg viewBox="0 0 200 200" fill="none" stroke="currentColor"><circle class="ring" cx="100" cy="100" r="92"/><path class="tickline" pathLength="1" d="M58 104l30 30 58-66"/></svg></div>'
    tips = ''
    for i, x in enumerate(t['tips']['items']):
        m = re.match(r'\s*<strong>(.*?)</strong>\s*(.*)$', x, re.S)
        tips += '<div class="swatch %s"><div class="swatch-in"><h3>%s</h3> <p>%s</p></div></div>' % (['t-paper', 't-mint', 't-teal'][i % 3], ctx.rich(m.group(1)) if m else '', ctx.rich(m.group(2) if m else x))
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False, side=seal, cls='thanks-header') + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), 'process')}
{section(t['tips']['h2'], '<div class="swatches tips">%s</div>' % tips, '', esc(t['tips']['p']), 'tone-linen')}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="button" href="%s"><span>Call %s</span>%s</a>' % (TEL, PHONE, ARROW))}'''
    # the first button already calls: no second phone link in the band
    head_, tail = body.rsplit(call_link(), 1)
    return layout(ctx, t['meta'], head_ + tail, '', d)


def page_404(ctx, d):
    """The page number is buried in lint: the same game as the first screen of the homepage."""
    n = d['notfound']
    links = '<ul class="labels link-list">%s</ul>' % ''.join('<li><a class="stitched" href="%s">%s</a></li>' % (ctx.url(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="page-header notfound-header" data-lint="hero">
  <div class="wrap nf-grid">
    <div class="ph-copy" data-lint-light>
      <h1>{esc(n['h1'])}</h1>
      <p class="lead">{esc(n['sub'])}</p>
      <p class="actions"><a class="button" href="{ctx.url('/')}"><span>Back to Home</span>{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
      <div class="airflow" data-airflow data-state="clear">
        <span class="caps airflow-name">Airflow</span>
        <ol class="airflow-scale" aria-hidden="true"><li>Blocked</li><li>Flowing</li><li>Clear</li></ol>
        <span class="sr" role="status">Airflow: Clear</span>
        <button type="button" class="airflow-btn">Clog it again</button>
      </div>
    </div>
    <p class="nf-number" data-lint-dense><span class="sr">Error </span>404</p>
  </div>
</section>
<section class="section tone-linen popular-sec"><div class="wrap chips-grid">
  <header><h2>{esc(n['popular']['h2'])}</h2><p class="lead">{esc(n['popular']['p'])}</p></header>
  {links}
</div></section>
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body, '', d)
