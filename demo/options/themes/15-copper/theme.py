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
def keep_mark(text):
    """The live texts sometimes write "Bomb ?": the mark must not start a line."""
    return re.sub(r' (?=[?!])', '\u00a0', text)


def mix(text, it=None):
    """A headline that mixes roman and italic. `it` is the phrase to set in italic; by default it is the last word.
    Pass it='' for no italic at all. The text itself is never changed (only a lone "?" is kept on its line)."""
    text = keep_mark(text)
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
    page = f'''<!DOCTYPE html>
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
    # While the light moves there is a new frame all the time, and a photo that is decoded "async" can then wait
    # for its turn for seconds in an empty frame. Left to the browser's default it is painted with the next frame.
    return page.replace(' decoding="async"', '')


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


# The browser asks for lazy photos up to 2,500px ahead, so arriving at the homepage already fetched five jobs. This holds
# the addresses back until script.js (see 7) wants a plate. Without scripts the photos are plain lazy images.
HOLD_PLATES = '''<script>document.currentScript.parentNode.querySelectorAll('img[loading="lazy"]').forEach(function (i) { i.setAttribute('data-src', i.getAttribute('src')); i.removeAttribute('src'); });</script>'''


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
  {HOLD_PLATES}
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


# ------------------------------------------------------------------ pieces of the inner pages
def lead_in(ctx, text):
    """'<strong>Fire Prevention:</strong> Lint is ...' -> ('Fire Prevention', ':', 'Lint is ...'). None when there is no lead-in."""
    m = re.match(r'\s*<strong>(.*?)(:?)\s*</strong>\s*(:?)\s*(.*)$', text, re.S)
    return (m.group(1), m.group(2) or m.group(3), ctx.rich(m.group(4))) if m else None


def reason_list(ctx, items):
    """Reasons a visitor can scan: the bold lead-in of each live list item becomes its title."""
    out = ''
    for x in items:
        p = lead_in(ctx, x)
        out += ('<li data-metal><h3>%s<span class="sr">%s</span></h3> <p>%s</p></li>' % p) if p else '<li data-metal><p>%s</p></li>' % ctx.rich(x)
    return '<ul class="reasons">%s</ul>' % out


def station_list(items, cls=''):
    """Three steps as stations on one copper line (the homepage has the large staggered version)."""
    return '<ol class="stations%s" data-metal>%s</ol>' % (' ' + cls if cls else '', ''.join(
        '<li><span class="station-no metal" data-metal aria-hidden="true">%d</span><h3>%s</h3><p>%s</p></li>' % (i + 1, esc(s['h']), esc(s['p']))
        for i, s in enumerate(items)))


def metal_title(h1, it=None, cls='page-title'):
    return '<h1 class="%s" data-rise>%s</h1>' % (cls, mix(h1, it).replace('<em>', '<em class="metal" data-metal>'))


def plates_section(ctx, d):
    return f'''<section class="sec sec-surface work">
  <div class="wrap"><header class="sec-head">{label('%d jobs' % len(d['ba']))}<h2 class="sec-title" data-rise>{mix('Before and After', 'and')}</h2></header></div>
  {before_after(ctx, d)}
</section>'''


def closing_line(ctx, d, btn='Book Now'):
    ab = d['about']
    return cta(ctx, ab['cta']['h2'], btn=btn, it='and the vent is handled.', kicker=ab['details']['rows'][0][1])


# ------------------------------------------------------------------ inner pages
def page_services(ctx, d):
    """Six framed photos hung on two staggered columns, like a workshop's portfolio."""
    si = d['services_index']
    items = ''.join(f'''<li><a class="suite-item" href="{ctx.url(r['href'])}" data-metal>
        <span class="frame" data-metal data-mask>{ctx.img(r['img'], lazy=i > 1)}</span>
        <span class="suite-copy"><span class="index-no">N°&nbsp;{i + 1}</span><strong class="suite-title">{esc(r['title'])}</strong><span class="suite-desc">{esc(r['desc'])}</span>{ARROW}</span>
      </a></li>''' for i, r in enumerate(si['rows']))
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="sec suite-sec"><div class="wrap"><ol class="suite">{items}</ol></div></section>
{closing_line(ctx, d)}'''
    return layout(ctx, d, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One service. The photo stays pinned at the right while the headline and the reasons pass it;
    then the process as stations on one copper line, the service's own call to action, and the other five."""
    rows = d['services_index']['rows']
    k = next(i for i, r in enumerate(rows) if r['href'].endswith('/%s/' % s['slug']))
    others = ''.join(f'''<li><a href="{ctx.url(r['href'])}" data-metal><span class="frame" data-metal>{ctx.img(dict(r['img'], alt=''))}</span><span class="five-copy"><span class="index-no">N°&nbsp;{i + 1}</span><strong>{esc(r['title'])}</strong></span></a></li>'''
                     for i, r in enumerate(rows) if i != k)
    body = f'''<section class="svc">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap svc-grid">
    <div class="svc-copy">
      {crumbs(ctx, [('/services/', 'Services'), ('', rows[k]['title'])])}
      {metal_title(s['h1'])}
      <p class="lead">{esc(s['sub'])}</p>
      <p class="actions">{book_link(ctx, 'Book Now')} {call_link()}</p>
    </div>
    <div class="svc-photo">{frame(ctx, s['why']['img'], lazy=False, cap='<span class="cap-no">N°&nbsp;%d</span><span>%s</span>' % (k + 1, esc(rows[k]['title'])))}</div>
    <div class="svc-why">
      <h2 class="sec-title" data-rise>{mix(s['why']['h2'])}</h2>
      {''.join('<p class="svc-why-p">%s</p>' % ctx.rich(p) for p in s['why']['p'])}
      {reason_list(ctx, s['why']['list'])}
    </div>
  </div>
</section>
<section class="sec sec-surface">
  <div class="wrap">
    <header class="sec-head sec-head-split">
      <div>{label('%d steps' % len(s['process']['steps']))}<h2 class="sec-title" data-rise>{mix(s['process']['h2'])}</h2></div>
      <p class="lead">{esc(s['process']['p'])}</p>
    </header>
    {station_list(s['process']['steps'])}
  </div>
</section>
<section class="sec five-sec">
  <div class="wrap">
    <header class="five-head"><h2 class="sec-title sec-title-small">{mix(d['services_index']['h1'])}</h2>{more_link(ctx, '/services/', 'View All Services')}</header>
    <ul class="five">{others}</ul>
  </div>
</section>
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, d, s['meta'], body, '/services/')


def page_areas(ctx, d):
    """Two plates of an atlas: per state one large view, two beside it, three below; New Jersey mirrors New York."""
    ai = d['areas_index']
    groups = ''
    for g_i, g in enumerate(ai['groups']):
        cards = ''.join(f'''<li><a class="view" href="{ctx.url(c['href'])}" data-metal><span class="frame frame-wide" data-metal data-mask>{ctx.img(c['img'], lazy=bool(g_i or i > 1))}</span><span class="view-copy"><strong>{esc(c['title'])}</strong><span>{esc(c['desc'])}</span></span></a></li>'''
                        for i, c in enumerate(g['cards']))
        groups += f'''<section class="sec atlas-sec{' sec-surface' if g_i else ''}">
  <div class="wrap">
    <header class="sec-head sec-head-split">
      <div>{label('%d areas' % len(g['cards']))}<h2 class="sec-title" data-rise>{mix(g['h2'], g['h2'].replace(' Service Zones', ''))}</h2></div>
      <p class="lead">{esc(g['p'])}</p>
    </header>
    <ul class="atlas{' is-mirrored' if g_i else ''}">{cards}</ul>
  </div>
</section>'''
    body = f'''<section class="page-header">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap">{crumbs(ctx, [('', 'Service Areas')])}
    <div class="area-top-grid"><div>{metal_title(ai['h1'], cls='page-title atlas-title')}</div>
      <div class="area-top-side"><p class="lead">{esc(ai['sub'])}</p><p class="actions">{book_link(ctx)} {call_link()}</p></div></div>
  </div>
</section>''' + groups + closing_line(ctx, d)
    return layout(ctx, d, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One area: a panorama, then the places served set like a gazetteer (large names between copper lozenges),
    then the local reasons beside the map plate, then the other eleven areas as plain links."""
    cards = [c for g in d['areas_index']['groups'] for c in g['cards']]
    me = next((c for c in cards if c['href'].endswith('/%s/' % a['slug'])), None)
    m = re.search(r' in (.+?)(, N[YJ])?$', a['h1'])
    zones = ''.join('<section class="zone" data-metal><h3 class="label" data-metal>%s</h3><ul>%s</ul></section>' % (
        esc(z['name']), ''.join('<li>%s</li>' % esc(p) for p in z['places'])) for z in a['serve']['zones'])
    others = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(c['href']), esc(c['title'])) for c in cards if c is not me)
    body = f'''<section class="page-header area-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap">
    {crumbs(ctx, [('/areas/', 'Service Areas'), ('', me['title'] if me else a['h1'])])}
    <div class="area-top-grid">
      <div>{label(a['label']) if a['label'] else ''}{metal_title(a['h1'], m.group(1) if m else None)}</div>
      <div class="area-top-side"><p class="lead">{esc(a['sub'])}</p><p class="actions">{book_link(ctx, a['btn'] or 'Book Now')} {call_link()}</p></div>
    </div>
    {frame(ctx, {'src': a['photo'], 'alt': me['img']['alt'] if me else ''}, 'panorama', lazy=False)}
  </div>
</section>
<section class="sec gazetteer">
  <div class="wrap">
    <header class="sec-head"><h2 class="sec-title" data-rise>{mix(a['serve']['h2'], '')}</h2><p>{esc(a['serve']['p'])}</p></header>
    <div class="zones-large">{zones}</div>
  </div>
</section>
<section class="sec sec-surface local">
  <div class="wrap local-grid">
    <div class="local-why">
      <h2 class="sec-title" data-rise>{mix(a['why']['h3'])}</h2>
      {check_list(ctx, a['why']['list'])}
      <p class="actions">{book_link(ctx, a['why']['btn'] or 'Book Now')}</p>
    </div>
    <div class="local-map">
      {ctx.embed(a['map']['src'], 'Map of the coverage area')}
      <h2 class="map-title">{mix(a['map']['h2'], 'Coverage Area')}</h2><p>{esc(a['map']['p'])}</p>
    </div>
  </div>
</section>
<section class="sec elsewhere">
  <div class="wrap"><h2 class="sec-title sec-title-small">{mix(d['areas_index']['h1'])}</h2><ul>{others}</ul></div>
</section>
{closing_line(ctx, d, a['btn'] or 'Book Now')}'''
    return layout(ctx, d, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    """The library: one lead article, three more beside each other, then the rest on paper in folios:
    a large opening article and five smaller entries, the sides changing from folio to folio."""
    ax = d['articles_index']
    c = ax['cards']

    def big(x, cls, eager=False, mask=True):
        return f'''<a class="{cls}" href="{ctx.url(x['href'])}" data-metal><span class="frame frame-wide" data-metal{' data-mask' if mask else ''}>{ctx.img(x['img'], lazy=not eager)}</span><span class="entry-copy"><strong>{esc(x['title'])}</strong><span>{esc(x['desc'])}</span></span></a>'''
    folios = ''
    for k in range(4, len(c), 6):
        rows = ''.join(f'''<li><a class="entry" href="{ctx.url(x['href'])}"><span class="entry-thumb">{ctx.img(x['img'])}</span><span class="entry-copy"><strong>{esc(x['title'])}</strong><span>{esc(x['desc'])}</span></span></a></li>''' for x in c[k + 1:k + 6])
        folios += '<div class="folio">%s<ul>%s</ul></div>' % (big(c[k], 'folio-lead'), rows)
    body = f'''<section class="page-header library-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap">
    {crumbs(ctx, [('', 'Articles')])}
    <div class="library-head">{metal_title(ax['h1'], 'Articles & Tips')}<p class="lead">{esc(ax['sub'])}</p></div>
    {big(c[0], 'lead-article', True)}
    <div class="second-row">{''.join(big(x, 'second') for x in c[1:4])}</div>
  </div>
</section>
<div class="paper library"><div class="wrap">{folios}</div></div>
{closing_line(ctx, d)}'''
    return layout(ctx, d, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles, set on paper. The first picture lies across the edge between the dark header and the page;
    the headings are the list at the left, which follows the reader; a copper line under the header shows the progress."""
    blocks = list(a['blocks'])
    first = next((b for b in blocks if b['t'] == 'img'), None)
    if first:
        blocks.remove(first)

    def figure(b, cls, lazy=True):
        return '<figure class="%s"><div class="frame frame-wide" data-metal%s>%s</div><figcaption>%s</figcaption></figure>' % (
            cls, '' if lazy else ' data-mask', ctx.img(b['img'], lazy=lazy), esc(b['img']['alt']))
    parts, toc = [], []
    for b in blocks:
        t = b['t']
        if t == 'img':
            parts.append(figure(b, 'prose-figure'))
        elif t == 'h2':
            toc.append((len(toc) + 1, plain(b['html'])))
            parts.append('<h2 id="part-%d">%s</h2>' % (len(toc), ctx.rich(b['html'])))
        elif t in ('ul', 'ol'):
            parts.append('<%s>%s</%s>' % (t, ''.join('<li>%s</li>' % ctx.rich(i) for i in b['items']), t))
        else:
            tag = {'quote': 'blockquote'}.get(t, t)
            parts.append('<%s>%s</%s>' % (tag, ctx.rich(b['html']), tag))
    box = a['box'] or {'h3': 'Book Now', 'p': '', 'btn': 'Book Now'}
    by = {c['href']: c for c in d['articles_index']['cards']}
    related = ''.join(f'''<li><a class="entry" href="{ctx.url(r['href'])}">{'<span class="entry-thumb">%s</span>' % ctx.img(dict(by[r['href']]['img'], alt='')) if r['href'] in by else ''}<span class="entry-copy"><strong>{esc(r['title'])}</strong></span></a></li>''' for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    contents = ''.join('<li><a href="#part-%d">%s</a></li>' % (n, t) for n, t in toc)
    body = f'''<section class="page-header art-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap art-grid">
    <div class="art-head">
      {crumbs(ctx, [('/articles/', 'Articles')])}
      <h1 class="page-title art-title" data-rise>{esc(keep_mark(a['h1']))}</h1>
      <p class="lead">{esc(a['lead'])}</p>
    </div>
  </div>
</section>
<div class="paper reading" data-reading>
  <div class="wrap art-grid">
    {figure(first, 'art-figure', False) if first else ''}
    <nav class="contents" aria-label="In this article"><p class="label" data-metal>In this article</p><ol>{contents}</ol></nav>
    <article class="prose">{''.join(parts)}
      <aside class="aside-box" data-metal><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></aside>
    </article>
    {'<nav class="keep-reading" aria-label="Keep reading"><h2 class="label" data-metal>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
  </div>
</div>
{cta(ctx, fin['h2'], fin['p'])}'''
    return layout(ctx, d, a['meta'], body, '/articles/')


def page_about(ctx, d):
    """The van first, large; then the business in its own words: an opening statement, three columns of text,
    the way of working, and the details as an engraved trade card."""
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return hours_line(v) if ' · ' in v else esc(v)
    rows = ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    body = f'''<section class="page-header about-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap">
    {crumbs(ctx, [('', 'About')])}
    <div class="area-top-grid">{metal_title(ab['h1'], cls='page-title atlas-title')}<div class="area-top-side"><p class="lead">{esc(ab['sub'])}</p><p class="actions">{book_link(ctx)} {call_link()}</p></div></div>
    <div class="van">{frame(ctx, ab['img'], lazy=False)}
      <p class="van-card bone"><strong>{esc(ab['card']['h3'])}</strong> <span>{esc(ab['card']['p'])}</span></p></div>
    {stat_list([(n['value'], n['label']) for n in ab['numbers']], 'figures-row')}
  </div>
</section>
<section class="sec story"><div class="wrap">
  <p class="statement">{ctx.rich(ab['story'][0])}</p>
  <div class="story-columns">{''.join('<p data-metal>%s</p>' % ctx.rich(p) for p in ab['story'][1:-1])}</div>
</div></section>
<section class="sec sec-surface trade"><div class="wrap trade-grid">
  <div class="trade-way"><h2 class="sec-title" data-rise>{mix(ab['way']['h2'])}</h2>{check_list(ctx, ab['way']['list'])}<p class="actions">{book_link(ctx)}</p></div>
  <div class="trade-card bone"><h2>{esc(ab['details']['h2'])}</h2><dl>{rows}</dl></div>
</div></section>
{cta(ctx, ab['cta']['h2'], it='and the vent is handled.')}'''
    return layout(ctx, d, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    """Eleven questions. The large numeral at the left follows the question that is open."""
    f = d['faq']
    n = len(f['items'])
    body = f'''<section class="page-header faq-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap">{crumbs(ctx, [('', 'FAQ')])}
    <div class="faq-page" data-faq>
      <div class="faq-side">
        {metal_title(f['h1'], cls='page-title faq-title')}
        <p class="lead">{esc(f['sub'])}</p>
        <p class="faq-dial" aria-hidden="true"><span class="metal" data-metal data-faq-now>1</span><span class="faq-of">/ {n}</span></p>
      </div>
      {faq_list(ctx, f['items'], 'faq')}
    </div>
  </div>
</section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first=link_button(ctx.url('/contact/'), 'Contact Us'))}'''
    return layout(ctx, d, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos in four hangings of eleven: one large, four beside it, six narrow ones that show the whole
    phone photo. The large ones carry their caption; every one opens in the <dialog> with its caption, by click, touch or keyboard."""
    g = d['gallery']
    figs = ''.join('<li><button type="button" class="shot" aria-label="Open photo: %s"><span class="frame" data-metal>%s</span>%s</button></li>' % (
        esc(f['cap']), ctx.img(f['img'], lazy=i > 4), '' if i % 11 else '<span class="shot-cap" aria-hidden="true">%s</span>' % esc(f['cap'])) for i, f in enumerate(g['figs']))
    first = g['figs'][0]['img']
    body = f'''<section class="page-header gallery-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap">{crumbs(ctx, [('', 'Gallery')])}
    <div class="gallery-head">{metal_title(g['h1'])}<div><p class="lead">{esc(g['sub'])}</p>{label('%d photos' % len(g['figs']))}</div></div>
    <ul class="gallery">{figs}</ul>
  </div>
</section>
{plates_section(ctx, d)}
<dialog class="lightbox" aria-label="Photo">
  <div class="lightbox-stage"><img src="{ctx.pic(first['src'])}" alt="" width="{first['w']}" height="{first['h']}"></div>
  <div class="lightbox-bar">
    <p class="lightbox-count"><span data-shot-now>01</span> / {len(g['figs'])}</p>
    <p class="lightbox-cap" aria-live="polite"></p>
    <div class="round-nav"><button class="round" type="button" data-shot-prev aria-label="Previous photo" data-metal>{ARROW}</button><button class="round" type="button" data-shot-next aria-label="Next photo" data-metal>{ARROW}</button></div>
    <form method="dialog"><button class="btn btn-small" data-metal><span class="btn-label">Close</span></button></form>
  </div>
</dialog>
{closing_line(ctx, d)}'''
    return layout(ctx, d, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    """The score as one large metal figure, one short review set as a headline, the other nine as a wall of quotes."""
    r, bk = d['reviews'], d['booking']
    items = bk['reviews']['items']
    lead = min((x for x in items if len(x['text']) >= 120), key=lambda x: len(x['text']))
    rest = [x for x in items if x is not lead]
    score, others = r['stats'][0], r['stats'][1:]
    rate = link_button(r['rate']['href'], r['rate']['btn'], 'btn btn-wrap', external=True)
    body = f'''<section class="page-header reviews-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap">{crumbs(ctx, [('', 'Reviews')])}
    <div class="score-grid">
      <div>{metal_title(r['h1'], '')}<p class="lead">{esc(r['sub'])}</p><p class="actions">{book_link(ctx)} {call_link()}</p></div>
      <p class="score"><span class="score-num metal" data-metal>{esc(score[0])}</span> {stars()} <span class="label">{esc(score[1])}</span></p>
    </div>
    {stat_list(others, 'figures-row')}
  </div>
</section>
<section class="sec sec-surface">
  <div class="wrap">
    <header class="wall-head"><h2 class="sec-title sec-title-small">{mix(bk['reviews']['h2'])}</h2><p class="lead">{esc(bk['reviews']['p'])}</p></header>
    {_review(lead, 'headline-quote')}
    <div class="wall">{''.join(_review(x) for x in rest)}</div>
  </div>
</section>
<section class="sec live"><div class="wrap live-grid"><h2 class="sec-title" data-rise>{mix(r['h2'], 'Live')}</h2>{ctx.embed(r['iframe'], 'Live Google reviews')}</div></section>
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, d, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The page that converts: the promise at the left, and at the right a bone calling card that holds the button,
    the note, the rating and the three assurances. The main button is <button type="button" data-demo-book>."""
    b = d['booking']
    insp = next((r for r in d['services_index']['rows'] if r['href'].endswith('/inspection/')), d['services_index']['rows'][0])
    band = re.sub(r'<strong>(.*?)</strong>', r'<em>\1</em>', b['band'])
    n_rev = len(b['reviews']['items'])
    body = f'''<section class="page-header book-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap book-grid">
    <div class="book-copy">
      {crumbs(ctx, [('', 'Book Online')])}
      {metal_title(b['h1'])}
      <p class="lead">{esc(b['promise'])}</p>
    </div>
    <div class="calling-card bone" data-metal>
      <p class="card-rating">{stars()} <span>{esc(b['rating'])}</span></p>
      {demo_button(b['btn'], 'btn btn-solid')}
      <p class="note">{esc(b['note'])}</p>
      <p class="card-alt">{call_link()} <a class="more" href="{esc(b['wa'])}" target="_blank" rel="noopener" data-metal><span>Chat on WhatsApp</span>{ARROW}</a></p>
      {check_list(ctx, [esc(x) for x in b['assurances']])}
    </div>
  </div>
</section>
<section class="sec sec-surface">
  <div class="wrap">
    <header class="sec-head sec-head-split"><div>{label('%d steps' % len(b['steps']['items']))}<h2 class="sec-title" data-rise>{mix(b['steps']['h2'])}</h2></div><p class="lead">{esc(b['steps']['p'])}</p></header>
    {station_list(b['steps']['items'])}
  </div>
</section>
<section class="sec included">
  <div class="wrap included-grid">
    {frame(ctx, insp['img'], 'included-photo')}
    <div class="included-copy"><h2 class="sec-title" data-rise>{mix(b['included']['h2'])}</h2><p class="lead">{esc(b['included']['p'])}</p>
      {check_list(ctx, [esc(x) for x in b['included']['items']])}<p class="note">{esc(b['included']['note'])}</p></div>
  </div>
</section>
{plates_section(ctx, d)}
<section class="sec reviews">
  <div class="pool pool-reviews" aria-hidden="true"></div>
  <div class="wrap reviews-grid">
    <header class="sec-head reviews-head"><h2 class="sec-title" data-rise>{mix(b['reviews']['h2'], 'Neighbors Say')}</h2><p class="lead">{esc(b['reviews']['p'])}</p>
      <p class="rating"><span class="rating-num">{esc(b['reviews']['score'])}</span><span class="rating-side">{stars()}<span>{esc(b['reviews']['count'])}</span></span></p>
      <p class="reviews-more">{more_link(ctx, '/reviews/', 'Read all reviews')}</p></header>
    {review_stage(b['reviews'], n_rev)}
  </div>
  <div class="wrap"><p class="band">{band}</p></div>
</section>
<section class="sec faq-sec"><div class="wrap faq-grid">
  <header class="sec-head"><h2 class="sec-title" data-rise>{mix(b['faq']['h2'])}</h2><p class="lead">{esc(b['faq']['p'])}</p></header>
  {faq_list(ctx, b['faq']['items'], 'booking-faq')}
</div></section>
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}
<div class="book-bar" data-book-bar>{demo_button(b['btn'], 'btn btn-solid')}</div>'''
    return layout(ctx, d, b['meta'], body)


def page_contact(ctx, d):
    """The form is a sheet of paper; the other ways to reach the business stand beside it, the phone number first and largest.
    The demo guard stops the form from sending. Every field keeps its label and its id."""
    c = d['contact']
    ways = ''.join('<div data-metal><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    lab = c['labels']

    def field(i, fid, typ, extra):
        return '<div class="field"><label for="%s">%s</label><input id="%s" name="%s" type="%s" %s required></div>' % (fid, esc(lab[i]), fid, fid, typ, extra)
    checks = ''.join('<label><input type="checkbox" id="svc-%s" name="service" value="%s"> <span>%s</span></label>' % (v, v, esc(lab[5 + i])) for i, v in enumerate(('cleaning', 'repair', 'install')))
    body = f'''<section class="page-header contact-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap contact">
    <div class="contact-side">
      {crumbs(ctx, [('', 'Contact')])}
      {metal_title(c['h1'])}
      <h2 class="sr">Other Ways to Reach Us</h2><dl class="ways">{ways}</dl>
    </div>
    <div class="sheet bone">
      <h2>{mix(c['form_h2'])}</h2><p class="sheet-note">{esc(c['form_note'])}</p>
      <form class="form" id="contact-form" novalidate>
        {field(0, 'name', 'text', 'autocomplete="name"')}
        {field(1, 'email', 'email', 'autocomplete="email"')}
        {field(2, 'phone', 'tel', 'autocomplete="tel"')}
        {field(3, 'phone2', 'tel', 'autocomplete="off"')}
        {field(4, 'zip', 'text', 'inputmode="numeric" autocomplete="postal-code"')}
        <fieldset><legend>Which service do you need? (select at least one) *</legend>{checks}</fieldset>
        <div class="field field-wide"><label for="message">{esc(lab[8])}</label><textarea id="message" name="message" rows="4"></textarea></div>
        <button class="btn btn-solid" type="submit" data-metal><span class="btn-label">{esc(c['submit'])}</span>{ARROW}</button>
      </form>
    </div>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'], it='Book directly on our system')}'''
    return layout(ctx, d, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    """A confirmation: the headline and what happens next on one screen, the tips on a note of paper."""
    t = d['thanks']
    body = f'''<section class="page-header thanks-top">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap thanks-grid">
    <div class="thanks-copy">{crumbs(ctx, [('', 'Thank You')])}{metal_title(t['h1'])}<p class="lead">{esc(t['sub'])}</p></div>
    <div class="thanks-next"><h2>{mix(t['next']['h2'])}</h2><p>{esc(t['next']['p'])}</p>{station_list(t['next']['steps'], 'is-vertical')}</div>
  </div>
</section>
<section class="sec sec-surface"><div class="wrap tips-grid">
  <header><h2 class="sec-title" data-rise>{mix(t['tips']['h2'])}</h2><p class="lead">{esc(t['tips']['p'])}</p></header>
  <div class="tips bone">{check_list(ctx, t['tips']['items'])}</div>
</div></section>
{cta(ctx, t['help']['h'], t['help']['p'], first=link_button(TEL, 'Call ' + PHONE))}'''
    return layout(ctx, d, t['meta'], body)


def page_404(ctx, d):
    """4 0 4, where the 0 is a louvered vent cover: shut like the page, until the visitor opens it."""
    n = d['notfound']
    links = ''.join('<li><a href="%s" data-metal><span>%s</span>%s</a></li>' % (ctx.url(x['href']), esc(x['title']), ARROW) for x in n['popular']['links'])
    body = f'''<section class="page-header lost">
  <div class="pool pool-page" aria-hidden="true"></div>
  <div class="wrap">
    <div class="lost-no"><span class="metal" data-metal aria-hidden="true">4</span><button class="vent" type="button" aria-pressed="false" aria-label="Open the vent" data-vent data-metal><span class="vent-in">{'<i></i>' * 6}</span></button><span class="metal" data-metal aria-hidden="true">4</span></div>
    <div class="area-top-grid">
      <h1 class="page-title" data-rise>{mix(n['h1'], 'Wrong Turn')}</h1>
      <div class="area-top-side"><p class="lead">{esc(n['sub'])}</p><p class="actions">{link_button(ctx.url('/'), 'Back to Home')} {more_link(ctx, '/services/', 'View Services')}</p></div>
    </div>
  </div>
</section>
<section class="sec popular"><div class="wrap">
  <header class="sec-head sec-head-split"><h2 class="sec-title" data-rise>{mix(n['popular']['h2'])}</h2><p class="lead">{esc(n['popular']['p'])}</p></header>
  <ul class="area-list">{links}</ul>
</div></section>
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, d, n['meta'], body)
