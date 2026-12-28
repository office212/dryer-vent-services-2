"""19 · TICKET: the job ticket.

The site is a tradesman's paperwork lying on a desk: job ticket, work orders in triplicate, photo prints, a three-part form,
a typed letter, comment cards, a route sheet, a notes pad and a booking slip. DESIGN.md describes the system.

How it works
    build.py calls one function per page type:  page_home(ctx, d) ... page_404(ctx, d)
    d    the content of the live site (see CONTENT.md). Photos are short names in ../img/.
    ctx  ctx.url('/services/cleaning/')  ctx.asset('style.css')  ctx.pic('van.webp')  ctx.img(record)  ctx.rich(text)
"""
from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Kalam&family=Spline+Sans+Mono:wght@400;500;600&family=Zilla+Slab:wght@500;600;700&display=swap'
THEME_COLOR = '#e4d9c2'
STATE = {'d': None}       # the content, remembered for the shell (see the wrapper at the bottom of this file)

# ------------------------------------------------------------------ drawn pieces (all SVG, all ours)
ARROW = '<svg class="arrow" viewBox="0 0 30 16" width="30" height="16" aria-hidden="true"><path d="M1.5 8.7c7-1.6 15.4-1.3 25-.8M20.2 2.2c2.6 1.7 4.8 3.5 7.3 5.6-2.7 1.6-4.9 3.5-6.9 6"/></svg>'
TICK = '<svg class="tick" viewBox="0 0 40 40" aria-hidden="true"><path pathLength="1" d="M6.5 20.5c3.6 3 6.4 7.4 9.2 13.2C20.6 21.5 27.8 10.6 37.5 2.8"/></svg>'
RING = '<svg class="ring" viewBox="0 0 200 100" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M58 14C100 1 192 6 191 47c-1 41-78 50-128 46C22 90 5 71 9 47 13 23 49 9 86 8"/></svg>'
SCRIBBLE = '<svg class="scribble" viewBox="0 0 200 12" preserveAspectRatio="none" aria-hidden="true"><path pathLength="1" d="M2 6.5c31-3.6 64-3.9 99-2.2 34 1.7 65 1.2 97-1.8"/></svg>'
CLIP = '<svg class="clip" viewBox="0 0 32 80" width="32" height="80" aria-hidden="true"><path class="clip-wire" d="M27 20v42a11 11 0 0 1-22 0V15a8 8 0 0 1 16 0v43a5 5 0 0 1-10 0V24"/><path class="clip-shine" d="M27 20v42a11 11 0 0 1-22 0V15a8 8 0 0 1 16 0v43a5 5 0 0 1-10 0V24"/></svg>'
SCISSORS = '<svg class="scissors" viewBox="0 0 34 24" width="34" height="24" aria-hidden="true"><circle cx="6" cy="6" r="4"/><circle cx="6" cy="18" r="4"/><path d="M9.6 8.2 32 19.5M9.6 15.8 32 4.5"/></svg>'
CROSS = '<svg class="cross" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M5 5.5c4.6 4.2 9 8.6 14 13.5M19.5 5c-5 4.4-9.8 9-14.5 14"/></svg>'
_STAR = 'M10 .8l2.8 6 6.6.8-4.9 4.5 1.3 6.5L10 15.4l-5.8 3.2 1.3-6.5L.6 7.6l6.6-.8z'
STARS = ('<svg class="stars" viewBox="0 0 108 20" width="108" height="20" role="img" aria-label="5 out of 5 stars">%s</svg>'
         % ''.join('<path transform="translate(%d 0)" d="%s"/>' % (i * 22, _STAR) for i in range(5)))


def stamp(text, tone='red', cls='', decorative=True):
    """A rubber stamp. Real words only. `decorative` stamps repeat something the page already says in text."""
    a, _, b = text.partition(' ')
    inner = '<span>%s</span>%s' % (esc(a), ' <span>%s</span>' % esc(b) if b else '')
    return '<span class="stamp stamp--%s%s"%s>%s</span>' % (tone, ' ' + cls if cls else '', ' aria-hidden="true"' if decorative else '', inner)


def tickbox(cls=''):
    """A printed box with a hand-drawn tick in it (the tick is drawn when it scrolls into view)."""
    return '<span class="cb-box cb-box--done%s" aria-hidden="true">%s</span>' % (' ' + cls if cls else '', TICK)


def checkbox(slug, name, text='', cls='', aria=''):
    """One box of the ticket: every input[data-svc] with the same slug shares one state (script.js)."""
    return ('<label class="cb%s"><input type="checkbox" data-svc="%s" data-name="%s"%s><span class="cb-box">%s</span><span class="cb-text">%s</span></label>'
            % (' ' + cls if cls else '', esc(slug), esc(name), ' aria-label="%s"' % esc(aria) if aria else '', TICK, esc(text or name)))


def svc_slug(row):
    return row['href'].strip('/').split('/')[-1]


def hours(d):
    """The real opening hours, as their three parts."""
    try:
        row = [r for r in d['about']['details']['rows'] if r[0] == 'Hours'][0][1]
    except (KeyError, IndexError, TypeError):
        return []
    return [p.strip() for p in row.split('·')]


# ------------------------------------------------------------------ the shell
def layout(ctx, meta, body, current=''):
    """The whole document: letterhead with index tabs, the phone menu sheet, main, the folder footer, the pocket strip."""
    booking = ctx.kind == 'booking'
    cur = lambda h: ' aria-current="page"' if h == current else ''
    tabs = ''.join('<a class="tab" href="%s"%s>%s</a>' % (ctx.url(h), cur(h), n) for h, n in NAV)
    menu = ''.join('<li><a href="%s"%s><span class="cb-box" aria-hidden="true">%s</span><span>%s</span></a></li>' % (
        ctx.url(h), cur(h), TICK if h == current else '', n) for h, n in [('/', 'Home')] + NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    hrs = hours(STATE['d'])
    hrs_typed = ''.join('<span>%s</span>' % esc(x) for x in hrs)
    logo = ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)
    js = '<script>document.documentElement.classList.add("js")</script>\n'
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, js)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <nav class="tabs" aria-label="Main">{tabs}<a class="tab tab--book" href="{ctx.url('/booking/')}"{' aria-current="page"' if booking else ''}>Book Online</a></nav>
  <div class="band">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{logo}</a>
    <span class="band-holes" aria-hidden="true"></span>
    <p class="band-tel"><span class="field-label">Telephone</span><a href="{TEL}">{PHONE}</a></p>
    <p class="band-actions">
      <a class="btn btn--line" href="{TEL}" aria-label="Call {PHONE}">Call</a>
      <a class="btn btn--book" href="{ctx.url('/booking/')}"><span>Book</span></a>
      <button class="btn btn--line menu-button" type="button" aria-expanded="false" aria-controls="menu"><span class="menu-lines" aria-hidden="true"></span>Menu</button>
    </p>
  </div>
</header>
<div class="menu" id="menu" role="dialog" aria-modal="true" aria-label="Menu" hidden>
  <div class="menu-sheet">
    <p class="menu-top"><span class="doc-label">Index</span><button class="btn btn--line menu-close" type="button">Close{CROSS}</button></p>
    <nav aria-label="Menu"><ul class="menu-list">{menu}</ul></nav>
    <p class="menu-actions"><a class="btn btn--book" href="{ctx.url('/booking/')}"><span>Book Online</span></a><a class="btn btn--line" href="{TEL}">Call {PHONE}</a></p>
    {'<p class="menu-hours"><span class="field-label">Hours</span><span class="typed">%s</span></p>' % hrs_typed if hrs else ''}
  </div>
</div>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="folder">
    <p class="folder-tab" aria-hidden="true"><span>Dryer Vent Services</span></p>
    <div class="folder-in">
      <div class="folder-brand">
        <a class="tag" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
        <p class="typed">Staten Island, New York<br>Serving homes across the area</p>
      </div>
      <nav class="folder-col" aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
      <nav class="folder-col" aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
      <div class="folder-col"><h2>Get in touch</h2><ul>
        <li><a href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul>
        {'<p class="folder-hours typed">%s</p>' % hrs_typed if hrs else ''}
      </div>
    </div>
    <p class="folder-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span><span>Cleaning - Repairs - Installations</span>
      <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
</footer>
<aside class="pocket" id="pocket" aria-label="Phone number and your ticket" hidden>
  <div class="pocket-strip">
    <a class="pocket-call" href="{TEL}"><span class="field-label">Call</span><b>{PHONE}</b></a>
    <p class="pocket-ticket"><span class="field-label">Your ticket</span><span class="hand" data-ticket-summary></span></p>
    <a class="btn btn--book" href="{ctx.url('/booking/')}"><span>Book</span></a>
    <button class="pocket-close" type="button" aria-label="Put the strip back">{CROSS}</button>
  </div>
</aside>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ pieces used on many pages
DOCS = {'services': 'Work orders', 'service': 'Work order', 'areas': 'Route sheets', 'area': 'Route sheet', 'articles': 'Bulletins',
        'article': 'Bulletin', 'about': 'Letter', 'faq': 'Notes', 'gallery': 'Photos attached', 'reviews': 'Comment cards',
        'booking': 'Order form', 'contact': 'Message form', 'thanks': 'Receipt', 'notfound': 'Ticket'}
SUBJECT = {'service': 'Job', 'area': 'Route', 'services': 'Jobs', 'areas': 'Routes'}


def book_link(ctx, label='Book Now', cls='btn btn--book'):
    return '<a class="%s" href="%s"><span>%s</span></a>' % (cls, ctx.url('/booking/'), esc(label))


def call_link(label='Call ' + PHONE, cls='btn btn--line'):
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, esc(label))


def more_link(ctx, href, label, aria=''):
    return '<a class="more" href="%s"%s><span>%s</span>%s</a>' % (ctx.url(href), ' aria-label="%s"' % esc(aria) if aria else '', esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % '<span class="crumb-sep" aria-hidden="true">/</span>'.join(parts)


def field(label, inner, cls=''):
    """A ruled box with its label in the corner."""
    return '<div class="field%s"><span class="field-label">%s</span>%s</div>' % (' ' + cls if cls else '', esc(label), inner)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', doc='', mark=''):
    """Top of every inner page: the first sheet under the letterhead. Doc strip with crumbs, the h1 in its field, the intro,
    and the page photo attached as a print with a paper clip. `mark` takes a stamp."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    pic = '<figure class="print page-photo">%s%s</figure>' % (CLIP, ctx.img(photo, lazy=False)) if photo else ''
    return f'''<section class="sheet page-header{' has-photo' if photo else ''}">
  <div class="doc-strip"><span class="doc-label">{esc(doc or DOCS.get(ctx.kind, 'Document'))}</span>{crumbs(ctx, trail)}</div>
  <div class="page-head-grid">
    <div class="form page-form">
      <div class="field field--subject"><span class="field-label">{SUBJECT.get(ctx.kind, 'Subject')}</span><h1>{esc(h1)}</h1>{mark}</div>
      {field('Description', '<p class="lead">%s</p>' % esc(sub), 'field--lead') if sub else ''}
      {extra}
      {'<div class="field field--actions">%s</div>' % act if act else ''}
    </div>
    {pic}
  </div>
</section>'''


def section(title, body, sid='', lead='', cls='', doc=''):
    """A document on the desk: one sheet with a heading and a body."""
    return f'''<section class="section sheet {cls}"{' id="%s"' % sid if sid else ''}>
  <header class="section-head">{'<span class="doc-label">%s</span>' % esc(doc) if doc else ''}<h2>{esc(title)}</h2>
  {'<p class="lead">%s</p>' % lead if lead else ''}</header>
  <div class="section-body">{body}</div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing call to action: a booking slip with a cut line. On the booking page the button is the demo-safe one."""
    b = ('<button class="btn btn--book" type="button" data-demo-book><span>%s</span></button>' % esc(btn)) if demo_book else book_link(ctx, btn)
    return f'''<section class="slip"{' id="%s"' % sid if sid else ''}>
  <div class="slip-sheet sheet">
    <span class="slip-cut" aria-hidden="true">{SCISSORS}</span>
    <div class="slip-main">
      <span class="doc-label">Booking slip</span>
      <h2>{esc(h2)}</h2>
      {'<p class="lead">%s</p>' % esc(p) if p else ''}
      <p class="actions">{first or b} <a class="btn btn--line" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
    </div>
    <p class="slip-tel"><a href="{TEL}"><span class="slip-call">Call</span> <b>{PHONE}</b></a></p>
  </div>
</section>'''


def faq_list(ctx, items, name):
    """Questions on a ruled notes pad."""
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span class="q-text">%s</span><span class="q-mark" aria-hidden="true"></span></summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="notes">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True, head=''):
    """Photos attached: the 18 real before/after jobs as two prints in a pile. script.js changes the job and the print in front."""
    first, alt, n = d['ba'][0], d['ba_alt'], len(d['ba'])
    index = ''.join('<li><button type="button" class="job-no" data-job="%d" aria-label="Job %d of %d"%s><span>%02d</span>%s</button></li>' % (
        i, i + 1, n, ' aria-current="true"' if i == 0 else '', i + 1, RING) for i in range(n))
    return f'''<figure class="prints" data-pairs="{','.join(d['ba'])}">
  <div class="prints-pile">
    <button type="button" class="print print--before" data-print="before" aria-label="Before photo. Bring it to the front">
      <span class="print-tab">Before</span>{ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'print-img', lazy)}</button>
    <button type="button" class="print print--after is-front" data-print="after" aria-label="After photo. Bring it to the front">
      <span class="print-tab">After</span>{ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'print-img', lazy)}{stamp('Cleared', 'green', 'print-stamp')}</button>
  </div>
  <figcaption class="prints-panel">
    {head}
    <p class="prints-count"><span class="field-label">On file</span><b data-job-count aria-live="polite">Job 1 of {n}</b></p>
    <ol class="job-index">{index}</ol>
    <p class="prints-nav">
      <button type="button" class="btn btn--line prints-prev" aria-label="Previous job">{ARROW}</button>
      <button type="button" class="btn btn--line prints-next" aria-label="Next job">{ARROW}</button>
      <span class="hand prints-hint">pick a job, or tap the print behind</span>
    </p>
  </figcaption>
</figure>'''


def comment_card(r, cls=''):
    return '''<figure class="comment sheet%s">
  <p class="comment-top"><span class="doc-label doc-label--line">Customer comment card</span>%s</p>
  <div class="comment-body"><span class="field-label">Comments</span><blockquote>%s</blockquote></div>
  <figcaption class="comment-foot">
    <span class="comment-name"><span class="field-label">Name</span><b class="hand">%s</b></span>
    <span class="comment-when"><span class="typed">%s · Google</span></span>
  </figcaption>
</figure>''' % (' ' + cls if cls else '', STARS, esc(r['text']), esc(reviewer(r)), esc(r['when']))


def review_list(rev, limit=None, cls=''):
    """Real Google reviews (the ten on the live booking page) as customer comment cards."""
    items = rev['items'][:limit] if limit else rev['items']
    swipe = ' tabindex="0" role="group" aria-label="Customer comment cards"' if 'comments--pile' in cls else ''   # a strip to swipe on phones
    return '<div class="comments%s"%s>%s</div>' % (' ' + cls if cls else '', swipe, ''.join(comment_card(r) for r in items))


def stat_list(stats):
    """stats: (value, label) pairs, as a row of form fields. All are real figures from the live site."""
    return '<dl class="stats form">%s</dl>' % ''.join(
        '<div class="field"><dt class="field-label">%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    """A list ticked by hand."""
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (tickbox(), ctx.rich(i)) for i in items)


def step_list(items, ticked=False):
    """Steps as a form in parts, divided by perforations."""
    n = len(items)
    return '<ol class="parts">%s</ol>' % ''.join(
        '<li class="part"><p class="part-top"><span class="field-label">Part %d of %d</span>%s</p><span class="part-num" aria-hidden="true">%d</span><h3>%s</h3><p>%s</p></li>' % (
            i + 1, n, tickbox() if ticked else '', i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def card_grid(ctx, items, eager=0):
    """Small sheets with a print, a title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card sheet" href="%s"><span class="print card-print">%s</span><strong>%s</strong><span class="card-desc">%s</span><span class="more" aria-hidden="true">%s</span></a>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']), ARROW)
        for i, c in enumerate(items))


def area_groups(ctx, groups, skip=''):
    """The twelve service areas as a route sheet in two columns."""
    out = ''
    for g in groups:
        rows = ''
        for c in g['cards']:
            if skip and c['href'].endswith('/%s/' % skip):
                continue
            note = '<span class="hand stop-note" aria-hidden="true">home base</span>' if c['href'].endswith('/staten-island/') else ''
            rows += '<li><a class="stop" href="%s"><span class="stop-name">%s%s</span>%s<span class="stop-dots" aria-hidden="true"></span>%s</a></li>' % (
                ctx.url(c['href']), esc(c['title']), SCRIBBLE, note, ARROW)
        out += '<div class="route-col"><h3>%s</h3><p class="typed">%s</p><ul>%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), esc(g['p']), rows)
    return '<div class="route">%s</div>' % out


def work_order(ctx, r, i):
    """One of the six services as a work order: white, yellow or pink copy, photo attached with a paper clip."""
    tone = ['', ' sheet--yellow', ' sheet--pink'][i % 3]
    copy = ['White copy', 'Yellow copy', 'Pink copy'][i % 3]
    url = ctx.url(r['href'])
    return f'''<article class="wo sheet{tone}">
  <a class="wo-photo print" href="{url}" tabindex="-1" aria-hidden="true">{CLIP}{ctx.img(r['img'])}</a>
  <p class="wo-kind"><span class="doc-label">Work order</span></p>
  <div class="wo-job"><span class="field-label">Job</span><h3><a href="{url}">{esc(r['title'])}</a></h3></div>
  <div class="wo-desc"><span class="field-label">Description</span><p>{esc(r['desc'])}</p></div>
  <div class="wo-foot">{checkbox(svc_slug(r), r['title'], 'Add to your ticket', 'cb--small', 'Add %s to your ticket' % r['title'])}{more_link(ctx, r['href'], 'Open work order', 'Open work order: ' + r['title'])}</div>
  <span class="wo-copy" aria-hidden="true">{copy}</span>
</article>'''


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    rows = si['rows']
    star_line = h['trust'][2]                                    # "5-Star Google Rated": this one is the stamp
    band = ''.join('<li>%s</li>' % esc(t) for t in h['trust'] if t != star_line)
    boxes = ''.join(checkbox(svc_slug(r), r['title']) for r in rows)
    rating, count = rv['stats'][0], rv['stats'][1]
    hrs = ''.join('<span>%s</span>' % esc(x) for x in hours(d))
    orders = ''.join(work_order(ctx, r, i) for i, r in enumerate(rows))
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][1:3])
    numbers = stat_list([(n['value'], n['label']) for n in ab['numbers']])
    prints_head = f'''<span class="doc-label">Photos attached</span>
    <h2>Before and After</h2>
    <p class="lead">{len(d['ba'])} real jobs, each photographed twice.</p>'''
    body = f'''<section class="ticket carbons" id="ticket" aria-label="Job ticket">
  <div class="ticket-paper">
    <div class="ticket-main">
      <div class="doc-strip"><span class="doc-label">Job ticket</span><span class="doc-note typed">Staten Island, New York</span></div>
      <div class="form ticket-form">
        <div class="field field--job"><span class="field-label">Job</span><h1>{esc(h['h1'])}</h1></div>
        <div class="field field--desc"><span class="field-label">Description</span><p class="typed">{esc(h['sub'])}</p></div>
        <div class="field field--rating"><span class="field-label">Rating</span>
          <p class="rating"><span class="rating-num">{esc(rating[0])}{RING}</span>
          <span class="rating-side">{STARS}<span class="typed">{esc(rating[1])}<br>{esc(count[0])} {esc(count[1])}</span></span></p>
        </div>
        {stamp(star_line, 'red', 'ticket-stamp', decorative=False)}
        <div class="field field--svc" role="group" aria-labelledby="svc-label">
          <span class="field-label" id="svc-label">Services</span>
          <p class="hand svc-hint" aria-hidden="true">tick what you need{ARROW}</p>
          <div class="cb-grid">{boxes}</div>
        </div>
        <ul class="ticket-band">{band}</ul>
      </div>
    </div>
    <aside class="ticket-stub" aria-labelledby="stub-title">
      <span class="stub-hole" aria-hidden="true"></span>
      <h2 class="stub-title" id="stub-title">Your ticket</h2>
      <div class="stub-list"><span class="field-label">Services wanted</span>
        <ol class="stub-lines" data-ticket-list aria-live="polite"><li class="stub-empty hand">nothing ticked yet</li></ol>
      </div>
      <p class="stub-go">{book_link(ctx, bk['btn'])}<span class="typed">or call <a href="{TEL}">{PHONE}</a></span></p>
      {'<p class="stub-hours"><span class="field-label">Hours</span><span class="typed">%s</span></p>' % hrs if hrs else ''}
    </aside>
    <div class="tear" data-tear>
      <a class="tear-under" href="{TEL}" tabindex="-1" aria-hidden="true"><span class="field-label">Call</span><b>{PHONE}</b><span class="tear-copy">Yellow copy</span></a>
      <a class="tear-top" href="{TEL}" data-tear-top>
        <span class="tear-cut" aria-hidden="true">{SCISSORS}<span class="typed">Tear off</span></span>
        <span class="tear-tel"><span class="field-label">Call</span><b>{PHONE}</b></span>
        <span class="hand tear-note" aria-hidden="true">keep the number: it follows you down the page</span>
      </a>
    </div>
  </div>
</section>

<section class="orders" id="services">
  <header class="desk-head">
    <span class="doc-label">Work orders</span>
    <h2>What We Do</h2>
    <p class="lead">{esc(si['sub'])}</p>
    <p class="desk-more">{more_link(ctx, '/services/', 'View All Services')}</p>
  </header>
  <div class="orders-grid" tabindex="0" role="group" aria-label="The six services">{orders}</div>
</section>

<section class="attached" id="work">
  {before_after(ctx, d, head=prints_head)}
  <p class="attached-more">{more_link(ctx, '/gallery/', 'See more photos')}</p>
</section>

<section class="process sheet" id="process">
  <header class="section-head">
    <span class="doc-label">Form in three parts</span>
    <h2>{esc(cl['process']['h2'])}</h2>
    <p class="lead">{esc(cl['process']['p'])}</p>
  </header>
  {step_list(cl['process']['steps'], ticked=True)}
  {stamp('Cleared', 'green', 'process-stamp')}
</section>

<section class="about" id="about">
  <div class="letter sheet">
    <p class="letterhead">{ctx.img({'src': 'logo-mark.webp', 'alt': ''})}<span class="letterhead-name">Dryer Vent Services</span><span class="typed">Staten Island, New York</span></p>
    <span class="doc-label">Letter</span>
    <h2>{esc(ab['h1'])}</h2>
    <div class="letter-body typed">
      <p>{esc(ab['sub'])}</p>
      {story}
    </div>
    <h3>{esc(ab['way']['h2'])}</h3>
    {check_list(ctx, ab['way']['list'])}
    <p class="letter-more">{more_link(ctx, '/about/', ab['h1'])}</p>
    {stamp('Since 2020', 'red', 'letter-stamp')}
  </div>
  <div class="about-side">
    <figure class="print print--wide van">{CLIP}{ctx.img(ab['img'])}
      <figcaption><b>{esc(ab['card']['h3'])}.</b> {esc(ab['card']['p'])}</figcaption></figure>
    {numbers}
  </div>
</section>

<section class="voices" id="reviews">
  <header class="desk-head">
    <span class="doc-label">Comment cards</span>
    <h2>{esc(bk['reviews']['h2'])}</h2>
    <p class="lead">{esc(bk['reviews']['p'])}</p>
  </header>
  <div class="voices-grid">
    {review_list(bk['reviews'], 3, 'comments--pile')}
    <div class="voices-side">
      <p class="voices-score"><span class="rating-num">{esc(rating[0])}{RING}</span><span class="rating-side">{STARS}<span class="typed">{esc(rating[1])}<br>{esc(count[0])} {esc(count[1])}</span></span></p>
      <p class="voices-more">{more_link(ctx, '/reviews/', 'Read All Reviews')}</p>
    </div>
  </div>
</section>

<section class="areas sheet" id="areas">
  <span class="board-clip" aria-hidden="true"></span>
  <header class="section-head">
    <span class="doc-label">Route sheet</span>
    <h2>{esc(ai['h1'])}</h2>
    <p class="lead">{esc(ai['sub'])}</p>
  </header>
  {area_groups(ctx, ai['groups'])}
</section>

<section class="questions" id="faq">
  <header class="desk-head">
    <span class="doc-label">Notes</span>
    <h2>Frequently Asked Questions</h2>
    <p class="lead">Common questions about dryer vent maintenance.</p>
    <p class="desk-more">{more_link(ctx, '/faq/', 'View All FAQs')}</p>
  </header>
  <div class="pad sheet sheet--yellow">{faq_list(ctx, h['faq'], 'home-faq')}</div>
</section>

{cta(ctx, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section section--bare">{card_grid(ctx, si['rows'], eager=3)}</section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'section--prints', 'Photos attached')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + check_list(ctx, s['why']['list'])
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why, '', '', 'section--text')}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), 'section--parts', 'Form in three parts')}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]) + '<p class="section-more">%s</p>' % more_link(ctx, '/services/', 'View All Services'), '', '', 'section--cards', 'Work orders')}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p']), 'section--cards', 'Route sheets') for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones form">%s</dl>' % ''.join('<div class="field"><dt class="field-label">%s</dt><dd class="typed">%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = field('Filed under', '<p class="label typed">%s</p>' % esc(a['label']), 'field--label') if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']), 'section--text', 'Route sheet')}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', 'section--text')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']), 'section--text')}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']), '', '', 'section--route', 'Route sheet')}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
<section class="section section--bare">{card_grid(ctx, ax['cards'], eager=3)}</section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}], a['box'] = h3, p, btn,
    a['related'] = [{href, title}], a['final'] = h2, p."""
    parts, first_img = [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append('<figure class="print">%s</figure>' % ctx.img(b['img'], lazy=not first_img))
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
  <article class="prose sheet">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box sheet sheet--yellow"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav class="aside-more sheet" aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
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
    rows = '<dl class="details form">%s</dl>' % ''.join('<div class="field"><dt class="field-label">%s</dt><dd class="typed">%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="section section--bare">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</section>
<section class="section sheet section--text story">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', 'section--text')}
{section(ab['details']['h2'], rows, '', '', 'section--text')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="section section--bare section--pad"><div class="pad sheet sheet--yellow">{faq_list(ctx, f['items'], 'faq')}</div></section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="btn btn--book" href="%s"><span>Contact Us</span></a>' % ctx.url('/contact/'))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot print" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="section section--bare"><div class="gallery">{figs}</div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'section--prints', 'Photos attached')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="btn btn--line">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="btn btn--book" href="%s" target="_blank" rel="noopener"><span>%s</span></a>' % (esc(r['rate']['href']), esc(r['rate']['btn']))
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="section section--bare">{stat_list(r['stats'])}</section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), 'section--bare section--comments', 'Comment cards')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), '', '', 'section--text')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="sheet page-header">
  <div class="doc-strip"><span class="doc-label">{DOCS['booking']}</span>{crumbs(ctx, [('', 'Book Online')])}</div>
  <div class="page-head-grid">
    <div class="form page-form">
      <div class="field field--subject"><span class="field-label">Subject</span><h1>{esc(b['h1'])}</h1></div>
      {field('Description', '<p class="lead">%s</p>' % esc(b['promise']), 'field--lead')}
      <div class="field field--ticket" data-ticket-out hidden><span class="field-label">Your ticket</span><ol class="stub-lines" data-ticket-list></ol></div>
      <div class="field field--actions"><p class="actions"><button class="btn btn--book btn--big" type="button" data-demo-book><span>{esc(b['btn'])}</span></button> {call_link()} <a class="btn btn--line" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
        <p class="note">{esc(b['note'])}</p>
        <p class="note note--rating">{STARS} {esc(b['rating'])}</p></div>
      <div class="field field--list"><span class="field-label">On every job</span><ul class="trust">{''.join('<li>%s<span>%s</span></li>' % (tickbox(), esc(x)) for x in b['assurances'])}</ul></div>
    </div>
  </div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), 'section--parts', 'Form in three parts')}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'section--prints', 'Photos attached')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), 'section--text')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<p class="serving">Proudly serving</p><ul class="trust trust--row">%s</ul>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')), 'section--bare section--comments', 'Comment cards')}
{section(b['faq']['h2'], '<div class="pad sheet sheet--yellow">%s</div>' % faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), 'section--bare', 'Notes')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div class="field"><dt class="field-label">%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="section sheet contact">
  <div class="contact-form">
    <h2>{esc(c['form_h2'])}</h2><p class="lead">{esc(c['form_note'])}</p>
    <form class="paper-form form" id="contact-form" novalidate>
      <div class="field"><label class="field-label" for="name">Full Name *</label><input id="name" name="name" type="text" autocomplete="name" required></div>
      <div class="field"><label class="field-label" for="email">Email *</label><input id="email" name="email" type="email" autocomplete="email" required></div>
      <div class="field"><label class="field-label" for="phone">Phone *</label><input id="phone" name="phone" type="tel" autocomplete="tel" required></div>
      <div class="field"><label class="field-label" for="phone2">Confirm Phone *</label><input id="phone2" name="phone2" type="tel" required></div>
      <div class="field"><label class="field-label" for="zip">ZIP code *</label><input id="zip" name="zip" type="text" inputmode="numeric" autocomplete="postal-code" required></div>
      <fieldset class="field field--checks"><legend class="field-label">Which service do you need? (select at least one) *</legend>
        <label class="cb"><input type="checkbox" id="svc-cleaning" name="service" value="cleaning"><span class="cb-box">{TICK}</span><span class="cb-text">Dryer Vent Cleaning</span></label>
        <label class="cb"><input type="checkbox" id="svc-repair" name="service" value="repair"><span class="cb-box">{TICK}</span><span class="cb-text">Repair</span></label>
        <label class="cb"><input type="checkbox" id="svc-install" name="service" value="install"><span class="cb-box">{TICK}</span><span class="cb-text">New Installation</span></label>
      </fieldset>
      <div class="field field--wide"><label class="field-label" for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="5"></textarea></div>
      <div class="field field--actions field--wide"><button class="btn btn--book" type="submit"><span>{esc(c['submit'])}</span></button></div>
    </form>
  </div>
  <div class="contact-ways"><h2>Other Ways to Reach Us</h2><dl class="ways form">{ways}</dl></div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False, mark=stamp('Received', 'green', 'head-stamp')) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), 'section--parts', 'Form in three parts')}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), 'section--text')}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="btn btn--book" href="%s"><span>Call %s</span></a>' % (TEL, PHONE))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a class="stop" href="%s"><span class="stop-name">%s</span><span class="stop-dots" aria-hidden="true"></span>%s</a></li>' % (ctx.url(l['href']), esc(l['title']), ARROW) for l in n['popular']['links'])
    body = f'''<section class="sheet page-header">
  <div class="doc-strip"><span class="doc-label">{DOCS['notfound']}</span><p class="label typed">Error 404</p></div>
  <div class="page-head-grid">
    <div class="form page-form">
      <div class="field field--subject"><span class="field-label">Subject</span><h1>{esc(n['h1'])}</h1>{stamp('Void', 'red', 'head-stamp')}</div>
      {field('Description', '<p class="lead">%s</p>' % esc(n['sub']), 'field--lead')}
      <div class="field field--actions"><p class="actions"><a class="btn btn--book" href="{ctx.url('/')}"><span>Back to Home</span></a> {more_link(ctx, '/services/', 'View Services')}</p></div>
    </div>
  </div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']), 'section--route', 'Index')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)


# ------------------------------------------------------------------ keep this block last
# The shell prints the real opening hours, which live in d. Every page function is wrapped so that layout() can read them.
def _remember(fn):
    def page(ctx, d, *rest):
        STATE['d'] = d
        return fn(ctx, d, *rest)
    page.__name__ = fn.__name__
    page.__doc__ = fn.__doc__
    return page


for _name in [n for n in list(globals()) if n.startswith('page_') and n != 'page_header']:
    globals()[_name] = _remember(globals()[_name])
