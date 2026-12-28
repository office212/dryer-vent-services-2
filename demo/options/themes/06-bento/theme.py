"""BENTO: a mosaic of tiles. A tile that does something carries a port: a round button in a notch cut from its corner.
See DESIGN.md for the system. build.py calls one page_*(ctx, d) function per page type.
"""
import re

from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Hanken+Grotesk:wght@400..800&family=Instrument+Serif:ital@1&display=swap'
THEME_COLOR = '#efece6'
BA_ORDER = ['ba13', 'ba16', 'ba15', 'ba07', 'ba18', 'ba01']      # strongest pairs first, then the rest


def icon(path, cls='i'):
    return '<svg class="%s" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="%s"/></svg>' % (cls, path)


I_ARROW = 'M5 12h14M13 6l6 6-6 6'
I_UPRIGHT = 'M7 17L17 7M8.5 7H17v8.5'
I_DOWN = 'M12 5v14M6 13l6 6 6-6'
I_PLUS = 'M12 5v14M5 12h14'
I_PREV = 'M19 12H5M11 6l-6 6 6 6'
I_PHONE = 'M6.5 3.5h3l1.6 4.4-2.1 1.7a12 12 0 0 0 5.4 5.4l1.7-2.1 4.4 1.6v3a2.5 2.5 0 0 1-2.7 2.5C10.6 19.4 4.6 13.4 4 6.200A2.5 2.5 0 0 1 6.5 3.500z'
ARROW = icon(I_ARROW, 'arrow')
STAR = '<svg viewBox="0 0 24 24" width="22" height="22" aria-hidden="true"><path fill="currentColor" d="M12 1.800l3.1 6.7 7.3.9-5.4 5 1.4 7.200L12 18l-6.4 3.600L7 14.400l-5.4-5 7.3-.900z"/></svg>'


# ------------------------------------------------------------------ small pieces
def stars():
    return '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)


def port(kind=I_UPRIGHT):
    """The notch and its round button face. Purely visual: the tile, or a stretched link inside it, is what gets pressed."""
    return '<span class="notch" aria-hidden="true"><span class="port">%s</span></span>' % icon(kind)


def accent(text, word=None):
    """One accent word per heading, set in the italic serif. Without `word`: the place in 'in X', otherwise the last word of a short heading."""
    t = esc(text)
    if word:
        w = esc(word)
        return t.replace(w, '<em>%s</em>' % w, 1)
    m = re.search(r' in ([^,]+)', t)
    if m:
        return t[:m.start(1)] + '<em>' + m.group(1) + '</em>' + t[m.end(1):]
    words = t.split(' ')
    if 2 <= len(words) <= 7:
        m = re.match(r'(.*?)([?.!]*)$', words[-1])
        return ' '.join(words[:-1]) + ' <em>%s</em>%s' % (m.group(1), m.group(2))
    return t


def book_link(ctx, label='Book Now', cls='btn'):
    return '<a class="%s" href="%s">%s%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='btn line'):
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, esc(label))


def more_link(ctx, href, label):
    return '<a class="btn line" href="%s">%s%s</a>' % (ctx.url(href), esc(label), ARROW)


def pretty_phone():
    """The number with hyphens that hold their line."""
    return '<span class="tel">%s</span>' % PHONE


# ------------------------------------------------------------------ the shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real navigation, main, footer, scripts."""
    nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    gsap = ''.join('<script src="%s" defer></script>\n' % ctx.shared('vendor/' + f) for f in ('gsap.min.js', 'Flip.min.js')) if 'data-svcs' in body else ''
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, '<script>document.documentElement.className="js"</script>')}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
  <nav class="site-nav" id="site-nav" aria-label="Main">{nav}
    <a class="nav-extra nav-call" href="{TEL}"><span>Call</span> {PHONE}</a>
    <a class="nav-extra nav-book" href="{ctx.url('/booking/')}">Book Online{ARROW}</a>
  </nav>
  <a class="header-phone" href="{TEL}" aria-label="Call {PHONE}">{icon(I_PHONE)}<span>{PHONE}</span></a>
  {book_link(ctx, 'Book', 'btn header-book')}
  <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav" aria-label="Menu"><span></span><span></span></button>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="foot-brand">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}<p>Staten Island, New York<br>Serving homes across the area</p></div>
  <nav class="foot-list" aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
  <nav class="foot-list" aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
  <div class="foot-touch"><h2>Get in touch</h2>
    <a class="foot-tel" href="{TEL}">{PHONE}</a>
    <a href="mailto:{MAIL}">{MAIL}</a>
    <a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></div>
  <p class="foot-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
{gsap}<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
"""


# ------------------------------------------------------------------ shared components
def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span aria-hidden="true">/</span> '.join(parts)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra=''):
    """Top of every inner page: a row of tiles, the title and (where the live page has one) the photo."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    return f"""<section class="page-header bento">
  <div class="tile white title-tile {'c-8' if photo else 'c-12'}">
    {crumbs(ctx, trail)}
    <h1>{accent(h1)}</h1>
    {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
    {extra}{act}
  </div>
  {'<figure class="tile photo c-4 page-photo">%s</figure>' % ctx.img(photo, lazy=False) if photo else ''}
</section>"""


def section(title, body, sid='', lead='', cls=''):
    """A row of the mosaic: heading on the canvas, then content that brings its own tiles."""
    return f"""<section class="row {cls}"{' id="%s"' % sid if sid else ''}>
  <header class="row-head"><h2>{accent(title)}</h2>{'<p class="lead">%s</p>' % lead if lead else ''}</header>
  {body}
</section>"""


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing orange tile. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="btn navy" type="button" data-demo-book>%s%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn, 'btn navy')
    return f"""<section class="row closing"{' id="%s"' % sid if sid else ''}>
  <div class="tile orange cta">
    <h2>{accent(h2)}</h2>
    {'<p class="lead">%s</p>' % esc(p) if p else ''}
    <a class="cta-tel" href="{TEL}" aria-label="Call {PHONE}">{PHONE}</a>
    <p class="actions">{first or b} <a class="btn line" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
  </div>
</section>"""


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span>%s</summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), icon(I_PLUS, 'faq-plus'), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True, cls=''):
    """Before/after tile over the 18 real jobs. script.js swaps the pair and moves the divider."""
    pairs = BA_ORDER + [p for p in d['ba'] if p not in BA_ORDER]
    alt = d['ba_alt']
    return f"""<figure class="tile photo ba {cls}" data-pairs="{','.join(pairs)}">
  <div class="ba-view">
    {ctx.img({'src': pairs[0] + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}
    {ctx.img({'src': pairs[0] + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}
    <span class="ba-label before">Before</span><span class="ba-label after">After</span>
    <input type="range" min="0" max="100" value="50" step="1" aria-label="Slide between the before and after photo">
    <span class="ba-line" aria-hidden="true"><span class="ba-grip">{icon('M9 7l-5 5 5 5M15 7l5 5-5 5')}</span></span>
  </div>
  <figcaption class="ba-bar"><span class="ba-count" aria-live="polite">Job 1 of {len(pairs)}</span>
    <button type="button" class="round ba-prev" aria-label="Previous job">{icon(I_PREV)}</button><button type="button" class="round ba-next" aria-label="Next job">{icon(I_ARROW)}</button></figcaption>
</figure>"""


def quote(r, tag='figure', cls=''):
    return '<%s class="quote %s"><blockquote>%s</blockquote><figcaption><b>%s</b><span>%s on Google</span></figcaption></%s>' % (
        tag, cls, esc(r['text']), esc(reviewer(r)), esc(r['when']), tag)


def review_list(rev, limit=None):
    """Real Google reviews as a masonry of quote tiles."""
    items = rev['items'][:limit] if limit else rev['items']
    tones = ['white', 'sky', 'sand', 'white', 'navy', 'white', 'sand', 'white', 'sky', 'white']
    return '<div class="masonry">%s</div>' % ''.join(quote(r, cls='tile ' + tones[i % 10]) for i, r in enumerate(items))


def reviews_live(ctx, items, cls=''):
    """The turning tile: a swipe track of quotes with previous, next and pause."""
    return f"""<div class="tile navy live {cls}" role="group" aria-label="Google reviews">
  {stars()}
  <div class="live-track" tabindex="0" role="group" aria-label="Quotes">{''.join(quote(r) for r in items)}</div>
  <div class="live-bar"><button type="button" class="round live-prev" aria-label="Previous review">{icon(I_PREV)}</button><button type="button" class="round live-next" aria-label="Next review">{icon(I_ARROW)}</button><button type="button" class="round ghost live-pause" aria-pressed="false" aria-label="Pause the turning reviews"><svg class="i" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path class="p-pause" fill="currentColor" d="M7 5h3.500v14H7zM13.5 5H17v14h-3.500z"/><path class="p-play" fill="currentColor" d="M8 5l11 7-11 7z"/></svg></button></div>
</div>"""


def stat_list(stats):
    """stats: (value, label) pairs. All are real figures from the live site."""
    tones = ['navy', 'sand', 'sky', 'white']
    return '<dl class="stats">%s</dl>' % ''.join('<div class="tile %s"><dt>%s</dt><dd>%s</dd></div>' % (tones[i % 4], esc(label), esc(value)) for i, (value, label) in enumerate(stats))


def check_list(ctx, items, cls='tile white'):
    return '<ul class="checks %s">%s</ul>' % (cls, ''.join('<li>%s<span>%s</span></li>' % (icon('M5 12.500l4.5 4.500L19 7.5', 'tick'), ctx.rich(i)) for i in items))


def step_list(items):
    return '<ol class="steps">%s</ol>' % ''.join('<li class="tile %s"><h3>%s</h3><p>%s</p></li>' % (['white', 'sky', 'sand'][i % 3], esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def card_grid(ctx, items, eager=0):
    """Link tiles with the photo on top: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="tile white card" href="%s">%s<strong>%s</strong><span class="card-text">%s</span>%s</a>' % (ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']), port())
        for i, c in enumerate(items))


def pills(ctx, cards, photo=False):
    """Area links as pills. photo=True adds what the preview tile needs."""
    out = ''
    for c in cards:
        data = ' data-photo="%s" data-text="%s"' % (esc(c['img']['src']), esc(c['desc'])) if photo else ''
        out += '<li><a class="pill" href="%s"%s>%s</a></li>' % (ctx.url(c['href']), data, esc(c['title']))
    return '<ul class="pills">%s</ul>' % out


def area_groups(ctx, groups, skip=''):
    """The service areas in their two groups, as two tiles of pills."""
    out = ''
    for g, tone in zip(groups, ('sky', 'sand')):
        cards = [c for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip))]
        out += '<div class="tile %s c-6"><h3>%s</h3>%s</div>' % (tone, esc(g['h2'].replace(' Service Zones', '')), pills(ctx, cards))
    return '<div class="bento area-groups">%s</div>' % out


# ------------------------------------------------------------------ homepage tiles
def svc_tiles(ctx, d):
    """The signature: six tiles, two sizes. Each opens in place (script.js). Without JavaScript each title is a plain link."""
    rows = {r['href'].split('/')[2]: r for r in d['services_index']['rows']}
    full = {s['slug']: s for s in d['services']}
    order = [('cleaning', 'navy big', 'l'), ('repairs', 'white', 'r'), ('installations', 'sky', 'r'),
             ('bird-nest', 'sand', 'l'), ('bird-guard', 'white', 'l'), ('inspection', 'sky big', 'r')]
    out = ''
    for slug, cls, side in order:
        r = rows[slug]
        points = ''.join('<li>%s</li>' % esc(plain(m).rstrip(':')) for m in (re.match(r'<strong>.*?</strong>', x).group(0) for x in full[slug]['why']['list']))
        out += f"""<article class="tile svc {cls}" data-side="{side}">
    <div class="svc-photo">{ctx.img(r['img'])}</div>
    <h3><a class="svc-toggle" href="{ctx.url(r['href'])}">{esc(r['title'])}</a></h3>
    <div class="svc-more" id="svc-{slug}"><p>{esc(r['desc'])}</p><ul class="svc-points">{points}</ul>
      <p class="actions">{book_link(ctx)} <a class="btn line" href="{ctx.url(r['href'])}">About this service</a></p></div>
    {port(I_PLUS)}
  </article>
  """
    return '<div class="svcs" data-svcs>%s</div>' % out


LINT = ('M0 0V20Q8 34 20 26Q30 46 46 30Q58 40 70 25Q84 52 104 32Q118 44 130 27Q146 40 158 24Q172 50 192 33Q206 42 220 26'
        'Q236 48 254 31Q268 42 282 25Q300 46 318 30Q332 40 346 24Q360 34 380 20V0Z')


def duct_scene():
    """The process drawing: dryer, a cut-away duct, the wall and the outside vent. The state comes from data-step on the tile."""
    bristles = ''.join('<path d="M%s 72V148"/>' % x for x in range(-30, 31, 10))
    air = ''.join('<path d="M150 %d q28 -9 56 0 t56 0 t56 0 t56 0 t56 0 t56 0 t56 0 t56 0"/>' % y for y in (93, 110, 127))
    return f"""<svg class="duct" viewBox="0 0 640 236" role="img" aria-label="Drawing of a dryer, its vent duct and the outside vent">
  <defs><clipPath id="pipe"><rect x="150" y="70" width="380" height="80"/></clipPath></defs>
  <rect class="d-floor" x="0" y="222" width="530" height="4" rx="2"/>
  <rect class="d-pipe" x="140" y="70" width="400" height="80"/>
  <g clip-path="url(#pipe)">
    <g class="d-lint"><path transform="translate(150 70)" d="{LINT}"/><path transform="matrix(-1 0 0 -1 530 150)" d="{LINT}"/></g>
    <g class="d-brush"><rect x="-460" y="106" width="430" height="8" rx="4"/><g class="d-bristles">{bristles}</g><rect x="-36" y="102" width="72" height="16" rx="8"/></g>
  </g>
  <g class="d-air">{air}</g>
  <g class="d-seams"><path d="M245 70v80M340 70v80M435 70v80"/></g>
  <rect class="d-wall" x="530" y="8" width="18" height="218" rx="3"/>
  <path class="d-hood" d="M548 62h26l34 60v16h-60z"/>
  <rect class="d-body" x="4" y="42" width="146" height="180" rx="20"/>
  <path class="d-panel" d="M24 66h44"/><circle class="d-knob" cx="108" cy="66" r="6"/><circle class="d-knob" cx="128" cy="66" r="6"/>
  <circle class="d-door" cx="77" cy="146" r="48"/>
  <g class="d-fan"><circle cx="77" cy="146" r="34" fill="none"/><path d="M77 146c-4-14 4-24 16-26-4 8-2 16 -4 24zM77 146c14-3 23 5 24 17-7-5-15-4-23-7zM77 146c-10 10-22 9-29 0 9 0 14-7 21-11z"/></g>
</svg>"""


def process_tile(ctx, pr, cls=''):
    steps = ''.join('<li%s><h3><button type="button" data-go="%d"%s><span class="num">%d</span>%s</button></h3><p>%s</p></li>' % (
        ' class="on"' if i == 0 else '', i, ' aria-current="step"' if i == 0 else '', i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(pr['steps']))
    return f"""<div class="tile navy process {cls}" data-step="0">
  <p class="state" aria-hidden="true"><span>Restricted</span><span>Brushing</span><span>Clear</span></p>
  {duct_scene()}
  <ol class="proc">{steps}</ol>
</div>"""


def area_tiles(ctx, groups):
    """New York and New Jersey: two tiles, the chosen one takes the wide place and shows a picture of the area under the pointer."""
    out = ''
    for i, (g, tone) in enumerate(zip(groups, ('sky', 'sand'))):
        c = g['cards'][0]
        out += f"""<div class="tile {tone} zone{' on' if i == 0 else ''}" id="zone-{i}">
    <div class="zone-main"><h3>{esc(g['h2'].replace(' Service Zones', ''))}</h3><p>{esc(g['p'])}</p>{pills(ctx, g['cards'], True)}</div>
    <figure class="zone-photo">{ctx.img(c['img'])}<figcaption>{esc(c['desc'])}</figcaption></figure>
  </div>"""
    return '<div class="zones-pair">%s</div>' % out


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    ct, items = d['contact'], bk['reviews']['items']
    n_areas = [(g['h2'].replace(' Service Zones', ''), len(g['cards'])) for g in ai['groups']]
    hours = [x.split(': ', 1) for x in ab['details']['rows'][0][1].split(' · ')]
    stat = dict((b, a) for a, b in rv['stats'])
    tones = ['white', 'sand', 'sky', 'white', 'sky', 'white']
    walls = [quote(r, cls='tile ' + tones[i]) for i, r in enumerate(items[4:10])]
    body = f"""<section class="hero bento">
  <div class="tile white h-head">
    <h1><span>Expert Dryer</span> <span>Vent <em>Cleaning</em></span> <span>&amp; Repair</span></h1>
    <div class="h-foot"><p class="lead">{esc(h['sub']).replace('NY &amp; NJ', 'NY&nbsp;&amp;&nbsp;NJ')}</p>
    <p class="actions">{book_link(ctx)} {call_link()}</p></div>
  </div>
  {before_after(ctx, d, lazy=False, cls='h-ba')}
  <a class="tile navy h-rate" href="{ctx.url('/reviews/')}">
    <b class="fig">{esc(rv['stats'][0][0])}</b>{stars()}
    <span class="h-rate-t">{esc(h['trust'][2])} <span>{esc(rv['stats'][1][0])} {esc(rv['stats'][1][1])}</span></span>{port()}
  </a>
  <div class="tile sand h-years"><p><span>Serving NY &amp; NJ Since</span><b>2020</b></p><p><b>2,000+</b><span>Happy Customers</span></p></div>
  <a class="tile photo h-van" href="{ctx.url('/about/')}" aria-label="{esc(ab['h1'])}">{ctx.img({'src': 'van-900.webp', 'alt': ab['img']['alt']}, lazy=False)}<span class="plate">{esc(h['trust'][1])}</span>{port()}</a>
  <a class="tile orange h-call" href="{TEL}"><span class="h-call-t">{esc(ct['ways'][0]['label'])}</span><b class="tel">{PHONE}</b><span class="h-call-d">{esc(ct['ways'][0]['desc'])}</span>{port(I_PHONE)}</a>
  <a class="tile sky h-areas" href="#areas"><b class="fig">{sum(n for _, n in n_areas)}</b><span>{esc(ai['h1'])}</span>{port(I_DOWN)}</a>
</section>

<section class="row" id="services">
  <header class="row-head"><h2>{accent(si['h1'], 'Services')}</h2><p class="lead">{esc(si['sub'])}</p></header>
  {svc_tiles(ctx, d)}
</section>

<section class="row bento process-row" id="process">
  <div class="tile white c-4 proc-intro"><h2>{accent(cl['process']['h2'], 'Process')}</h2><p>{esc(cl['process']['p'])}</p>
    <button type="button" class="notch-btn" data-next aria-label="Next step">{port(I_ARROW)}</button></div>
  {process_tile(ctx, cl['process'], 'c-8')}
</section>

<section class="row bento about-row" id="about">
  <figure class="tile photo ab-van">{ctx.img(ab['img'])}<figcaption class="plate">{esc(ab['card']['p'])}</figcaption></figure>
  <div class="tile white ab-story"><h2>{accent(ab['h1'], 'We Are')}</h2>
    <div><p class="big">{ctx.rich(ab['story'][1])}</p><p>{ctx.rich(ab['story'][2])}</p></div>
    <a class="stretch" href="{ctx.url('/about/')}" aria-label="About Dryer Vent Services">{port()}</a></div>
  <figure class="tile photo ab-ladder">{ctx.img({'src': 'g-35.webp', 'alt': 'Ladder set up against a brick building to reach a high dryer vent'})}</figure>
  <div class="tile sand ab-way"><h3>{esc(ab['way']['h2'])}</h3>{check_list(ctx, ab['way']['list'], '')}</div>
</section>

<section class="row" id="reviews">
  <header class="row-head"><h2>{accent(bk['reviews']['h2'], 'Neighbors')}</h2><p class="lead">{esc(bk['reviews']['p'])}</p>{more_link(ctx, '/reviews/', 'Read All Reviews')}</header>
  <div class="bento rev-grid">
    {reviews_live(ctx, items[:4])}
    <div class="wall"><div>{walls[1]}{walls[0]}{walls[5]}</div><div>{walls[2]}{walls[4]}{walls[3]}</div></div>
  </div>
</section>

<section class="row" id="areas">
  <header class="row-head"><h2>{accent(ai['h1'], 'Areas')}</h2>
    <div class="switch" role="group" aria-label="{esc(ai['h1'])}">{''.join('<button type="button" aria-pressed="%s" aria-controls="zone-%d">%s</button>' % ('true' if i == 0 else 'false', i, esc(n)) for i, (n, _) in enumerate(n_areas))}</div></header>
  {area_tiles(ctx, ai['groups'])}
</section>

<section class="row" id="faq">
  <div class="tile white faq-tile"><div><h2>Frequently Asked <em>Questions</em></h2>{more_link(ctx, '/faq/', 'View All FAQs')}</div>{faq_list(ctx, h['faq'], 'home-faq')}</div>
</section>

<section class="row closing" id="book">
  <div class="tile orange cta home-cta">
    <h2>{accent(ab['cta']['h2'], 'handled')}</h2>
    <dl class="hours">{''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(a), esc(b)) for a, b in hours)}</dl>
    <a class="cta-tel" href="{TEL}" aria-label="Call {PHONE}">{PHONE}</a>
    <p class="actions">{book_link(ctx, 'Book Online Now', 'btn navy')} <a class="btn line" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
  </div>
</section>"""
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="row">{card_grid(ctx, si['rows'], eager=3)}</section>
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
    zones = '<dl class="tile white zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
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
<section class="row">{card_grid(ctx, ax['cards'], eager=3)}</section>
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
<div class="article-layout row bento">
  <article class="tile white prose c-8">{''.join(parts)}</article>
  <aside class="article-aside c-4">
    <div class="tile orange aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav class="tile white" aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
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
    rows = '<dl class="tile white details">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="row">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</section>
<section class="row"><div class="tile white story">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx))}
{section(ab['details']['h2'], rows)}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="row">{faq_list(ctx, f['items'], 'faq')}</section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="btn" href="%s">Contact Us%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="row"><div class="gallery">{figs}</div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt="" width="720" height="1559"><p></p><form method="dialog"><button class="btn">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="btn" href="%s" target="_blank" rel="noopener">%s%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="row">{stat_list(r['stats'])}</section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header"><div class="tile white title-tile">
  {crumbs(ctx, [('', 'Book Online')])}
  <h1>{accent(b['h1'])}</h1>
  <p class="lead">{esc(b['promise'])}</p>
  <p class="actions"><button class="btn" type="button" data-demo-book>{esc(b['btn'])}{ARROW}</button> {call_link()} <a class="btn line" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
  <p class="note">{esc(b['note'])}</p>
  <p class="note"><span aria-hidden="true">★★★★★</span> {esc(b['rating'])}</p>
  <ul class="trust">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
</div></section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']))}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<p>Proudly serving</p><ul class="trust">%s</ul>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')))}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']))}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="row bento contact">
  <div class="tile white c-7">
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
      <button class="btn" type="submit">{esc(c['submit'])}{ARROW}</button>
    </form>
  </div>
  <div class="tile sky c-5"><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']))}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="btn" href="%s">Call %s%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="pills">%s</ul>' % ''.join('<li><a class="pill" href="%s">%s</a></li>' % (ctx.url(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="page-header"><div class="tile white title-tile">
  <p class="label">Error 404</p>
  <h1>{accent(n['h1'])}</h1>
  <p class="lead">{esc(n['sub'])}</p>
  <p class="actions"><a class="btn" href="{ctx.url('/')}">Back to Home{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
</div></section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
