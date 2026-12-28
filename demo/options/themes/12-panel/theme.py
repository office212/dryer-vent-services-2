"""12 · PANEL: the control panel.

The site is the ideal control panel of the appliance it looks after: a warm grey face, black lettering, one orange signal.
Read DESIGN.md first. Everything on a page is built from the helpers below (nameplate, plate, window, key, lamp, chip,
switches, stepper, rating plate, rail, vent), so that 58 pages stay one device.

    build.py calls one function per page type:  page_home(ctx, d) ... page_404(ctx, d)
    d    the content of the live site (CONTENT.md).      ctx  knows the current page (THEME-API.md).
"""
from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Geist:wght@200..700&family=Geist+Mono:wght@400..600&display=swap'
THEME_COLOR = '#e8e5de'

# Drawn glyphs. An arrow is never typed.
ARROW = ('<svg class="arrow" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.75" '
         'aria-hidden="true"><path d="M2 8h11.5M9 3.5 13.5 8 9 12.5"/></svg>')
CHEV_L = '<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true"><path d="M10 3 5 8l5 5"/></svg>'
CHEV_R = '<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.75" aria-hidden="true"><path d="m6 3 5 5-5 5"/></svg>'
STAR = '<svg viewBox="0 0 12 12" width="12" height="12" aria-hidden="true"><path d="M6 .6 7.7 4l3.7.5-2.7 2.6.7 3.7L6 9 2.6 10.8l.7-3.7L.6 4.5 4.3 4z" fill="currentColor"/></svg>'
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)
JS_FLAG = "<script>document.documentElement.classList.add('js')</script>\n"


# ------------------------------------------------------------------ small parts
def lamp(on=False):
    """An indicator lamp. A lamp always reports a state; it is never a bullet."""
    return '<i class="lamp%s" aria-hidden="true"></i>' % (' is-on' if on else '')


def chip(html, cls='', tag='span', attrs=''):
    """A small display: counters, the breadcrumb path, the rating line. `html` is already safe HTML."""
    return '<%s class="chip%s"%s>%s</%s>' % (tag, ' ' + cls if cls else '', ' ' + attrs if attrs else '', html, tag)


def vent(cls=''):
    """The perforated dot field: the only ornament."""
    return '<div class="vent%s" aria-hidden="true"></div>' % (' ' + cls if cls else '')


def key(label, href, cls='', arrow=True, attrs=''):
    """A key that is a link. Variants: key-book (orange, primary), key-wide, key-xl."""
    return '<a class="key%s" href="%s"%s><span>%s</span>%s</a>' % (' ' + cls if cls else '', href, ' ' + attrs if attrs else '', esc(label), ARROW if arrow else '')


def book_link(ctx, label='Book Now', cls=''):
    return key(label, ctx.url('/booking/'), ('key-book ' + cls).strip())


def call_link(label='Call', cls=''):
    """The phone number, engraved: a small legend and the number as a figure."""
    return '<a class="call%s" href="%s"><span class="legend">%s</span> <span class="call-num">%s</span></a>' % (' ' + cls if cls else '', TEL, esc(label), PHONE)


def more_link(ctx, href, label):
    return '<a class="text-link" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def window(ctx, im, cls='', lazy=True, cap=''):
    """A photo behind an ink bezel. `cap` (safe HTML) is printed on the bezel, never on the photo."""
    if not im:
        return ''
    return '<figure class="window%s">%s%s</figure>' % (' ' + cls if cls else '', ctx.img(im, lazy=lazy), '<figcaption>%s</figcaption>' % cap if cap else '')


def plate(body, cls='', tag='div', attrs=''):
    """A raised module."""
    return '<%s class="plate%s"%s>%s</%s>' % (tag, ' ' + cls if cls else '', ' ' + attrs if attrs else '', body, tag)


def two_lines(text):
    """Break a short label into two balanced lines (the words stay as they are)."""
    words = text.split()
    if len(words) < 2:
        return '<span>%s</span>' % esc(text)
    best = min(range(1, len(words)), key=lambda i: max(len(' '.join(words[:i])), len(' '.join(words[i:]))))
    return '<span>%s</span> <span>%s</span>' % (esc(' '.join(words[:best])), esc(' '.join(words[best:])))


# ------------------------------------------------------------------ the shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, header (logo plate, navigation with lamps, number, Book key, Menu key), main, base."""
    nav = ''.join('<li><a href="%s"%s>%s<span>%s</span></a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', lamp(), n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    logo = {'src': 'logo.webp', 'alt': 'Dryer Vent Services'}
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, JS_FLAG)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip key" href="#main">Skip to content</a>
<header class="site-header">
  <div class="header-in">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img(logo, lazy=False)}</a>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul class="nav-list">{nav}</ul>
      <div class="nav-extra">{book_link(ctx, 'Book Now', 'key-wide')}{call_link()}</div>
    </nav>
    {call_link(cls='header-call')}
    {book_link(ctx, 'Book Now', 'header-book')}
    <button class="key menu-key" type="button" aria-expanded="false" aria-controls="site-nav">{lamp()}<span>Menu</span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  {vent('vent-base')}
  <div class="footer-in">
    <div class="footer-brand">
      <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
      <p>Staten Island, New York<br>Serving homes across the area</p>
    </div>
    <nav aria-label="Explore"><h2 class="legend">Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2 class="legend">Services</h2><ul>{services}</ul></nav>
    <div class="footer-touch"><h2 class="legend">Get in touch</h2><ul>
      <li><a class="footer-num" href="{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
  </div>
  <p class="footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ pieces used on many pages
def crumbs(ctx, trail):
    """The breadcrumb as a path on a small display."""
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs chip" aria-label="Breadcrumb">%s</nav>' % ' <span class="sep" aria-hidden="true">/</span> '.join(parts)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra=''):
    """Top of every inner page: a nameplate. The path on a display chip, the page's h1, its intro, the Book key and the
    number, and the page's photo in a window where the live page has one."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    return f'''<section class="page-header{' has-photo' if photo else ''}">
  <div class="nameplate">
    {crumbs(ctx, trail)}
    <h1>{esc(h1)}</h1>
    {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
    {extra}{act}
  </div>
  {window(ctx, photo, 'page-photo', lazy=False) if photo else vent('vent-head')}
</section>'''


def section(title, body, sid='', lead='', cls=''):
    """A module of the page: heading (and intro) printed on the panel, then the body. `lead` is safe HTML.
    Add cls='split' to set the heading in the left third and the body beside it."""
    return f'''<section class="section{' ' + cls if cls else ''}"{' id="%s"' % sid if sid else ''}>
  <header class="section-head"><h2>{esc(title)}</h2>{'<p class="lead">%s</p>' % lead if lead else ''}</header>
  <div class="section-body">{body}</div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid='', extra=''):
    """The closing module: one big key and the number engraved. On the booking page the key is the demo-safe button."""
    if demo_book:
        b = '<button class="key key-book key-xl" type="button" data-demo-book><span>%s</span>%s</button>' % (esc(btn), ARROW)
    else:
        b = first or book_link(ctx, btn, 'key-xl')
    return f'''<section class="closing"{' id="%s"' % sid if sid else ''}>
  <div class="tray closing-tray">
    <div class="plate closing-plate">
      <h2>{esc(h2)}</h2>
      {'<p class="lead">%s</p>' % esc(p) if p else ''}
      <a class="call call-xl" href="{TEL}"><span class="legend">Call</span> <span class="call-num">{PHONE}</span></a>
      {vent()}
    </div>
    <div class="closing-keys">
      {b}
      <div class="closing-row"><a class="key" href="{WA}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a>{extra}</div>
    </div>
  </div>
</section>'''


def faq_list(ctx, items, name):
    """Questions. Each answer is opened by a rocker switch (a native <details>, one open at a time)."""
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span class="rocker" aria-hidden="true"><i></i></span><span class="q">%s</span></summary>'
                   '<div class="answer">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True):
    """The photo window over the 18 real jobs. A slide switch flips Before / After (a native checkbox, so it works
    without JavaScript for the first job); the stepper keys change the job (script.js)."""
    first = d['ba'][0]
    alt = d['ba_alt']
    n = len(d['ba'])
    return f'''<figure class="ba" data-pairs="{','.join(d['ba'])}">
  <div class="window ba-window">
    {ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}
    {ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}
  </div>
  <figcaption class="ba-controls">
    <label class="switch">
      <input class="ba-in sr" type="checkbox" role="switch" aria-label="Show the after photo">
      <span class="switch-legend is-a">Before</span>
      <span class="switch-track"><i class="switch-thumb"></i></span>
      <span class="switch-legend is-b">After</span>
    </label>
    <div class="stepper">
      {chip('Job <b class="ba-n">01</b> / %02d' % n, 'ba-count', 'p', 'aria-live="polite"')}
      <button type="button" class="key key-sq ba-prev" aria-label="Previous job">{CHEV_L}</button>
      <button type="button" class="key key-sq ba-next" aria-label="Next job">{CHEV_R}</button>
    </div>
  </figcaption>
</figure>'''


def review_list(rev, limit=None, wide=False):
    """Real Google reviews on a display. script.js turns the list into one review at a time with a stepper;
    without it every review is listed on the display. wide=True sets the name in a column beside a larger quote."""
    items = rev['items'][:limit] if limit else rev['items']
    n = len(items)
    lis = ''.join(
        '<li class="review"><figure><blockquote>%s</blockquote><figcaption><b>%s</b> <span>%s</span> <span>Google</span> %s</figcaption></figure></li>' % (
            esc(r['text']), esc(reviewer(r)), esc(r['when']), STARS) for r in items)
    return f'''<div class="reviews{' is-wide' if wide else ''}" data-stepper>
  <div class="display"><div class="lcd"><ol class="review-list">{lis}</ol></div></div>
  <div class="stepper">
    {chip('Review <b class="step-n">01</b> / %02d' % n, 'step-count', 'p', 'aria-live="polite"')}
    <button type="button" class="key key-sq step-prev" aria-label="Previous review">{CHEV_L}</button>
    <button type="button" class="key key-sq step-next" aria-label="Next review">{CHEV_R}</button>
  </div>
</div>'''


def stat_list(stats):
    """The rating plate. stats: (value, label) pairs, all real figures from the live site."""
    return '<dl class="rating-plate">%s</dl>' % ''.join(
        '<div><dt class="legend">%s</dt><dd class="figure">%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def step_list(items):
    """A sequence as a rail of lamps: each lamp lights in turn beside its step."""
    return '<ol class="rail" data-seq>%s</ol>' % ''.join(
        '<li><span class="socket">%s</span><span class="figure step-no" aria-hidden="true">%d</span><div class="step-text"><h3>%s</h3><p>%s</p></div></li>' % (
            lamp(True), i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def card_grid(ctx, items, eager=0):
    """Cards with a photo window, title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card" href="%s"><span class="window">%s</span><strong>%s</strong><span class="card-desc">%s</span><span class="card-go" aria-hidden="true">%s</span></a>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']), ARROW)
        for i, c in enumerate(items))


def area_groups(ctx, groups, skip='', uid='band'):
    """The twelve service areas behind a New York / New Jersey segmented switch (two native radios; without CSS
    support for the switch both lists simply show). Each area is a key on a keypad: name, one line, arrow."""
    ins, labs, bands = '', '', ''
    for i, g in enumerate(groups):
        name = g['h2'].replace(' Service Zones', '')
        ins += '<input class="band-in band-in-%d sr" type="radio" name="%s" id="%s-%d"%s>' % (i, uid, uid, i, ' checked' if i == 0 else '')
        labs += '<label for="%s-%d">%s<span>%s</span></label>' % (uid, i, lamp(), esc(name))
        rows = ''.join(
            '<li><a href="%s"><span class="area-name">%s</span><span class="area-desc">%s</span>%s</a></li>' % (ctx.url(c['href']), esc(c['title']), esc(c['desc']), ARROW)
            for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        bands += '<div class="band band-%d"><div class="band-head"><h3>%s</h3><p>%s</p></div><ul class="keypad">%s</ul></div>' % (i, esc(g['h2']), esc(g['p']), rows)
    return '<div class="bands">%s<div class="segmented">%s<i class="seg-thumb" aria-hidden="true"></i></div>%s</div>' % (ins, labs, bands)


# ------------------------------------------------------------------ the homepage
def dial_scale(n):
    """The ink scale ring of the dial: a major tick per detent, minor ticks between."""
    step = 360 // n
    minor = ''.join('<line class="tick" y1="-83" y2="-89" transform="rotate(%d)"/>' % a for a in range(0, 360, 12) if a % step)
    major = ''.join('<line class="tick-major t%d" y1="-80" y2="-100" transform="rotate(%d)"/>' % (i + 1, i * step) for i in range(n))
    return '<svg class="dial-scale" viewBox="-100 -100 200 200" aria-hidden="true"><circle class="ring" r="100"/>%s%s</svg>' % (minor, major)


def selector(ctx, si):
    """The signature: the service selector. Six native radios hold the state; the dial, the lamps and the display read it."""
    rows = si['rows']
    n = len(rows)
    radios = ''.join('<input class="sel-in sr" type="radio" name="service" id="svc-%d"%s>' % (i + 1, ' checked' if i == 0 else '') for i in range(n))
    detents = ''.join('<label class="detent d%d" for="svc-%d"><span class="detent-text">%s</span>%s</label>' % (i + 1, i + 1, two_lines(r['title']), lamp())
                      for i, r in enumerate(rows))
    def pos(i):
        return '<span class="lcd-pos" aria-hidden="true">%s</span>' % ''.join('<i class="on"></i>' if j == i else '<i></i>' for j in range(n))
    readouts = ''.join(
        '<article class="readout"><p class="lcd-top"><span>Service</span><span>%02d / %02d</span></p><h3>%s</h3><p>%s</p>%s</article>' % (
            i + 1, n, esc(r['title']), esc(r['desc']), pos(i))
        for i, r in enumerate(rows))
    opens = ''.join(key('Open page', ctx.url(r['href']), 'key-wide open-key', attrs='aria-label="Open page: %s"' % esc(r['title'])) for r in rows)
    return f'''<div class="selector" role="group" aria-labelledby="h-services">
      {radios}
      <div class="plate dial-plate">
        <div class="dial-zone">
          {detents}
          <div class="dial" aria-hidden="true">
            {dial_scale(n)}
            <div class="knob"><div class="knob-turn"><i class="knob-pointer"></i></div></div>
          </div>
        </div>
      </div>
      <div class="plate display-plate">
        <div class="plate-head"><h2 class="legend" id="h-services">What We Do</h2>{more_link(ctx, '/services/', 'View All Services')}</div>
        <div class="display"><div class="lcd">{readouts}</div></div>
        <div class="open-keys">{opens}</div>
      </div>
    </div>'''


def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    facts = ''.join('<li>%s</li>' % esc(t) for t in h['trust'])
    figures = [(x['value'], x['label']) for x in ab['numbers']] + [tuple(rv['stats'][1])]
    hours = ab['details']['rows'][0]
    hours_chip = chip('<b>%s</b> %s' % (esc(hours[0]), ' '.join('<span>%s</span>' % esc(x) for x in hours[1].split(' · '))), 'chip-hours', 'p')
    body = f'''<section class="hero">
  <div class="nameplate">
    <h1>{esc(h['h1'])}</h1>
    <p class="lead">{esc(h['sub'])}</p>
    <a class="chip rating-chip" href="{ctx.url('/reviews/')}">{STARS}<span>{esc(bk['rating'])}</span></a>
    <ul class="facts">{facts}</ul>
    {vent('vent-plate')}
  </div>
  <div class="cluster">
    <div class="tray">
    {selector(ctx, si)}
      <div class="plate book-plate">
        {book_link(ctx, 'Book Now', 'key-xl')}
        {call_link(cls='call-lg')}
      </div>
      <section class="plate proof-plate" aria-label="Before and After">
        {before_after(ctx, d, lazy=False)}
        {more_link(ctx, '/gallery/', 'See more photos')}
      </section>
    </div>
  </div>
</section>

<section class="section process" id="process">
  <header class="section-head"><h2>{esc(cl['process']['h2'])}</h2><p class="lead">{esc(cl['process']['p'])}</p></header>
  <div class="section-body">{step_list(cl['process']['steps'])}</div>
</section>

<section class="section about" id="about">
  <header class="section-head"><h2>{esc(ab['h1'])}</h2><p class="lead">{ctx.rich(ab['story'][1])}</p></header>
  <div class="section-body">
    <div class="tray about-tray">
      {window(ctx, ab['img'], 'van', cap='<b>%s</b> %s' % (esc(ab['card']['h3']), esc(ab['card']['p'])))}
      <div class="plate way">
        <h3>{esc(ab['way']['h2'])}</h3>
        {check_list(ctx, ab['way']['list'])}
        {more_link(ctx, '/about/', ab['h1'])}
      </div>
      {stat_list(figures)}
    </div>
  </div>
</section>

<section class="section reviews-sec" id="reviews">
  <header class="section-head"><h2>Customer Reviews</h2><div class="head-side"><p class="lead">{esc(bk['reviews']['p'])}</p>{more_link(ctx, '/reviews/', 'Read All Reviews')}</div></header>
  <div class="section-body">{review_list(bk['reviews'], wide=True)}</div>
</section>

<section class="section areas" id="areas">
  <header class="section-head"><h2>{esc(ai['h1'])}</h2><p class="lead">{esc(ai['sub'])}</p></header>
  <div class="section-body">{area_groups(ctx, ai['groups'])}</div>
</section>

<section class="section split questions" id="faq">
  <header class="section-head"><h2>Frequently Asked Questions</h2><p class="lead">Common questions about dryer vent maintenance.</p>{more_link(ctx, '/faq/', 'View All FAQs')}</header>
  <div class="section-body">{faq_list(ctx, h['faq'], 'home-faq')}</div>
</section>

{cta(ctx, ab['cta']['h2'], sid='book', extra=hours_chip)}'''
    return layout(ctx, h['meta'], body, '/')


# ------------------------------------------------------------------ inner pages (composed in the next stage; they already use the system)
def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section bare">{card_grid(ctx, si['rows'], eager=3)}</section>
{section('Before and After', plate(before_after(ctx, d), 'proof-wide'), '', 'Flip the switch to see the difference.', 'split')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why, '', '', 'split')}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']))}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]) + '<p class="section-more">%s</p>' % more_link(ctx, '/services/', 'View All Services'))}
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
    extra = '<p class="label legend">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']), 'split')}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', 'split')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']), 'split')}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']), '', '', 'split')}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
<section class="section bare">{card_grid(ctx, ax['cards'], eager=3)}</section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}], a['box'] = h3, p, btn,
    a['related'] = [{href, title}], a['final'] = h2, p."""
    parts, first_img = [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append(window(ctx, b['img'], lazy=not first_img))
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
<div class="article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="plate aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now', 'key-wide')} {call_link()}</p></div>
    {'<nav class="keep-reading" aria-label="Keep reading"><h2 class="legend">Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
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
    rows = '<dl class="details">%s</dl>' % ''.join('<div><dt class="legend">%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="section bare">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</section>
<section class="section bare story prose">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', 'split')}
{section(ab['details']['h2'], rows, '', '', 'split')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="section bare">{faq_list(ctx, f['items'], 'faq')}</section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first=key('Contact Us', ctx.url('/contact/'), 'key-book key-xl'))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s"><span class="window">%s</span><span class="shot-cap">%s</span></button>' % (
        esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="section bare"><div class="gallery">{figs}</div></section>
{section('Before and After', plate(before_after(ctx, d), 'proof-wide'), '', 'Flip the switch to see the difference.', 'split')}
<dialog class="lightbox" aria-label="Photo"><div class="window"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""></div><p></p><form method="dialog"><button class="key">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="key key-book key-xl" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="section bare">{stat_list(r['stats'])}</section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), 'split')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), '', '', 'split')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header">
  <div class="nameplate">
    {crumbs(ctx, [('', 'Book Online')])}
    <h1>{esc(b['h1'])}</h1>
    <p class="lead">{esc(b['promise'])}</p>
    <p class="actions"><button class="key key-book key-xl" type="button" data-demo-book><span>{esc(b['btn'])}</span>{ARROW}</button> {call_link()} <a class="key" href="{esc(b['wa'])}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span>{ARROW}</a></p>
    <p class="note">{esc(b['note'])}</p>
    <p class="note">{chip(STARS + '<span>%s</span>' % esc(b['rating']), 'rating-chip')}</p>
    <ul class="facts">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
  </div>
  {vent('vent-head')}
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', plate(before_after(ctx, d), 'proof-wide'), '', 'Flip the switch to see the difference.', 'split')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), 'split')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<p class="legend band-legend">Proudly serving</p><ul class="facts">%s</ul>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')), 'split')}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), 'split')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt class="legend">%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="section bare contact">
  <div class="plate contact-form">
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
      <button class="key key-book key-xl" type="submit"><span>{esc(c['submit'])}</span>{ARROW}</button>
    </form>
  </div>
  <div class="contact-ways"><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), 'split')}
{cta(ctx, t['help']['h'], t['help']['p'], first=key('Call ' + PHONE, TEL, 'key-book key-xl'))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(l['href']), esc(l['title']), ARROW) for l in n['popular']['links'])
    body = f'''<section class="page-header">
  <div class="nameplate">
    <p class="chip">Error 404</p>
    <h1>{esc(n['h1'])}</h1>
    <p class="lead">{esc(n['sub'])}</p>
    <p class="actions">{key('Back to Home', ctx.url('/'), 'key-book')} {more_link(ctx, '/services/', 'View Services')}</p>
  </div>
  {vent('vent-head')}
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']), 'split')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
