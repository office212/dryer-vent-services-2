"""15 · COPPER: quiet luxury. An espresso room, bone type, and copper that behaves like polished metal.

The system is written down in DESIGN.md. Everything a page shows comes from `d` (the content of the live site);
the only words typed here are short interface wording (Menu, Close, Job 01, Before, After, counters).

    layout(ctx, d, meta, body, current)   the whole document: head, header, phone menu, main, footer
    mix(text, it)                         a headline that mixes roman and italic
    label / frame / book_link / call_link / more_link / crumbs
    page_header / section / cta           the three blocks every inner page is built from
    faq_list / before_after / review_list / review_stage / stat_list / check_list / step_list
    card_grid / index_list / area_groups / seal / stars

Hooks that script.js and style.css understand, on any element:
    data-metal   it is copper: the light crosses it          data-rise   a headline whose lines rise into place
    data-mask    a frame whose photo is unmasked             data-draw   a hairline that draws itself
"""
from kit import *
import re

FONTS = 'https://fonts.googleapis.com/css2?family=Bodoni+Moda:ital,opsz,wght@0,6..96,400..600;1,6..96,400..600&family=Jost:wght@300..500&display=swap'
THEME_COLOR = '#1a1512'

# Reveals are an enhancement: they hang on html.js, which this line sets before the first paint.
# If script.js never arrives, the class is taken away again and the page is simply all there.
HEAD_JS = ("<script>(function(h){h.className+=' js';setTimeout(function(){if(!window.__copper)"
           "h.className=h.className.replace(/(^|\\s)js(?=\\s|$)/,'')},5000)})(document.documentElement)</script>\n")

ARROW = ('<svg class="arrow" viewBox="0 0 34 12" width="34" height="12" fill="none" stroke="currentColor" '
         'stroke-width="1.2" aria-hidden="true"><path d="M0 6h32.5M27.5 1.5 33 6l-5.5 4.5"/></svg>')
STAR = '<svg viewBox="0 0 20 20" width="14" height="14" aria-hidden="true"><path d="M10 1.2l2.6 5.6 6.1.8-4.5 4.2 1.2 6L10 14.9l-5.4 2.9 1.2-6L1.3 7.6l6.1-.8z"/></svg>'


# ------------------------------------------------------------------ small pieces
def mix(text, it=None):
    """A headline that mixes roman and italic. `it` is the phrase to set in italic; by default it is the last word.
    Pass it='' for no italic at all. The text itself is never changed."""
    if it == '':
        return esc(text)
    if it is None:
        head, _, last = text.rstrip().rpartition(' ')
        return '%s <em>%s</em>' % (esc(head), esc(last)) if head else '<em>%s</em>' % esc(last)
    i = text.find(it)
    if i < 0:
        return esc(text)
    return '%s<em>%s</em>%s' % (esc(text[:i]), esc(it), esc(text[i + len(it):]))


def label(text, tag='p', cls=''):
    """The caps line that leads a section. `text` is plain text."""
    return '<%s class="label%s" data-metal>%s</%s>' % (tag, ' ' + cls if cls else '', esc(text), tag)


def hours_line(text):
    """Opening hours: each part stays whole when the line wraps, and the dot stays at the end of its line."""
    parts = text.split(' · ')
    return ' '.join('<span class="keep">%s%s</span>' % (esc(p), ' ·' if i < len(parts) - 1 else '') for i, p in enumerate(parts))


def stars():
    return '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)


def book_link(ctx, text='Book Now', cls='btn', attrs=''):
    return '<a class="%s" href="%s" data-metal%s><span class="btn-label">%s</span>%s</a>' % (
        cls, ctx.url('/booking/'), ' ' + attrs if attrs else '', esc(text), ARROW)


def demo_button(text, cls='btn'):
    """The booking page's own button: it never books anything (guard.js answers it)."""
    return '<button class="%s" type="button" data-demo-book data-metal><span class="btn-label">%s</span>%s</button>' % (cls, esc(text), ARROW)


def link_button(href, text, cls='btn', external=False):
    return '<a class="%s" href="%s" data-metal%s><span class="btn-label">%s</span>%s</a>' % (
        cls, esc(href), ' target="_blank" rel="noopener"' if external else '', esc(text), ARROW)


def call_link(text='Call ' + PHONE, cls='call'):
    """The phone number as a link. The number itself is set apart so that it can be styled as figures.
    With a .btn class it becomes a button in the system (label span, copper keyline)."""
    t = esc(text).replace(PHONE, '<span class="num">%s</span>' % PHONE)
    if 'btn' in cls.split():
        return '<a class="%s" href="%s" data-metal><span class="btn-label">%s</span></a>' % (cls, TEL, t)
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, t)


def more_link(ctx, href, text):
    return '<a class="more" href="%s" data-metal><span>%s</span>%s</a>' % (ctx.url(href), esc(text), ARROW)


def crumbs(ctx, trail):
    parts = ['<li><a href="%s">Home</a></li>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<li><a href="%s">%s</a></li>' % (ctx.url(href), esc(name)) if href else '<li><span aria-current="page">%s</span></li>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol>%s</ol></nav>' % ''.join(parts)


def frame(ctx, im, cls='', lazy=True, cap=''):
    """A photo in the copper keyline. `cap` is ready HTML for the caption line under it."""
    if not im:
        return ''
    if isinstance(im, str):
        im = {'src': im, 'alt': ''}
    w, h = ctx.sizes.get(im['src'], (im.get('w') or 3, im.get('h') or 4))
    shape = ' frame-wide' if w > h else ''
    c = '<figcaption class="frame-cap">%s</figcaption>' % cap if cap else ''
    return '<figure class="photo%s"><div class="frame%s" data-metal data-mask>%s</div>%s</figure>' % (
        ' ' + cls if cls else '', shape, ctx.img(im, lazy=lazy), c)


def seal(text, num):
    """The round seal: real text turning slowly around a small copper dial."""
    ring = esc((text.upper() + ' · ').replace(' · ', '\u00a0\u00a0·\u00a0\u00a0'))
    return f'''<div class="seal" data-seal>
  <svg class="seal-ring" viewBox="0 0 200 200" aria-hidden="true" focusable="false">
    <defs><path id="seal-arc" d="M100 100m-79 0a79 79 0 1 1 158 0a79 79 0 1 1-158 0"/></defs>
    <text><textPath href="#seal-arc" textLength="490" lengthAdjust="spacing">{ring}</textPath></text>
  </svg>
  <div class="seal-dial" data-metal><span class="seal-num">{esc(num)}</span>{stars()}</div>
  <span class="sr">{esc(text)}</span>
</div>'''


# ------------------------------------------------------------------ the shell
def layout(ctx, d, meta, body, current=''):
    """The whole document: head, header with the real logo and navigation, the phone menu, main, footer, scripts."""
    hours = d['about']['details']['rows'][0]
    nav = ''.join('<li style="--i:%d"><a href="%s"%s><span>%s</span></a></li>' % (i, ctx.url(h), ' aria-current="page"' if h == current else '', n) for i, (h, n) in enumerate(NAV))
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    logo = {'src': 'logo.webp', 'alt': 'Dryer Vent Services'}
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, HEAD_JS)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="bar">
    <a class="plaque" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home" data-metal>{ctx.img(logo, lazy=False)}</a>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul class="nav-list">{nav}</ul>
      <div class="nav-foot">
        {book_link(ctx, 'Book Now')}
        {call_link(cls='btn btn-quiet')}
        <p class="nav-hours"><span class="label">{esc(hours[0])}</span> <span>{hours_line(hours[1])}</span></p>
      </div>
    </nav>
    {call_link(PHONE, 'header-phone')}
    {book_link(ctx, 'Book', 'btn btn-small header-book')}
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-word" data-open="Menu" data-close="Close">Menu</span><span class="menu-icon" aria-hidden="true"><i></i><i></i></span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="footer-brand">
      <a class="plaque plaque-foot" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home" data-metal>{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
      <p>Staten Island, New York<br>Serving homes across the area</p>
    </div>
    <nav class="footer-col" aria-label="Explore"><h2 class="label" data-metal>Explore</h2><ul>{explore}</ul></nav>
    <nav class="footer-col" aria-label="Services"><h2 class="label" data-metal>Services</h2><ul>{services}</ul></nav>
    <div class="footer-col footer-touch"><h2 class="label" data-metal>Get in touch</h2><ul>
      <li>{call_link(PHONE, 'footer-phone')}</li>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul>
      <p class="footer-hours"><span class="label">{esc(hours[0])}</span> <span>{hours_line(hours[1])}</span></p>
    </div>
  </div>
  <div class="wrap footer-base" data-metal>
    <p><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span class="footer-tag">Cleaning - Repairs - Installations</span>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ blocks every inner page is built from
def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', it=None):
    """Top of an inner page: breadcrumb, the page's h1 (its italic word is metal), the intro, and a framed photo
    where the live page has one. `extra` is ready HTML placed above the h1 (an area's label, for example)."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    title = mix(h1, it).replace('<em>', '<em class="metal" data-metal>')
    pic = frame(ctx, photo, 'page-photo', lazy=False) if photo else ''
    return f'''<section class="page-header{' has-photo' if photo else ''}">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap page-header-grid">
    <div class="page-header-copy">
      {crumbs(ctx, trail)}
      {extra}
      <h1 class="page-title" data-rise>{title}</h1>
      {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {act}
    </div>
    {pic}
  </div>
</section>'''


def section(title, body, sid='', lead='', cls='', kicker='', it=None):
    """A section: optional label (`kicker`, plain text), the h2, an optional lead (ready HTML) and the body."""
    return f'''<section class="sec{' ' + cls if cls else ''}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <header class="sec-head">
      {label(kicker) if kicker else ''}
      <h2 class="sec-title" data-rise>{mix(title, it)}</h2>
      {'<p class="lead">%s</p>' % lead if lead else ''}
    </header>
    <div class="sec-body">{body}</div>
  </div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid='', it=None, kicker=''):
    """The closing statement of a page: the line itself, the phone number in metal figures, Book and WhatsApp.
    On the booking page the button is the demo-safe one (data-demo-book). `first` replaces the Book button."""
    b = demo_button(btn) if demo_book else book_link(ctx, btn)
    return f'''<section class="closing"{' id="%s"' % sid if sid else ''}>
  <div class="pool pool-closing" aria-hidden="true"></div>
  <div class="wrap">
    {'<p class="label" data-metal><span>%s</span></p>' % hours_line(kicker) if kicker else ''}
    <h2 class="closing-title" data-rise>{mix(h2, it)}</h2>
    {'<p class="lead">%s</p>' % esc(p) if p else ''}
    <div class="closing-row" data-metal>
      <a class="closing-phone" href="{TEL}"><span class="label">Call</span> <span class="metal" data-metal>{PHONE}</span></a>
      <p class="actions">{first or b} <a class="more" href="{WA}" target="_blank" rel="noopener" data-metal><span>Chat on WhatsApp</span>{ARROW}</a></p>
    </div>
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s data-metal><summary><span class="faq-q">%s</span><span class="faq-mark" aria-hidden="true"></span></summary>'
                   '<div class="answer">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True):
    """The 18 real jobs as a row of plates: before and after side by side, never swapped. Touch swipes it (scroll-snap),
    the mouse drags it with inertia, the keyboard uses the arrows; script.js adds the counter and the progress line."""
    alt, n, plates = d['ba_alt'], len(d['ba']), []
    for i, pair in enumerate(d['ba']):
        no = '%02d' % (i + 1)
        b_alt = alt['before'] if i == 0 else 'Before: job %s' % no
        a_alt = alt['after'] if i == 0 else 'After: job %s' % no
        lz = lazy or i > 1
        plates.append(f'''<li class="plate" data-metal>
      <figure>
        <div class="plate-pair">
          <div class="plate-half">{ctx.img({'src': pair + '-before.webp', 'alt': b_alt}, '', lz, 'draggable="false"')}<span class="tag">Before</span></div>
          <div class="plate-half">{ctx.img({'src': pair + '-after.webp', 'alt': a_alt}, '', lz, 'draggable="false"')}<span class="tag tag-after">After</span></div>
        </div>
        <figcaption><span class="plate-no">Job <i>{no}</i></span></figcaption>
      </figure>
    </li>''')
    return f'''<div class="plates" data-plates>
  <div class="plates-track" tabindex="0" role="region" aria-label="Before and after photos of {n} jobs">
    <ul class="plates-list">
    {''.join(plates)}
    </ul>
  </div>
  <div class="plates-bar wrap">
    <p class="plates-count" aria-live="polite"><span class="plates-now" data-plates-now>01</span><span class="plates-total">/ {n}</span></p>
    <div class="plates-progress" aria-hidden="true" data-metal><span></span></div>
    <div class="round-nav">
      <button class="round" type="button" data-plates-prev aria-label="Previous job" data-metal>{ARROW}</button>
      <button class="round" type="button" data-plates-next aria-label="Next job" data-metal>{ARROW}</button>
    </div>
  </div>
</div>'''


def _review(r, cls='review'):
    n = len(r['text'])
    size = ' is-long' if n > 250 else (' is-short' if n < 150 else '')
    return ('<figure class="%s%s"><blockquote><p>%s</p></blockquote><figcaption><b>%s</b><span class="review-meta">%s · Google</span>%s</figcaption></figure>'
            % (cls, size, esc(r['text']), esc(reviewer(r)), esc(r['when']), stars()))


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page), all visible: quotes between rules."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="review-list">%s</div>' % ''.join(_review(r) for r in items)


def review_stage(rev, limit=None):
    """One large quote at a time under the copper quotation mark, with controls. It is a scroll-snap row,
    so it can be swiped, and without JavaScript every review is still there to scroll through."""
    items = rev['items'][:limit] if limit else rev['items']
    n = len(items)
    return f'''<div class="quotes" data-quotes>
  <span class="quote-mark metal" data-metal aria-hidden="true">“</span>
  <div class="quotes-track" tabindex="0" role="region" aria-label="Customer reviews">
    {''.join(_review(r, 'quote') for r in items)}
  </div>
  <div class="quotes-bar" data-metal>
    <p class="quotes-count" aria-live="polite"><span data-quotes-now>01</span> / {n:02d}</p>
    <div class="round-nav">
      <button class="round" type="button" data-quotes-prev aria-label="Previous review" data-metal>{ARROW}</button>
      <button class="round" type="button" data-quotes-next aria-label="Next review" data-metal>{ARROW}</button>
    </div>
  </div>
</div>'''


def stat_list(stats, cls=''):
    """stats: (value, label) pairs. All are real figures from the live site."""
    return '<dl class="figures%s">%s</dl>' % (' ' + cls if cls else '', ''.join(
        '<div class="figure" data-metal><dt>%s</dt><dd>%s</dd></div>' % (esc(lab), re.sub(r'\+$', '<span class="plus">+</span>', esc(value))) for value, lab in stats))


def check_list(ctx, items, cls=''):
    return '<ul class="checks%s">%s</ul>' % (' ' + cls if cls else '', ''.join('<li>%s</li>' % ctx.rich(i) for i in items))


def step_list(items):
    """A real sequence, so it is numbered: large italic numerals in metal."""
    return '<ol class="steps">%s</ol>' % ''.join(
        '<li class="step" data-metal><span class="step-no metal" data-metal aria-hidden="true">%d</span><h3>%s</h3><p>%s</p></li>' % (i + 1, esc(s['h']), esc(s['p']))
        for i, s in enumerate(items))


def card_grid(ctx, items, eager=0):
    """Framed photo, title and one line: services, areas, articles. No boxes."""
    if not items:
        return ''
    w, h = ctx.sizes.get(items[0]['img']['src'], (3, 4))
    return '<div class="cards%s">%s</div>' % (' cards-wide' if w > h else '', ''.join(
        '<a class="card" href="%s"><span class="frame%s" data-metal>%s</span><strong class="card-title">%s</strong><span class="card-desc">%s</span></a>' % (
            ctx.url(c['href']), ' frame-wide' if w > h else '', ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']))
        for i, c in enumerate(items)))


def index_list(ctx, items, numbered=True, thumbs=True, eager=0):
    """The index: N° / title / one line / arrow, between thin rules. items: {href, title, desc?, img?}."""
    rows = []
    for i, c in enumerate(items):
        no = '<span class="index-no">N°&nbsp;%d</span>' % (i + 1) if numbered else ''
        desc = '<span class="index-desc">%s</span>' % esc(c['desc']) if c.get('desc') else ''
        thumb = '<span class="index-thumb"><span class="frame" data-metal>%s</span></span>' % ctx.img(c['img'], lazy=i >= eager) if thumbs and c.get('img') else ''
        rows.append('<li><a class="index-row%s" href="%s" data-metal data-i="%d">%s<div class="index-main"><h3 class="index-title">%s</h3>%s</div>%s%s</a></li>' % (
            '' if numbered else ' no-number', ctx.url(c['href']), i, no, esc(c['title']), desc, thumb, ARROW))
    return '<%s class="index">%s</%s>' % ('ol' if numbered else 'ul', ''.join(rows), 'ol' if numbered else 'ul')


def area_groups(ctx, groups, skip='', leads=True):
    """The twelve service areas as two refined lists (New York, New Jersey)."""
    out = ''
    for g in groups:
        links = ''.join('<li><a href="%s" data-metal><span>%s</span>%s</a></li>' % (ctx.url(c['href']), esc(c['title']), ARROW)
                        for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        p = '<p>%s</p>' % esc(g['p']) if leads and g.get('p') else ''
        out += '<div class="area-group"><h3><em>%s</em></h3>%s<ul class="area-list">%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), p, links)
    return '<div class="area-groups">%s</div>' % out


# ------------------------------------------------------------------ the homepage
def _hero_title(h1):
    """The h1 on three set lines, one word in italic metal. The words are the live h1, untouched."""
    w = h1.split()
    if w == ['Expert', 'Dryer', 'Vent', 'Cleaning', '&', 'Repair']:
        lines = ['Expert Dryer', 'Vent <em class="metal" data-metal>Cleaning</em>', '<i class="amp">&amp;</i> Repair']
    else:
        k = max(1, len(w) // 2)
        lines = [esc(' '.join(w[:k])), '<em class="metal" data-metal>%s</em>' % esc(' '.join(w[k:]))]
    return ' '.join('<span class="ln"><span class="ln-in">%s</span></span>' % l for l in lines)


def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    rows = si['rows']

    # hero: the label line is made of the site's own trust line ("Serving NY & NJ Since 2020")
    m = re.match(r'Serving (.+?) (Since \d{4})$', h['trust'][0])
    where = ['Staten Island'] + ([m.group(1), m.group(2)] if m else [])
    insp = next((r for r in rows if r['href'].endswith('/inspection/')), rows[0])
    insp_no = rows.index(insp) + 1
    hero = f'''<section class="hero">
  <div class="pool pool-hero" aria-hidden="true"></div>
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="label hero-label" data-metal data-fade>{''.join('<span>%s</span>' % esc(x) for x in where)}</p>
      <h1 class="hero-title">{_hero_title(h['h1'])}</h1>
      <div class="hero-sub">
        <p class="lead" data-fade>{esc(h['sub'])}</p>
        <p class="actions" data-fade>{book_link(ctx, 'Book Now', 'btn', 'data-magnetic')} {call_link(cls='btn btn-quiet hero-call')}</p>
      </div>
    </div>
    <figure class="hero-figure">
      <div class="frame" data-metal data-mask>{ctx.img(insp['img'], lazy=False)}</div>
      <figcaption class="frame-cap" data-fade><a href="{ctx.url(insp['href'])}"><span class="cap-no">N°&nbsp;{insp_no}</span><span>{esc(insp['title'])}</span></a></figcaption>
      {seal(bk['rating'], bk['reviews']['score'])}
    </figure>
  </div>
  <ul class="trust wrap" data-metal data-fade>{''.join('<li>%s</li>' % esc(t) for t in h['trust'])}</ul>
</section>'''

    # services: the index, and beside it one tall frame that changes photo as rows are hovered or focused
    stage = ''.join(ctx.img({'src': r['img']['src'], 'alt': ''}, 'is-on' if i == 0 else '', True, 'data-i="%d"' % i) for i, r in enumerate(rows))
    services = f'''<section class="sec services" id="services">
  <div class="wrap">
    <header class="sec-head sec-head-split">
      <div>{label('%d services' % len(rows))}
      <h2 class="sec-title" data-rise>{mix('What We Do', 'We Do')}</h2></div>
      <p class="lead">{esc(si['sub'])}</p>
    </header>
    <div class="index-wrap" data-index>
      {index_list(ctx, rows)}
      <div class="index-stage" aria-hidden="true">
        <div class="frame" data-metal>{stage}</div>
        <p class="frame-cap"><span class="cap-no" data-index-no>N°&nbsp;1</span><span data-index-title>{esc(rows[0]['title'])}</span></p>
      </div>
    </div>
    <p class="sec-foot">{more_link(ctx, '/services/', 'View All Services')}</p>
  </div>
</section>'''

    # proof: the plates
    work = f'''<section class="sec sec-surface work" id="work">
  <div class="wrap">
    <header class="sec-head sec-head-split">
      <div>{label('%d jobs' % len(d['ba']))}
      <h2 class="sec-title" data-rise>{mix('Before and After', 'and')}</h2></div>
      <p class="sec-aside">{more_link(ctx, '/gallery/', 'See more photos')}</p>
    </header>
  </div>
  {before_after(ctx, d)}
</section>'''

    # process
    pr = cl['process']
    process = f'''<section class="sec process" id="process">
  <div class="wrap">
    <header class="sec-head sec-head-split">
      <div>{label('%d steps' % len(pr['steps']))}
      <h2 class="sec-title" data-rise>{mix(pr['h2'])}</h2></div>
      <p class="lead">{esc(pr['p'])}</p>
    </header>
    {step_list(pr['steps'])}
  </div>
</section>'''

    # about: the statement, the van, the real figures
    st = ab['story'][1]
    cut = st.find('. ')
    statement = '%s <span class="roman">%s</span>' % (ctx.rich(st[:cut + 1]), ctx.rich(st[cut + 2:])) if cut > 0 else ctx.rich(st)
    about = f'''<section class="sec about" id="about">
  <div class="pool pool-about" aria-hidden="true"></div>
  <div class="wrap">
    {label(ab['h1'], 'h2')}
    <p class="statement" data-rise>{statement}</p>
    <div class="about-grid">
      {frame(ctx, ab['img'], 'about-photo', cap='<span>%s.</span> <span>%s</span>' % (esc(ab['card']['h3']), esc(ab['card']['p'])))}
      <div class="about-side">
        <p class="lead">{esc(ab['sub'])}</p>
        {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
      </div>
    </div>
    <div class="way">
      <h3 class="way-title">{mix(ab['way']['h2'])}</h3>
      {check_list(ctx, ab['way']['list'])}
      <p class="way-more">{more_link(ctx, '/about/', ab['h1'])}</p>
    </div>
  </div>
</section>'''

    # reviews: one large quote at a time
    reviews = f'''<section class="sec sec-surface reviews" id="reviews">
  <div class="pool pool-reviews" aria-hidden="true"></div>
  <div class="wrap reviews-grid">
    <header class="sec-head reviews-head">
      {label('%s %s' % (rv['stats'][1][0], rv['stats'][1][1]))}
      <h2 class="sec-title" data-rise>{mix('Customer Reviews')}</h2>
      <p class="lead">{esc(bk['reviews']['p'])}</p>
      <p class="rating"><span class="rating-num">{esc(rv['stats'][0][0])}</span><span class="rating-side">{stars()}<span class="label">{esc(rv['stats'][0][1])}</span></span></p>
      <p class="reviews-more">{more_link(ctx, '/reviews/', 'Read All Reviews')}</p>
    </header>
    {review_stage(bk['reviews'], 6)}
  </div>
</section>'''

    # areas: two refined lists, each area once
    n_areas = sum(len(g['cards']) for g in ai['groups'])
    areas = f'''<section class="sec areas" id="areas">
  <div class="wrap">
    <header class="sec-head sec-head-split">
      <div>{label('%d areas' % n_areas)}
      <h2 class="sec-title" data-rise>{mix(ai['h1'])}</h2></div>
      <p class="lead">{esc(ai['sub'])}</p>
    </header>
    {area_groups(ctx, ai['groups'])}
  </div>
</section>'''

    # the three homepage questions
    faq = f'''<section class="sec faq-sec" id="faq">
  <div class="wrap faq-grid">
    <header class="sec-head">
      {label('%d questions' % len(h['faq']))}
      <h2 class="sec-title" data-rise>{mix('Frequently Asked Questions')}</h2>
      <p class="lead">Common questions about dryer vent maintenance.</p>
      <p class="faq-more">{more_link(ctx, '/faq/', 'View All FAQs')}</p>
    </header>
    {faq_list(ctx, h['faq'], 'home-faq')}
  </div>
</section>'''

    hours = ab['details']['rows'][0]
    close = cta(ctx, ab['cta']['h2'], sid='book', it='and the vent is handled.', kicker=hours[1])
    return layout(ctx, d, h['meta'], hero + services + work + process + about + reviews + areas + faq + close, '/')


# ------------------------------------------------------------------ inner pages (composed on the shared blocks)
def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="sec sec-tight"><div class="wrap">{card_grid(ctx, si['rows'], eager=3)}</div></section>
<section class="sec sec-surface work">
  <div class="wrap"><header class="sec-head">{label('%d jobs' % len(d['ba']))}<h2 class="sec-title" data-rise>{mix('Before and After', 'and')}</h2></header></div>
  {before_after(ctx, d)}
</section>
{cta(ctx, d['about']['cta']['h2'], it='and the vent is handled.')}'''
    return layout(ctx, d, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], '<div class="prose-block">%s</div>' % why, cls='sec-split')}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), cls='process', kicker='%d steps' % len(s['process']['steps']))}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]) + '<p class="sec-foot">%s</p>' % more_link(ctx, '/services/', 'View All Services'), cls='sec-surface')}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, d, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p']), kicker='%d areas' % len(g['cards'])) for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'], it='and the vent is handled.')
    return layout(ctx, d, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones">%s</dl>' % ''.join('<div data-metal><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = label(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']), cls='sec-split')}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), cls='sec-surface sec-split')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']), cls='sec-split')}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug'], leads=False), cls='areas')}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now', it='and the vent is handled.')}'''
    return layout(ctx, d, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
<section class="sec sec-tight"><div class="wrap">{card_grid(ctx, ax['cards'], eager=3)}</div></section>
{cta(ctx, d['about']['cta']['h2'], it='and the vent is handled.')}'''
    return layout(ctx, d, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}], a['box'] = h3, p, btn,
    a['related'] = [{href, title}], a['final'] = h2, p. Long reading is set on paper (bone page, espresso text)."""
    parts, first_img = [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append('<figure class="prose-figure"><div class="frame frame-wide" data-metal>%s</div></figure>' % ctx.img(b['img'], lazy=not first_img))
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
    related = ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(r['href']), esc(r['title']), ARROW) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False, it='') + f'''
<div class="paper">
  <div class="wrap article-layout">
    <article class="prose">{''.join(parts)}</article>
    <aside class="article-aside">
      <div class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
      {'<nav class="aside-nav" aria-label="Keep reading"><h2 class="label">Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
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
    rows = '<dl class="details">%s</dl>' % ''.join('<div data-metal><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="sec sec-tight"><div class="wrap">{stat_list([(n['value'], n['label']) for n in ab['numbers']], 'figures-row')}</div></section>
<section class="sec sec-tight story"><div class="wrap"><div class="prose-block">{story}<p class="callout" data-metal><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), cls='sec-surface sec-split')}
{section(ab['details']['h2'], rows, cls='sec-split', it='')}
{cta(ctx, ab['cta']['h2'], it='and the vent is handled.')}'''
    return layout(ctx, d, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="sec sec-tight"><div class="wrap faq-page">{faq_list(ctx, f['items'], 'faq')}</div></section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first=link_button(ctx.url('/contact/'), 'Contact Us'))}'''
    return layout(ctx, d, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s"><span class="frame" data-metal>%s</span><span class="shot-cap">%s</span></button>' % (
        esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="sec sec-tight"><div class="wrap"><div class="gallery">{figs}</div></div></section>
<section class="sec sec-surface work">
  <div class="wrap"><header class="sec-head">{label('%d jobs' % len(d['ba']))}<h2 class="sec-title" data-rise>{mix('Before and After', 'and')}</h2></header></div>
  {before_after(ctx, d)}
</section>
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="btn btn-small" data-metal><span class="btn-label">Close</span></button></form></dialog>
{cta(ctx, d['about']['cta']['h2'], it='and the vent is handled.')}'''
    return layout(ctx, d, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = link_button(r['rate']['href'], r['rate']['btn'], external=True)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="sec sec-tight"><div class="wrap">{stat_list(r['stats'], 'figures-row')}</div></section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), cls='sec-surface')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), cls='sec-split')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, d, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band = ''.join('<li>%s</li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    title = mix(b['h1']).replace('<em>', '<em class="metal" data-metal>')
    body = f'''<section class="page-header">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap page-header-grid">
    <div class="page-header-copy">
      {crumbs(ctx, [('', 'Book Online')])}
      <h1 class="page-title" data-rise>{title}</h1>
      <p class="lead">{esc(b['promise'])}</p>
      <p class="actions">{demo_button(b['btn'])} {call_link()} <a class="more" href="{esc(b['wa'])}" target="_blank" rel="noopener" data-metal><span>Chat on WhatsApp</span>{ARROW}</a></p>
      <p class="note">{esc(b['note'])}</p>
      <p class="note rating-line">{stars()} {esc(b['rating'])}</p>
      <ul class="trust trust-stack" data-metal>{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
    </div>
  </div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), cls='process', kicker='%d steps' % len(b['steps']['items']))}
<section class="sec sec-surface work">
  <div class="wrap"><header class="sec-head">{label('%d jobs' % len(d['ba']))}<h2 class="sec-title" data-rise>{mix('Before and After', 'and')}</h2></header></div>
  {before_after(ctx, d)}
</section>
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), cls='sec-split')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="band"><p class="label">Proudly serving</p><ul class="trust">%s</ul></div>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')), cls='sec-surface')}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), cls='sec-split')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, d, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div data-metal><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="sec sec-tight">
  <div class="wrap contact">
    <div>
      <h2 class="sec-title sec-title-small">{mix(c['form_h2'])}</h2><p class="lead">{esc(c['form_note'])}</p>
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
        <div class="field field-wide"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="5"></textarea></div>
        <button class="btn" type="submit" data-metal><span class="btn-label">{esc(c['submit'])}</span>{ARROW}</button>
      </form>
    </div>
    <div><h2 class="sec-title sec-title-small">{mix('Other Ways to Reach Us', 'Reach Us')}</h2><dl class="ways">{ways}</dl></div>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, d, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), cls='process', kicker='%d steps' % len(t['next']['steps']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), cls='sec-surface sec-split')}
{cta(ctx, t['help']['h'], t['help']['p'], first=link_button(TEL, 'Call ' + PHONE))}'''
    return layout(ctx, d, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = index_list(ctx, n['popular']['links'], numbered=False, thumbs=False)
    title = mix(n['h1']).replace('<em>', '<em class="metal" data-metal>')
    body = f'''<section class="page-header">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap page-header-grid">
    <div class="page-header-copy">
      {label('Error 404')}
      <h1 class="page-title" data-rise>{title}</h1>
      <p class="lead">{esc(n['sub'])}</p>
      <p class="actions">{link_button(ctx.url('/'), 'Back to Home')} {more_link(ctx, '/services/', 'View Services')}</p>
    </div>
  </div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']), cls='sec-split')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, d, n['meta'], body)
