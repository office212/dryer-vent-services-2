"""05 · HAZARD: the safety label.

Every block of the site is a label, a tag or a sticker (see DESIGN.md). This file holds the templates:
the shell (layout), the shared pieces every page is built from, and one function per page type.

    ctx.url('/services/cleaning/')   link to a page          ctx.img(record_or_name)   <img> with width, height, alt
    ctx.asset('style.css')           a file of this theme     ctx.pic('van.webp')       a photo by name
    ctx.rich(text)                   inline HTML of the site  ctx.shared('guard.js')    a shared file
"""
import re

from kit import *

FONTS = ('https://fonts.googleapis.com/css2?family=Barlow+Semi+Condensed:wght@600&family=Barlow:wght@400;500;600'
         '&family=Big+Shoulders+Display:wght@800;900&display=swap')
THEME_COLOR = '#0c0c0c'
HEAD_EXTRA = "<script>document.documentElement.classList.add('js')</script>\n"
TAGLINE = ['Cleaning', 'Repairs', 'Installations']          # the line on the logo
HERO_PAIR = 'ba15'                                          # the job on the big sticker of the homepage
STRIP_ORDER = ['ba16', 'ba13', 'ba07', 'ba18', 'ba01', 'ba02', 'ba04', 'ba06', 'ba08', 'ba05', 'ba03', 'ba09',
               'ba10', 'ba11', 'ba12', 'ba14', 'ba17', 'ba15']


# ------------------------------------------------------------------ drawn graphics
def _svg(inner, cls, box, sw):
    return ('<svg class="%s" viewBox="0 0 %d %d" fill="none" stroke="currentColor" stroke-width="%s" stroke-linecap="round" '
            'stroke-linejoin="round" aria-hidden="true" focusable="false">%s</svg>') % (cls, box, box, sw, inner)


# Pictograms: 64 grid, stroke 3, round joins, corner radius 3. One family, drawn for this site.
_PICT = {
    # rotary brush on its rod inside a duct
    'brush': '<path d="M5 13h54M5 51h54M5 32h30"/><circle cx="39" cy="32" r="4.5"/>'
             '<path d="M47.5 32h7M46.4 36.3l6 3.5M43.3 39.4l3.5 6M39 40.5v7M34.8 39.4l-3.5 6M31.6 36.3l-6 3.5'
             'M31.6 27.8l-6-3.5M34.8 24.6l-3.5-6M39 23.5v-7M43.3 24.6l3.5-6M46.4 27.8l6-3.5"/>',
    # hose clamp around a duct
    'clamp': '<path d="M40 19.8A19 19 0 1 1 24 19.8"/><rect x="24" y="9" width="16" height="11" rx="3"/>'
             '<path d="M40 14.5h9M49 10v9"/><circle cx="32" cy="37" r="10.5"/>',
    # louvered vent cover
    'hood': '<rect x="8" y="8" width="48" height="48" rx="3"/><rect x="16" y="17" width="32" height="30" rx="3"/>'
            '<path d="M16 27h32M16 37h32M12.2 12.6h.01M51.8 12.6h.01M12.2 51.4h.01M51.8 51.4h.01"/>',
    # airflow gauge
    'gauge': '<circle cx="32" cy="32" r="23"/><path d="M14 32h3.5M32 14v3.5M46.5 32H50M32 32l9-9"/>'
             '<circle cx="32" cy="32" r="2.4" fill="currentColor"/><rect x="25" y="41" width="14" height="7" rx="3"/>',
    # nest with eggs
    'nest': '<path d="M9 35c0 11 9 19 23 19s23-8 23-19M5 35h54"/>'
            '<path d="M15 35a5.5 8 0 0 1 11 0M26.5 35a5.5 9 0 0 1 11 0M38 35a5.5 8 0 0 1 11 0M19 43l8 5M45 43l-8 5M28 41l8 1"/>',
    # cage-style guard
    'cage': '<path d="M12 52V20a3 3 0 0 1 3-3h34a3 3 0 0 1 3 3v32M22 17v35M32 17v35M42 17v35M5 52h54M12 34h40"/>',
    # the three benefits of the intro line
    'flame': '<path d="M32 6c2 9 14 15 14 30a14 14 0 0 1-28 0c0-7 4-11 6-16 2 4 4 5 6 4 3-3 1-11 2-18z"/>'
             '<path d="M32 50a6 6 0 0 1-6-6c0-4 4-6 6-11 2 5 6 7 6 11a6 6 0 0 1-6 6z"/>',
    'bolt': '<path d="M36 6L14 36h15l-4 22 25-32H35z"/>',
    'shirt': '<path d="M23 8L7 18l6 10 7-4v32h24V24l7 4 6-10-16-10c-1 4-4 7-9 7s-8-3-9-7z"/>',
    'question': '<path d="M22 24a10 10 0 1 1 15.5 8.4c-3.3 2.2-5.5 4.1-5.5 8.6M32 51h.01"/>',
}
# Small interface icons: 24 grid, stroke 2.25.
_ICON = {
    'arrow': '<path d="M4 12h15M13 6l6 6-6 6"/>',
    'back': '<path d="M20 12H5M11 6l-6 6 6 6"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'phone': '<path d="M6.5 3.5h3l1.6 4.2-2.1 1.6a12 12 0 0 0 5.7 5.7l1.6-2.1 4.2 1.6v3a2 2 0 0 1-2 2A16 16 0 0 1 4.5 5.5a2 2 0 0 1 2-2z"/>',
    'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3.5 7.5l8.5 6 8.5-6"/>',
    'chat': '<path d="M4 5h16v11h-9l-5 4v-4H4z"/>',
    'corner': '<path d="M4 4h16v9l-7 7H4zM20 13h-7v7"/>',
    'undo': '<path d="M9 5l-5 5 5 5M4 10h10a5.5 5.5 0 0 1 0 11h-3"/>',
    'star': '<path fill="currentColor" stroke="none" d="M12 2.6l2.9 5.9 6.5.9-4.7 4.6 1.1 6.5L12 17.4l-5.8 3.1 1.1-6.5L2.6 9.4l6.5-.9z"/>',
}
SVC_PICT = {'cleaning': 'brush', 'repairs': 'clamp', 'installations': 'hood', 'inspection': 'gauge', 'bird-nest': 'nest', 'bird-guard': 'cage'}


def pict(name, cls='pg'):
    """A pictogram for a yellow square: brush clamp hood gauge nest cage flame bolt shirt question."""
    return _svg(_PICT[name], cls, 64, 3)


def icon(name, cls='ic'):
    """A small interface icon: arrow back check phone mail chat corner undo star."""
    return _svg(_ICON[name], cls, 24, 2.25)


ARROW = icon('arrow', 'ic arrow')
TICK = '<span class="tick-box" aria-hidden="true">%s</span>' % icon('check', 'ic tick')
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (icon('star') * 5)
STAMP = '<span class="stamp"><span>Cleared</span></span>'


# ------------------------------------------------------------------ small pieces
def book_link(ctx, label='Book Now', cls='btn'):
    return '<a class="%s" href="%s"><span>%s</span>%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='btn btn--line'):
    return '<a class="%s" href="%s">%s<span>%s</span></a>' % (cls, TEL, icon('phone'), esc(label))


def wa_link(label='Chat on WhatsApp', cls='btn btn--line'):
    return '<a class="%s" href="%s" target="_blank" rel="noopener">%s<span>%s</span></a>' % (cls, WA, icon('chat'), esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def band(left, right='', cls=''):
    """The black signal band that heads every label. left and right are HTML."""
    return '<div class="band%s"><span class="band-l">%s</span>%s</div>' % (
        ' ' + cls if cls else '', left, '<span class="band-r">%s</span>' % right if right else '')


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % '<span class="crumb-sep" aria-hidden="true"></span>'.join(parts)


def snap(ctx, im, tab='', lazy=True, cls=''):
    """A free-standing photo, framed like a sticker: white margin, keyline, optional caption tab."""
    return '<figure class="snap%s"><span class="snap-frame">%s</span>%s</figure>' % (
        ' ' + cls if cls else '', ctx.img(im, lazy=lazy), '<figcaption class="snap-tab">%s</figcaption>' % tab if tab else '')


def hours_cells(d):
    """The real opening hours as three ruled cells."""
    row = next((r for r in d['about']['details']['rows'] if r[0] == 'Hours'), None)
    if not row:
        return ''
    return '<ul class="hours">%s</ul>' % ''.join('<li><b>%s:</b> %s</li>' % tuple(esc(y.strip()) for y in x.split(':', 1)) for x in row[1].split('·'))


# ------------------------------------------------------------------ the shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, stripe, header with the real logo and navigation, main, footer, phone dock, scripts."""
    nav = ''.join('<li><a href="%s"%s><span>%s</span>%s</a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n, ARROW) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    if ctx.kind == 'booking':
        dock_book = '<button class="dock-book" type="button" data-demo-book><span>Book Online Now</span>%s</button>' % ARROW
    else:
        dock_book = '<a class="dock-book" href="%s"><span>Book Now</span>%s</a>' % (ctx.url('/booking/'), ARROW)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, HEAD_EXTRA)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<div class="stripe stripe--top" aria-hidden="true"></div>
<header class="site-header">
  <div class="header-in">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-word menu-word--open">Menu</span><span class="menu-word menu-word--close">Close</span><span class="menu-bars" aria-hidden="true"><i></i><i></i><i></i></span></button>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul class="nav-list">{nav}</ul>
      <ul class="nav-foot">
        <li><a href="mailto:{MAIL}">{icon('mail')}<span>{MAIL}</span></a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">{icon('chat')}<span>WhatsApp Business</span></a></li>
      </ul>
    </nav>
    <a class="header-phone" href="{TEL}">{icon('phone')}<span>{PHONE}</span></a>
    {book_link(ctx, 'Book Now', 'btn btn--sm header-book')}
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <a class="footer-logo" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
        <p>Staten Island, New York<br>Serving homes across the area</p>
      </div>
      <nav class="footer-col" aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
      <nav class="footer-col" aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
      <div class="footer-col"><h2>Get in touch</h2><ul>
        <li><a href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
    </div>
    <p class="footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
      <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
  <div class="stripe" aria-hidden="true"></div>
</footer>
<div class="dock">
  {dock_book}
  <a class="dock-call" href="{TEL}">{icon('phone')}<span>Call</span></a>
</div>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', note=''):
    """Top of every inner page, built as a label: breadcrumb in the signal band, the h1 on a yellow field, the intro line,
    the actions, and a photo cell where the live page has a photo. `extra` is HTML shown above the h1, `note` sits right in the band."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn, 'btn btn--black'), call_link()) if actions else ''
    pic = '<figure class="ph-photo">%s</figure>' % ctx.img(photo, lazy=False) if photo else ''
    return f'''<section class="page-header{' has-photo' if photo else ''}">
  <div class="wrap">
    <div class="ph-label">
      {band(crumbs(ctx, trail), note)}
      <div class="ph-field">
        {extra}
        <h1>{esc(h1)}</h1>
        {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
        {act}
      </div>
      {pic}
    </div>
  </div>
</section>'''


def sec_head(title, lead='', side=''):
    """Section head: big h2 left, lead and link right, a rule under both. lead and side are HTML."""
    right = ('<p class="lead">%s</p>' % lead if lead else '') + side
    return '<header class="sec-head"><h2>%s</h2>%s</header>' % (esc(title), '<div class="sec-side">%s</div>' % right if right else '')


def section(title, body, sid='', lead='', cls='', side='', bleed=''):
    """A section on the page ground. `bleed` is HTML placed after the wrap, edge to edge (the evidence strip)."""
    return f'''<section class="section{' ' + cls if cls else ''}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    {sec_head(title, lead, side) if title else ''}
    {body}
  </div>
  {bleed}
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid='', hours=''):
    """The black closing band: h2, the phone number across the full width, the actions. `hours` takes hours_cells(d).
    On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="btn" type="button" data-demo-book><span>%s</span>%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn)
    return f'''<section class="closing"{' id="%s"' % sid if sid else ''}>
  <div class="stripe" aria-hidden="true"></div>
  <div class="wrap">
    <div class="closing-top">
      <div class="closing-say">
        <h2>{esc(h2)}</h2>
        {'<p class="lead">%s</p>' % esc(p) if p else ''}
      </div>
      <p class="actions">{first or b} {wa_link(cls='btn btn--ghost')}</p>
    </div>
    <a class="closing-phone" href="{TEL}"><span class="closing-word">Call</span> <span class="closing-num">{PHONE}</span></a>
    {hours}
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span class="faq-mark" aria-hidden="true"></span><span class="faq-q">%s</span></summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def peel(ctx, pair, alt, job=0, total=0, lazy=True, cls='', defer=False):
    """One real job as a peel sticker: the BEFORE sticker lies on the AFTER print. script.js folds .peel-top back along
    the pointer. Without JavaScript the two photos sit side by side. `defer` keeps the after photo from loading until
    the sticker is touched (used in the strip)."""
    b = ctx.img({'src': pair + '-before.webp', 'alt': alt['before']}, 'peel-photo', lazy)
    a = ctx.img({'src': pair + '-after.webp', 'alt': alt['after']}, 'peel-photo', lazy)
    count = '<span class="peel-job">Job %d of %d</span>' % (job, total) if job else ''
    return f'''<figure class="peel{' ' + cls if cls else ''}" data-peel{' data-defer' if defer else ''}>
  <div class="peel-stage">
    <div class="peel-top"><div class="peel-frame"><span class="peel-tab peel-tab--before">Before</span>{b}</div></div>
    <div class="peel-under"><div class="peel-frame"><span class="peel-tab peel-tab--after">After</span>{a}{STAMP}</div></div>
    <button class="peel-corner" type="button" aria-pressed="false" aria-label="Peel off the before sticker">{icon('undo')}</button>
  </div>
  <figcaption class="peel-cap">{count}<span class="peel-hint" role="status">{icon('corner')}<span>Peel the corner</span></span></figcaption>
</figure>'''


def job_alt(d, pair):
    """Alt texts for a job. The live site describes its first pair; the other jobs get a plain, true label."""
    n, total = d['ba'].index(pair) + 1, len(d['ba'])
    if pair in (d['ba'][0], HERO_PAIR):
        return d['ba_alt']
    return {'before': 'Before photo, job %d of %d' % (n, total), 'after': 'After photo, job %d of %d' % (n, total)}


def before_after(ctx, d, lazy=True, skip=''):
    """The evidence strip: the real before/after jobs as a sideways row of peel stickers. Place it edge to edge
    (section(..., bleed=...)) or inside a wrap. `skip` leaves one pair out (the homepage shows that one in the hero)."""
    order = [p for p in STRIP_ORDER if p in d['ba']] + [p for p in d['ba'] if p not in STRIP_ORDER]
    order = [p for p in order if p != skip]
    total = len(d['ba'])
    items = ''.join('<li>%s</li>' % peel(ctx, p, job_alt(d, p), d['ba'].index(p) + 1, total, lazy, 'peel--s', defer=True) for p in order)
    return f'''<div class="evidence" data-strip>
  <ul class="evidence-track" aria-label="Before and after photos of real jobs">{items}</ul>
  <div class="evidence-nav wrap">
    <button class="sq" type="button" data-strip-prev aria-label="Previous jobs">{icon('back')}</button>
    <button class="sq" type="button" data-strip-next aria-label="Next jobs">{ARROW}</button>
    <span class="evidence-note">{len(order)} jobs</span>
  </div>
</div>'''


def review_tag(r):
    return f'''<figure class="tag tag--review"><span class="tag-hole" aria-hidden="true"></span>
  {STARS}
  <blockquote>{esc(r['text'])}</blockquote>
  <figcaption><b>{esc(reviewer(r))}</b><span class="tag-meta"><span>{esc(r['when'])}</span><span>Google</span></span></figcaption>
</figure>'''


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page) as paper tags."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="tags">%s</div>' % ''.join(review_tag(r) for r in items)


def stat_list(stats, cls=''):
    """Heavy numerals on a yellow strip. stats: (value, label) pairs, all real figures from the live site."""
    return '<dl class="figures%s">%s</dl>' % (' ' + cls if cls else '', ''.join(
        '<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats))


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (TICK, ctx.rich(i)) for i in items)


def step_list(items):
    """A numbered sequence as ruled rows with heavy numerals."""
    return '<ol class="steps">%s</ol>' % ''.join(
        '<li><span class="step-n" aria-hidden="true">%d</span><div><h3>%s</h3><p>%s</p></div></li>' % (i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def process_tag(ctx, steps, foot=''):
    """The hanging inspection tag: the steps as check rows that tick themselves while the visitor scrolls, a stamp at the end."""
    rows = ''.join(f'''<li class="tick-row">{TICK}
      <div><h3><span class="tick-n">{i + 1}</span>{esc(s['h'])}</h3><p>{esc(s['p'])}</p></div></li>''' for i, s in enumerate(steps))
    n = len(steps)
    return f'''<div class="hang">
  <span class="hang-string" aria-hidden="true"></span>
  <div class="tag tag--inspect" data-ticks>
    <span class="tag-hole" aria-hidden="true"></span>
    {band('<b>Inspection tag</b>', '<span class="tick-count" data-of="%d">Checked %d of %d</span>' % (n, n, n))}
    <ol class="tick-list">{rows}</ol>
    <div class="tag-foot">{STAMP}{foot}</div>
  </div>
</div>'''


def service_labels(ctx, rows):
    """The services as safety labels: the band carries the title, a yellow pictogram square, the text panel."""
    out = []
    for r in rows:
        slug = r['href'].strip('/').split('/')[-1]
        out.append(f'''<a class="svc" href="{ctx.url(r['href'])}">
  <div class="band"><h3>{esc(r['title'])}</h3>{ARROW}</div>
  <div class="svc-body"><div class="pict">{pict(SVC_PICT.get(slug, 'hood'))}</div><p class="svc-desc">{esc(r['desc'])}</p></div>
</a>''')
    return '<div class="svc-grid">%s</div>' % ''.join(out)


def card_grid(ctx, items, eager=0):
    """Photo labels with title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card" href="%s"><span class="card-photo">%s</span><span class="card-body"><strong>%s</strong><span>%s</span></span><span class="card-go" aria-hidden="true">%s</span></a>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']), ARROW)
        for i, c in enumerate(items))


def area_groups(ctx, groups, skip=''):
    """The twelve service areas as two shipping labels (New York, New Jersey)."""
    out = ''
    for g in groups:
        state = g['h2'].replace(' Service Zones', '')
        code = ''.join(w[0] for w in state.split())
        rows = ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(c['href']), esc(c['title']), ARROW)
                       for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += f'''<article class="ship">
  {band('<b>From</b> Staten Island, New York', 'Service Zones')}
  <header class="ship-head">
    <div><span class="ship-to">To</span><h3>{esc(state)}</h3><p>{esc(g['p'])}</p></div>
    <span class="ship-code" aria-hidden="true">{esc(code)}</span>
  </header>
  <ul class="ship-rows">{rows}</ul>
</article>'''
    return '<div class="ship-grid">%s</div>' % out


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    # the h1 breaks into three lines on wide screens and four on a phone (the <br>s carry no text)
    w = h['h1'].split()
    brk = {0: 'br-p', 1: 'br-d', 2: 'br-p', 3: 'br-d br-p'} if len(w) == 6 else {}
    h1 = ' '.join(esc(x) + ('<br class="%s">' % brk[i] if i in brk else '') for i, x in enumerate(w))
    tagline = ''.join('<span>%s</span>' % t for t in TAGLINE)
    trust = ''.join('<li>%s<span>%s</span></li>' % (TICK, esc(t)) for t in h['trust'])
    total = len(d['ba'])
    hero = f'''<section class="hero">
  <div class="wrap">
    <div class="hero-label">
      {band('<span class="tagline">%s</span>' % tagline, cls='hero-band')}
      <div class="hero-head"><h1>{h1}</h1></div>
      <div class="hero-proof">
        {peel(ctx, HERO_PAIR, job_alt(d, HERO_PAIR), d['ba'].index(HERO_PAIR) + 1, total, lazy=False, cls='peel--hero')}
      </div>
      <div class="hero-say">
        <div class="hero-panel">
          <div class="hero-picts" aria-hidden="true"><span class="pict">{pict('flame')}</span><span class="pict">{pict('bolt')}</span><span class="pict">{pict('shirt')}</span></div>
          <p class="hero-sub">{esc(h['sub'])}</p>
          <p class="actions">{book_link(ctx)} {call_link()}</p>
        </div>
      </div>
      <ul class="hero-trust">{trust}</ul>
    </div>
  </div>
</section>'''

    services = section('What We Do', service_labels(ctx, si['rows']), 'services', esc(si['sub']),
                       side=more_link(ctx, '/services/', 'View All Services'))

    work = section('Before and After', '', 'work', 'Peel a sticker to see the difference.', 'section--black',
                   side=more_link(ctx, '/gallery/', 'See more photos'), bleed=before_after(ctx, d))

    insp = si['rows'][3]
    process = f'''<section class="section process" id="process">
  <div class="wrap process-grid">
    <div class="process-intro">
      <h2>{esc(cl['process']['h2'])}</h2>
      <p class="lead">{esc(cl['process']['p'])}</p>
      <a class="process-photo" href="{ctx.url(insp['href'])}">{snap(ctx, insp['img'], '<span>%s</span>%s' % (esc(insp['title']), ARROW))}</a>
    </div>
    {process_tag(ctx, cl['process']['steps'], book_link(ctx))}
  </div>
</section>'''

    about = f'''<section class="section about" id="about">
  <div class="wrap">
    <div class="notice">
      {band('<b>Notice</b>', esc(ab['card']['h3']))}
      <div class="notice-grid">
        <figure class="notice-photo">{ctx.img(ab['img'])}<figcaption>{esc(ab['card']['p'])}</figcaption></figure>
        <div class="notice-text">
          <h2>{esc(ab['h1'])}</h2>
          <p class="lead">{esc(ab['sub'])}</p>
          <p>{ctx.rich(ab['story'][1])}</p>
          <h3 class="signal">{esc(ab['way']['h2'])}</h3>
          {check_list(ctx, ab['way']['list'])}
          {more_link(ctx, '/about/', 'About Dryer Vent Services')}
        </div>
      </div>
      {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
    </div>
  </div>
</section>'''

    items = bk['reviews']['items']
    picked = [items[i] for i in (0, 3, 5) if i < len(items)]
    score = f'''<div class="tag tag--score"><span class="tag-hole" aria-hidden="true"></span>
  <dl>{''.join('<div><dd>%s</dd><dt>%s</dt></div>' % (esc(v), esc(l)) for v, l in rv['stats'][:2])}</dl>
  {STARS}
  {more_link(ctx, '/reviews/', 'Read All Reviews')}
</div>'''
    hung = ''.join('<div class="hang"><span class="hang-string" aria-hidden="true"></span>%s</div>' % t for t in [score] + [review_tag(r) for r in picked])
    reviews = section('Customer Reviews', '<div class="tag-rail">%s</div>' % hung, 'reviews', esc(bk['reviews']['p']), 'reviews')

    areas = section(ai['h1'], area_groups(ctx, ai['groups']), 'areas', esc(ai['sub']))

    faq = f'''<section class="section faq-sec" id="faq">
  <div class="wrap">
    <div class="faq-label">
      {band('<b>Read before use</b>', '%d questions' % len(h['faq']))}
      <div class="faq-grid">
        <div class="faq-intro">
          <span class="pict" aria-hidden="true">{pict('question')}</span>
          <h2>Frequently Asked Questions</h2>
          <p class="lead">Common questions about dryer vent maintenance.</p>
          {more_link(ctx, '/faq/', 'View All FAQs')}
        </div>
        {faq_list(ctx, h['faq'], 'home-faq')}
      </div>
    </div>
  </div>
</section>'''

    body = hero + services + work + process + about + reviews + areas + faq + cta(ctx, ab['cta']['h2'], sid='book', hours=hours_cells(d))
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section"><div class="wrap">{card_grid(ctx, si['rows'], eager=3)}</div></section>
{section('Before and After', '', '', 'Peel a sticker to see the difference.', 'section--black', bleed=before_after(ctx, d))}
{cta(ctx, d['about']['cta']['h2'], hours=hours_cells(d))}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = '<div class="prose">%s</div>' % ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why)}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']))}
{section(d['services_index']['h1'], service_labels(ctx, others[:3]), '', '', side=more_link(ctx, '/services/', 'View All Services'))}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now', hours=hours_cells(d))}'''
    return layout(ctx, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p'])) for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'], hours=hours_cells(d))
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="signal">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']))}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'))}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']))}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']))}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now', hours=hours_cells(d))}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
<section class="section"><div class="wrap">{card_grid(ctx, ax['cards'], eager=3)}</div></section>
{cta(ctx, d['about']['cta']['h2'], hours=hours_cells(d))}'''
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
    related = ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(r['href']), esc(r['title']), ARROW) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False) + f'''
<div class="wrap article-layout">
  <article class="prose bulletin">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box">{band('<b>Notice</b>')}<div class="aside-in"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div></div>
    {'<nav class="aside-nav" aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
  </aside>
</div>
{cta(ctx, fin['h2'], fin['p'], hours=hours_cells(d))}'''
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
<section class="section section--tight"><div class="wrap">{stat_list([(n['value'], n['label']) for n in ab['numbers']], 'figures--solo')}</div></section>
<section class="section story"><div class="wrap"><div class="prose">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx))}
{section(ab['details']['h2'], rows)}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="section"><div class="wrap"><div class="faq-label">{band('<b>Read before use</b>', '%d questions' % len(f['items']))}{faq_list(ctx, f['items'], 'faq')}</div></div></section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="btn" href="%s"><span>Contact Us</span>%s</a>' % (ctx.url('/contact/'), ARROW), hours=hours_cells(d))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="section"><div class="wrap"><div class="gallery">{figs}</div></div></section>
{section('Before and After', '', '', 'Peel a sticker to see the difference.', 'section--black', bleed=before_after(ctx, d))}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="btn btn--sm">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'], hours=hours_cells(d))}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="btn" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="section section--tight"><div class="wrap">{stat_list(r['stats'], 'figures--solo')}</div></section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band_places = ''.join('<li>%s</li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header">
  <div class="wrap">
    <div class="ph-label">
      {band(crumbs(ctx, [('', 'Book Online')]))}
      <div class="ph-field">
        <h1>{esc(b['h1'])}</h1>
        <p class="lead">{esc(b['promise'])}</p>
        <p class="actions"><button class="btn btn--black" type="button" data-demo-book><span>{esc(b['btn'])}</span>{ARROW}</button> {call_link()} {wa_link()}</p>
        <p class="note">{esc(b['note'])}</p>
        <p class="note">{STARS} {esc(b['rating'])}</p>
        <ul class="trust">{''.join('<li>%s<span>%s</span></li>' % (TICK, esc(x)) for x in b['assurances'])}</ul>
      </div>
    </div>
  </div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', '', '', 'Peel a sticker to see the difference.', 'section--black', bleed=before_after(ctx, d))}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']))}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="serving"><p>Proudly serving</p><ul class="trust">%s</ul></div>' % band_places, '', '%s %s.' % (esc(b['reviews']['score']), esc(b['reviews']['count'])), side=more_link(ctx, '/reviews/', 'Read all reviews'))}
{section(b['faq']['h2'], '<div class="faq-label">%s</div>' % faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']))}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True, hours=hours_cells(d))}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="section contact">
  <div class="wrap contact-grid">
    <div class="form-label">
      {band('<b>%s</b>' % esc(c['form_h2']), esc(c['form_note']))}
      <h2 class="sr-only">{esc(c['form_h2'])}</h2>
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
        <button class="btn" type="submit"><span>{esc(c['submit'])}</span>{ARROW}</button>
      </form>
    </div>
    <div class="ways-col"><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'], hours=hours_cells(d))}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']))}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="btn" href="%s">%s<span>Call %s</span></a>' % (TEL, icon('phone'), PHONE))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="ship-rows link-list">%s</ul>' % ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(l['href']), esc(l['title']), ARROW) for l in n['popular']['links'])
    body = f'''<section class="page-header">
  <div class="wrap">
    <div class="ph-label">
      {band('<b>Error 404</b>')}
      <div class="ph-field">
        <h1>{esc(n['h1'])}</h1>
        <p class="lead">{esc(n['sub'])}</p>
        <p class="actions"><a class="btn btn--black" href="{ctx.url('/')}"><span>Back to Home</span>{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
      </div>
    </div>
  </div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now', hours=hours_cells(d))}'''
    return layout(ctx, n['meta'], body)
