"""13 · POSTER: the site as a series of Swiss posters.

One grotesque (Schibsted Grotesk), three flat fields (signal, paper, black), a visible twelve-column grid and the
business's real figures set as the largest things on the page. DESIGN.md holds the system; read it before changing this.

How the file is organised
    pieces    layout() and the shared components every page is built from (field, head, buttons, figures, lists ...)
    pages     one function per page type. page_home() is fully composed; the others run through the same components.

Every band of a page is a "field":  field(body, 'signal' | 'paper' | 'black').  Alternate them; never two alike in a row.
"""
import re

from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400..900&display=swap'
THEME_COLOR = '#ff4b14'
FIELD_COLOR = {'signal': '#ff4b14', 'paper': '#f3f0e8', 'black': '#0d0d0d'}

# The field a page opens on (the header takes the same colour). Services signal, areas black, articles paper.
TOP = {'home': 'signal', 'services': 'signal', 'service': 'signal', 'areas': 'black', 'area': 'black',
       'articles': 'paper', 'article': 'paper', 'about': 'paper', 'faq': 'paper', 'gallery': 'black', 'reviews': 'black',
       'booking': 'signal', 'contact': 'paper', 'thanks': 'signal', 'notfound': 'black'}

# Drawn details. One arrow for the whole site: square ends, mitred head.
ARROW = ('<svg class="arrow" viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.6" '
         'stroke-linecap="square" stroke-linejoin="miter" aria-hidden="true"><path d="M3.5 12h16M13 5.5l6.5 6.5-6.5 6.5"/></svg>')
JS_ON = "<script>document.documentElement.className += ' js';</script>\n"

# Where the subject sits in the tall service photos, so the 3:4 crop keeps it.
FOCUS = {'svc-installations.webp': '50% 46%', 'svc-bird-nest.webp': '50% 30%', 'svc-repairs.webp': '40% 50%'}

SITE_INFO = {}          # the business details (hours ...) of the live About page, remembered once per build


def _remember(d):
    if not SITE_INFO:
        for k, v in d['about']['details']['rows']:
            SITE_INFO[k] = v


# ------------------------------------------------------------------ small pieces
def gridlines():
    """The construction lines of the poster: thirteen hairlines on the column edges. They draw when the field arrives."""
    return '<div class="gridlines" aria-hidden="true"><div class="wrap">%s</div></div>' % ('<i></i>' * 13)


def spine(*parts):
    """A vertical label in the left margin of a field (720px and up). Decorative: the same words are on the page."""
    return '<p class="spine" aria-hidden="true">%s</p>' % ''.join('<span>%s</span>' % esc(p) for p in parts if p)


def field(body, color='paper', cls='', sid='', lines=False, label=()):
    """A full-bleed band of one flat colour. Everything inside takes its colours from it."""
    return f'''<section class="field field--{color} {cls}"{' id="%s"' % sid if sid else ''}>
{gridlines() if lines else ''}{spine(*label) if label else ''}{body}
</section>'''


def num(value, cls=''):
    """A real figure as a numeral. Screen readers and no-JS visitors get the value; script.js counts the visible copy up once."""
    v = esc(value)
    return '<span class="num %s" data-count="%s"><span class="sr">%s</span><span class="num-v" aria-hidden="true">%s</span></span>' % (cls, v, v, v.replace(',', '<span class="num-c">,</span>'))


def ph(ctx, im, cls='', lazy=True, duo=False, attrs=''):
    """A photo in the house treatment: square, greyscale, firm contrast. Job photos return to colour on hover or press;
    atmosphere pictures (duo=True) turn to an orange duotone."""
    return '<span class="ph%s %s">%s</span>' % (' ph--duo' if duo else '', cls, ctx.img(im, lazy=lazy, attrs=attrs))


def book_link(ctx, label='Book Now', cls='btn'):
    return '<a class="%s" href="%s"><span class="btn-t">%s</span><span class="btn-a">%s</span></a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def demo_button(label, cls='btn'):
    """The booking page's own button: the demo guard catches it, nothing is ever booked."""
    return '<button class="%s" type="button" data-demo-book><span class="btn-t">%s</span><span class="btn-a">%s</span></button>' % (cls, esc(label), ARROW)


def btn_link(href, label, cls='btn', ext=False):
    return '<a class="%s" href="%s"%s><span class="btn-t">%s</span><span class="btn-a">%s</span></a>' % (
        cls, esc(href), ' target="_blank" rel="noopener"' if ext else '', esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='btn btn--line'):
    return '<a class="%s" href="%s"><span class="btn-t">%s</span></a>' % (cls, TEL, esc(label))


def wa_link(label='Chat on WhatsApp', cls='btn btn--line', href=WA):
    return '<a class="%s" href="%s" target="_blank" rel="noopener"><span class="btn-t">%s</span></a>' % (cls, esc(href), esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def info_block(cls='', serving=False, call=True):
    """Phone and hours as label / value rows on hairlines. Top right of every poster header."""
    hours = ''.join('<span>%s</span>' % esc(x.strip()) for x in SITE_INFO.get('Hours', '').split('·') if x.strip())
    tel = f'<div><dt>Call</dt><dd><a class="info-tel" href="{TEL}">{PHONE}</a></dd></div>' if call else ''
    serve = '<div><dt>Serving</dt><dd>%s</dd></div>' % esc(SITE_INFO.get('Serving', '')) if serving else ''
    return f'''<aside class="info {cls}" aria-label="Phone and hours"><dl>
  {tel}
  <div><dt>Hours</dt><dd class="info-hours">{hours}</dd></div>
  {serve}</dl></aside>'''


def head_block(title, lead='', tag='h2', cls='', extra=''):
    """The head of a section: a d1 title flush left, a narrow lead column at the right."""
    return f'''<div class="head {cls}">
  <{tag} class="d1">{esc(title)}</{tag}>
  {'<div class="head-side">%s%s</div>' % ('<p class="lead">%s</p>' % lead if lead else '', extra) if (lead or extra) else ''}
</div>'''


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % '<i aria-hidden="true"></i>'.join(parts)


# ------------------------------------------------------------------ the document
def layout(ctx, meta, body, current='', top=None):
    """The whole document: head, header with the real logo and navigation, main, footer, scripts.
    top = the field the page opens on ('signal' | 'paper' | 'black'); the header takes its colour."""
    top = top or TOP.get(ctx.kind, 'paper')
    nav = ''.join('<li><a href="%s"%s>%s</a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    hours = '<br>'.join(esc(x.strip()) for x in SITE_INFO.get('Hours', '').split('·') if x.strip())
    logo = {'src': 'logo.webp', 'alt': 'Dryer Vent Services'}
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, FIELD_COLOR[top], JS_ON)}</head>
<body class="page-{ctx.kind} top-{top}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header" data-header>
  <a class="plate" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img(logo, lazy=False)}</a>
  <nav class="site-nav" id="site-nav" aria-label="Main">
    <ul class="nav-list">{nav}</ul>
    <div class="nav-foot">
      {book_link(ctx, 'Book Now', 'btn nav-book')}
      <a class="nav-tel" href="{TEL}">{PHONE}</a>
      <p class="nav-hours">{hours}</p>
    </div>
  </nav>
  <div class="hd-right">
    <a class="hd-tel" href="{TEL}">{PHONE}</a>
    <a class="btn btn--sm hd-book" href="{ctx.url('/booking/')}"><span class="btn-t">Book<span class="hd-book-now"> Now</span></span><span class="btn-a">{ARROW}</span></a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-ico" aria-hidden="true"><i></i><i></i></span><span class="menu-txt">Menu</span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer field field--paper">
  <div class="wrap">
    <div class="ft-grid">
      <div class="ft-brand">
        <a class="ft-logo" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
        <p>Staten Island, New York<br>Serving homes across the area</p>
      </div>
      <nav class="ft-col" aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
      <nav class="ft-col" aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
      <div class="ft-col ft-touch"><h2>Get in touch</h2><ul>
        <li><a class="ft-tel" href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
    </div>
    <div class="ft-base">
      <p><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
        <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
      <button class="grid-switch" type="button" data-grid aria-pressed="false"><span class="grid-ico" aria-hidden="true"><i></i><i></i><i></i></span><span>Grid</span></button>
    </div>
  </div>
</footer>
<button class="grid-switch grid-float is-off" type="button" data-grid aria-pressed="false"><span class="grid-ico" aria-hidden="true"><i></i><i></i><i></i></span><span>Grid</span></button>
<div class="grid-overlay" aria-hidden="true"><div class="wrap">{'<i></i>' * 12}</div></div>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ components used on many pages
def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', color=None, figure='', figure_label='', duo=False):
    """Top of every inner page, as a poster: breadcrumb, the h1 in d1, the lead, the info block, and either a photo that
    hangs over the bottom edge of the field or a giant real figure sunk into it.
    color = the field ('signal' | 'paper' | 'black'; by default the one of the page's section). figure = a REAL number."""
    color = color or TOP.get(ctx.kind, 'paper')
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    fig = ''
    if figure:
        fig = '<p class="poster-fig fig">%s%s</p>' % (num(figure), ' <span class="fig-label">%s</span>' % esc(figure_label) if figure_label else '')
    pic = '<figure class="poster-photo">%s</figure>' % ph(ctx, photo, lazy=False, duo=duo) if photo else ''
    body = f'''<div class="wrap poster-grid{' has-photo' if photo else ''}{' has-fig' if figure else ''}">
  {crumbs(ctx, trail) if trail else ''}
  <h1 class="d1 poster-title">{esc(h1)}</h1>
  {info_block('poster-info')}
  <div class="poster-text">
    {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
    {extra}{act}
  </div>
  {pic}{fig}
</div>'''
    return field(body, color, 'poster', lines=True)


def section(title, body, sid='', lead='', cls='', color='paper', lines=False, label=()):
    """A field with a section head (d1 title, lead in the side column) and its content."""
    inner = f'''<div class="wrap">
  {head_block(title, lead) if title else ''}
  {body}
</div>'''
    return field(inner, color, 'section ' + cls, sid, lines, label)


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing field: black, the heading, then the phone number at full width as one link, then book / WhatsApp.
    On the booking page the button is the demo-safe one (data-demo-book)."""
    b = first or (demo_button(btn) if demo_book else book_link(ctx, btn))
    body = f'''<div class="wrap">
  <h2 class="d1 closing-title">{esc(h2)}</h2>
  {'<p class="lead closing-lead">%s</p>' % esc(p) if p else ''}
  <p class="closing-call"><a class="closing-tel num" href="{TEL}"><span class="sr">Call </span>{PHONE}</a></p>
  <div class="closing-foot">
    <p class="actions">{b} {wa_link()}</p>
    {info_block('closing-info', serving=True, call=False)}
  </div>
</div>'''
    return field(body, 'black', 'closing', sid, lines=True)


def faq_list(ctx, items, name):
    """Numbered questions. Native <details>, so they open without JavaScript; one open at a time."""
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span class="faq-no" aria-hidden="true">%02d</span><span class="faq-q">%s</span>'
                   '<span class="faq-mark" aria-hidden="true"></span></summary><div class="answer">%s</div></details>' % (
                       name, ' open' if i == 0 else '', i + 1, esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True):
    """The diptych: before | after side by side over the 18 real jobs. script.js changes the job (buttons, arrow keys,
    swipe) and switches the pair between greyscale and its real colour."""
    first, alt, n = d['ba'][0], d['ba_alt'], len(d['ba'])
    return f'''<div class="dip" data-dip data-pairs="{','.join(d['ba'])}">
  <div class="dip-pair" tabindex="0" role="group" aria-label="Before and after photos. Use the arrow keys to change the job.">
    <figure class="dip-side"><span class="ph">{ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'dip-before', lazy)}</span><figcaption>Before</figcaption></figure>
    <figure class="dip-side dip-side--after"><span class="ph">{ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'dip-after', lazy)}</span><figcaption>After</figcaption></figure>
  </div>
  <div class="dip-panel">
    <p class="dip-count" aria-live="polite"><span class="dip-job">Job</span> <span class="num dip-no">01</span> <span class="dip-of">of {n}</span></p>
    <div class="dip-ctrl">
      <button type="button" class="sq dip-prev" aria-label="Previous job">{ARROW}</button>
      <button type="button" class="sq dip-next" aria-label="Next job">{ARROW}</button>
      <button type="button" class="switch dip-colour" aria-pressed="false"><span class="switch-box" aria-hidden="true"></span>Color</button>
    </div>
  </div>
</div>'''


def quote(r, tag='li', cls=''):
    long = ' quote--long' if len(r['text']) > 200 else ''
    return ('<%s class="quote%s %s"><figure><blockquote>%s</blockquote><figcaption><b>%s</b><span>%s</span><span>Google</span></figcaption></figure></%s>' % (
        tag, long, cls, esc(r['text']), esc(reviewer(r)), esc(r['when']), tag))


def quote_stage(items):
    """One huge flush-left quote at a time, with previous and next. Without JavaScript all of them are listed."""
    return f'''<div class="quotes" data-quotes>
  <ol class="quotes-list">{''.join(quote(r, cls='is-on' if i == 0 else '') for i, r in enumerate(items))}</ol>
  <div class="quotes-ctrl">
    <button type="button" class="sq quotes-prev" aria-label="Previous review">{ARROW}</button>
    <button type="button" class="sq quotes-next" aria-label="Next review">{ARROW}</button>
    <p class="quotes-count" aria-live="polite"><span class="quotes-i">1</span> of {len(items)}</p>
  </div>
</div>'''


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page), all readable at once, on hairlines."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<ol class="quote-list">%s</ol>' % ''.join(quote(r) for r in items)


def stat_list(stats):
    """stats: (value, label) pairs, all real figures from the live site, as a row of giant numerals."""
    return '<ul class="figs">%s</ul>' % ''.join('<li class="fig">%s <span class="fig-label">%s</span></li>' % (num(value), esc(label)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def step_list(items):
    """1, 2, 3 as giant numerals standing on a rule, the text hanging under them."""
    return '<ol class="steps">%s</ol>' % ''.join(
        '<li class="step"><span class="num step-no" aria-hidden="true"><span>%d</span></span><div class="step-body"><h3>%s</h3><p>%s</p></div></li>' % (i + 1, esc(s['h']), esc(s['p']))
        for i, s in enumerate(items))


def card_grid(ctx, items, eager=0, duo=False, start=1):
    """The index list: numbered rows with a small photo, a title and one line. Services, areas, articles."""
    rows = ''.join(
        '<li><a class="index-row" href="%s"><span class="index-no" aria-hidden="true">%02d</span>%s<strong class="index-title">%s</strong>'
        '<span class="index-desc">%s</span><span class="index-go" aria-hidden="true">%s</span></a></li>' % (
            ctx.url(c['href']), i + start, ph(ctx, c['img'], 'index-ph', lazy=i >= eager, duo=duo), esc(c['title']), esc(c['desc']), ARROW)
        for i, c in enumerate(items))
    return '<ol class="index">%s</ol>' % rows


def area_groups(ctx, groups, skip=''):
    """The twelve service areas as two long bold lists. A row swaps colours on hover."""
    out = ''
    for g in groups:
        links = ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(c['href']), esc(c['title']), ARROW)
                        for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div class="areas-col"><h3>%s</h3><ul>%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), links)
    return '<div class="areas">%s</div>' % out


# ------------------------------------------------------------------ the homepage
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    n_jobs, n_areas = len(d['ba']), sum(len(g['cards']) for g in ai['groups'])

    # 1 · signal. The poster: h1 across nine columns, info block top right, the van, three figures sunk into the edge.
    w = h['h1'].split(' ')                                               # Expert | Dryer | Vent | Cleaning | & | Repair
    lines = [w[0], ' '.join(w[1:3]), w[3], '\u00a0'.join(w[4:])] if len(w) == 6 else [h['h1']]
    title = ' '.join('<span>%s</span>' % esc(x) for x in lines)
    t = h['trust']                                                        # the four trust lines of the live homepage
    since, jobs, rating = (n['value'] for n in ab['numbers'])             # 2020, 2,000+, 5.0
    count, count_label = rv['stats'][1]                                   # 103, Google reviews
    hero = f'''<div class="wrap hero-grid">
  <h1 class="hero-title">{title}</h1>
  {info_block('hero-info')}
  <p class="lead hero-lead">{esc(h['sub'])}</p>
  <p class="actions hero-actions">{book_link(ctx)} {call_link()}</p>
  <figure class="hero-van">{ph(ctx, {'src': 'van-900.webp', 'alt': ab['img']['alt']}, lazy=False)}<figcaption>{esc(t[1])}</figcaption></figure>
  <ul class="hero-figs">
    <li class="fig fig--a">{num(jobs)} <span class="fig-label">{esc(t[3].replace(jobs, '').strip())}</span></li>
    <li class="fig fig--b"><span class="fig-label">{esc(t[2])}</span> {num(count)} <span class="fig-unit">{esc(count_label)}</span></li>
    <li class="fig fig--c"><span class="fig-label">{esc(t[0].replace(since, '').strip())}</span> {num(since)}</li>
  </ul>
</div>'''

    # 2 · paper. Services 01 to 06 in huge type on hairlines; the cursor photo lives here.
    rows = ''
    for i, s in enumerate(si['rows']):
        pos = FOCUS.get(s['img']['src'], '')
        rows += f'''<li class="svc-row{' is-open' if i == 0 else ''}" data-no="{i + 1:02d}">
    <a class="svc-link" href="{ctx.url(s['href'])}"><span class="svc-no" aria-hidden="true">{i + 1:02d}</span><span class="svc-title">{esc(s['title'])}</span></a>
    <button class="svc-toggle" type="button" aria-expanded="{'true' if i == 0 else 'false'}" aria-controls="svc-{i + 1}" aria-label="Show {esc(s['title'])}"><span class="faq-mark" aria-hidden="true"></span></button>
    <div class="svc-panel" id="svc-{i + 1}"><div class="svc-panel-in">
      <span class="ph svc-ph">{ctx.img(s['img'], attrs='style="object-position: %s"' % pos if pos else '')}</span>
      <p class="svc-desc">{esc(s['desc'])}</p>
      <a class="more svc-more" href="{ctx.url(s['href'])}" aria-label="View service: {esc(s['title'])}"><span>View service</span>{ARROW}</a>
    </div></div>
    <span class="svc-go" aria-hidden="true">{ARROW}</span>
  </li>'''
    services = f'''<div class="wrap">
  {head_block('What We Do', esc(si['sub']))}
  <div class="svc" data-svc>
    <ol class="svc-list">{rows}</ol>
    <div class="svc-frame" aria-hidden="true"><div class="svc-frame-in"><div class="svc-frame-ph"></div><p class="svc-frame-cap"><b>01</b><span></span></p></div></div>
  </div>
  <p class="section-more">{more_link(ctx, '/services/', 'View All Services')}</p>
</div>'''

    # 3 · black. Before and after as a diptych, with the job number as the figure.
    work = f'''<div class="wrap">
  {head_block('Before and After', '%d real jobs, each photographed before and after.' % n_jobs, extra='<p class="head-more">%s</p>' % more_link(ctx, '/gallery/', 'See more photos'))}
  {before_after(ctx, d)}
</div>'''

    # 4 · signal. The process as 1, 2, 3.
    process = f'''<div class="wrap">
  {head_block(cl['process']['h2'], esc(cl['process']['p']))}
  {step_list(cl['process']['steps'])}
</div>'''

    # 5 · paper. Who we are: the van across the top edge of the field, then three text columns.
    about = f'''<div class="wrap about-grid">
  <figure class="about-van">{ph(ctx, ab['img'])}<figcaption><b>{esc(ab['card']['h3'])}</b> <span>{esc(ab['card']['p'])}</span></figcaption></figure>
  <h2 class="d1 about-title">{esc(ab['h1'])}</h2>
  <div class="about-story">
    <p class="lead">{ctx.rich(ab['story'][1])}</p>
    <p>{ctx.rich(ab['story'][2])}</p>
    <p>{more_link(ctx, '/about/', ab['h1'])}</p>
  </div>
  <div class="about-way">
    <h3>{esc(ab['way']['h2'])}</h3>
    {check_list(ctx, ab['way']['list'])}
  </div>
</div>'''

    # 6 · black. One huge quote at a time; 5.0 is the figure.
    picks = [bk['reviews']['items'][i] for i in (7, 0, 3, 4, 9) if i < len(bk['reviews']['items'])]
    reviews = f'''<div class="wrap reviews-grid">
  <h2 class="d1 reviews-title">Customer Reviews</h2>
  <p class="reviews-fig fig">{num(rating, 'num--giant')} <span class="fig-label">{esc(rv['stats'][0][1])}</span></p>
  <p class="lead reviews-lead">{esc(bk['reviews']['p'])} <span class="reviews-count">{esc(bk['reviews']['score'])} {esc(bk['reviews']['count'])}.</span></p>
  {quote_stage(picks)}
  <p class="reviews-more">{more_link(ctx, '/reviews/', 'Read All Reviews')}</p>
</div>'''

    # 7 · signal. The twelve areas as two long bold lists; 12 runs behind them.
    areas = f'''<p class="areas-bg num" aria-hidden="true"><span data-drift="0.12">{n_areas}</span></p>
<div class="wrap">
  {head_block(ai['h1'], esc(ai['sub']))}
  {area_groups(ctx, ai['groups'])}
</div>'''

    # 8 · paper. The three homepage questions, numbered.
    faq = f'''<div class="wrap">
  {head_block('Frequently Asked Questions', 'Common questions about dryer vent maintenance.', extra='<p class="head-more">%s</p>' % more_link(ctx, '/faq/', 'View All FAQs'))}
  {faq_list(ctx, h['faq'], 'home-faq')}
</div>'''

    body = '\n'.join([
        field(hero, 'signal', 'hero', lines=True, label=('Dryer Vent Services', 'Staten Island, New York')),
        field(services, 'paper', 'section services', 'services', label=('What We Do', '01 to %02d' % len(si['rows']))),
        field(work, 'black', 'section work', 'work', label=('Before and After',)),
        field(process, 'signal', 'section process', 'process', lines=True, label=(cl['process']['h2'],)),
        field(about, 'paper', 'section about', 'about', label=(ab['h1'],)),
        field(reviews, 'black', 'section reviews', 'reviews', label=('Customer Reviews',)),
        field(areas, 'signal', 'section areas-field', 'areas', lines=True, label=(ai['h1'],)),
        field(faq, 'paper', 'section questions', 'faq', label=('Frequently Asked Questions',)),
        cta(ctx, ab['cta']['h2'], sid='book'),
    ])
    return layout(ctx, h['meta'], body, '/')


# ------------------------------------------------------------------ the inner pages (composed in the next stage; they already run on the system)
def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub'], figure=str(len(si['rows'])), figure_label='services') + f'''
{section('', card_grid(ctx, si['rows'], eager=3), color='paper')}
{section('Before and After', before_after(ctx, d), '', '%d real jobs, each photographed before and after.' % len(d['ba']), color='signal')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    rows = d['services_index']['rows']
    others = [r for r in rows if not r['href'].endswith('/%s/' % s['slug'])]
    no = next((i + 1 for i, r in enumerate(rows) if r['href'].endswith('/%s/' % s['slug'])), 1)
    why = '<div class="prose">%s</div>' % ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img'],
                       figure='%02d' % no, figure_label='of %02d services' % len(rows)) + f'''
{section(s['why']['h2'], '<div class="split">%s</div>' % why, color='paper')}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), color='signal', lines=True)}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]) + '<p class="section-more">%s</p>' % more_link(ctx, '/services/', 'View All Services'), color='paper')}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    n = sum(len(g['cards']) for g in ai['groups'])
    groups, start = '', 1
    for i, g in enumerate(ai['groups']):
        groups += section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0, duo=True, start=start), '', esc(g['p']), color='paper' if i % 2 == 0 else 'signal')
        start += len(g['cards'])
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub'], figure=str(n), figure_label='service areas') + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="tag">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now', duo=True) + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']), color='paper')}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), color='signal')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']), color='paper')}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']), color='signal', lines=True)}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False, figure=str(len(ax['cards'])), figure_label='articles') + f'''
{section('', card_grid(ctx, ax['cards'], eager=3, duo=True), color='paper')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}], a['box'] = h3, p, btn,
    a['related'] = [{href, title}], a['final'] = h2, p."""
    parts, first_img = [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append('<figure>%s</figure>' % ph(ctx, b['img'], lazy=not first_img, duo=True))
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
    inner = f'''<div class="wrap article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav class="aside-more" aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
  </aside>
</div>'''
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False) + '\n' + field(inner, 'paper', 'section article-field') + '\n' + cta(ctx, fin['h2'], fin['p'])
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
{section('', stat_list([(n['value'], n['label']) for n in ab['numbers']]), color='signal', lines=True)}
{section('', '<div class="prose story">%s<p class="callout"><strong>%s</strong> %s</p></div>' % (story, esc(ab['card']['h3']), esc(ab['card']['p'])), color='paper')}
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), color='signal')}
{section(ab['details']['h2'], rows, color='paper')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False, figure=str(len(f['items'])), figure_label='questions') + f'''
{section('', faq_list(ctx, f['items'], 'faq'), color='paper')}
{cta(ctx, f['cta']['h2'], f['cta']['p'], first=btn_link(ctx.url('/contact/'), 'Contact Us'))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (
        esc(f['cap']), ph(ctx, f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False, figure=str(len(g['figs'])), figure_label='job photos') + f'''
{section('', '<div class="gallery">%s</div>' % figs, color='paper')}
{section('Before and After', before_after(ctx, d), '', '%d real jobs, each photographed before and after.' % len(d['ba']), color='signal')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="btn btn--sm"><span class="btn-t">Close</span></button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = btn_link(r['rate']['href'], r['rate']['btn'], ext=True)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
{section('', stat_list(r['stats']), color='signal', lines=True)}
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), color='paper')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), color='signal')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band = ''.join('<li>%s</li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    extra = f'''<p class="actions">{demo_button(b['btn'])} {call_link()} {wa_link(href=b['wa'])}</p>
    <p class="note">{esc(b['note'])}</p>
    <p class="note note--rating">{esc(b['rating'])}</p>
    <ul class="trust">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>'''
    body = page_header(ctx, [('', 'Book Online')], b['h1'], b['promise'], actions=False, extra=extra) + f'''
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), color='paper')}
{section('Before and After', before_after(ctx, d), '', '%d real jobs, each photographed before and after.' % len(d['ba']), color='black')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), color='paper')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="band"><p>Proudly serving</p><ul class="trust">%s</ul></div>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')), color='signal')}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), color='paper')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    inner = f'''<div class="wrap contact">
  <div class="contact-form">
    <h2 class="d3">{esc(c['form_h2'])}</h2><p class="note">{esc(c['form_note'])}</p>
    <form class="form" id="contact-form" novalidate>
      <div class="field-row"><label for="name">Full Name *</label><input id="name" name="name" type="text" autocomplete="name" required></div>
      <div class="field-row"><label for="email">Email *</label><input id="email" name="email" type="email" autocomplete="email" required></div>
      <div class="field-row"><label for="phone">Phone *</label><input id="phone" name="phone" type="tel" autocomplete="tel" required></div>
      <div class="field-row"><label for="phone2">Confirm Phone *</label><input id="phone2" name="phone2" type="tel" required></div>
      <div class="field-row"><label for="zip">ZIP code *</label><input id="zip" name="zip" type="text" inputmode="numeric" autocomplete="postal-code" required></div>
      <fieldset><legend>Which service do you need? (select at least one) *</legend>
        <label><input type="checkbox" id="svc-cleaning" name="service" value="cleaning"> <span>Dryer Vent Cleaning</span></label>
        <label><input type="checkbox" id="svc-repair" name="service" value="repair"> <span>Repair</span></label>
        <label><input type="checkbox" id="svc-install" name="service" value="install"> <span>New Installation</span></label>
      </fieldset>
      <div class="field-row"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="5"></textarea></div>
      <button class="btn" type="submit"><span class="btn-t">{esc(c['submit'])}</span><span class="btn-a">{ARROW}</span></button>
    </form>
  </div>
  <div class="contact-ways"><h2 class="d3">Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</div>'''
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + '\n' + field(inner, 'paper', 'section') + '\n' + cta(ctx, c['skip'], btn=c['skip_btn'])
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), color='paper')}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), color='signal')}
{cta(ctx, t['help']['h'], t['help']['p'], first=btn_link(TEL, 'Call ' + PHONE))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(l['href']), esc(l['title']), ARROW) for l in n['popular']['links'])
    extra = '<p class="actions">%s %s</p>' % (btn_link(ctx.url('/'), 'Back to Home'), more_link(ctx, '/services/', 'View Services'))
    body = page_header(ctx, [], n['h1'], n['sub'], actions=False, extra=extra, figure='404', figure_label='Error 404') + f'''
{section(n['popular']['h2'], links, '', esc(n['popular']['p']), color='paper')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)


# Every page function first remembers the business details (hours, phone) that the header, the info block and the
# closing field show on every page.
def _wrap(fn):
    def run(ctx, d, *rest):
        _remember(d)
        return fn(ctx, d, *rest)
    run.__name__, run.__doc__ = fn.__name__, fn.__doc__
    return run


for _name in ('page_home', 'page_services', 'page_service', 'page_areas', 'page_area', 'page_articles', 'page_article', 'page_about',
              'page_faq', 'page_gallery', 'page_reviews', 'page_booking', 'page_contact', 'page_thanks', 'page_404'):
    globals()[_name] = _wrap(globals()[_name])
