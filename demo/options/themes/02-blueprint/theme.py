"""02 · BLUEPRINT: the site as an engineer's drawing set. Read DESIGN.md first.

Every page is a sheet (frame, grid, title block); every section is a drawing on it: a keyed section, a legend, a schedule,
details, notes. The shared helpers below are the system: compose pages from them and the pages stay in one hand.

    layout()          header strip, phone menu, footer title block
    page_header()     the title-block header of an inner page
    section()         a sheet band with a drawing title (h2 on a rule, type note under it). cls='paper' flips it to drafting paper
    schedule()        ruled legend rows: No. / Item / Description / arrow (services, areas, link lists)
    print_fig()       a photo as a print pinned on the sheet (frame, corner ticks, caption, optional tag)
    card_grid()       prints with a title and one line (services, areas, articles)
    before_after()    "As found / As left": two prints of one job and the job register
    step_list()       lettered details A, B, C (with a drawing when one is given)
    stat_list()       real figures between dimension arrows
    review_list()     reviews as field notes
    area_groups()     the two-part schedule of service areas
    faq_list()        general notes (open list or ruled accordion)
    check_list()      ticked boxes
    cta()             the closing sheet with the phone number as a dimension
    keyed_drawing()   the interactive section drawing of the home sheet;  service_drawing() its enlarged crops
"""
import importlib.util
import os
import re

from kit import *

_spec = importlib.util.spec_from_file_location('blueprint_drawings', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'drawings.py'))
DW = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(DW)

FONTS = 'https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=IBM+Plex+Mono:wght@500&family=IBM+Plex+Sans:wght@400;600&display=swap'
THEME_COLOR = '#082b63'
JS_FLAG = '<script>document.documentElement.className += " js";</script>\n'

# a drafting arrow: thin shaft, slender solid head
ARROW = ('<svg class="arrow" viewBox="0 0 30 12" width="30" height="12" aria-hidden="true" focusable="false">'
         '<path class="arrow-shaft" d="M0 6h20" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M30 6L18.5 1.6v8.8z" fill="currentColor"/></svg>')
ARROW_BACK = ('<svg class="arrow" viewBox="0 0 30 12" width="30" height="12" aria-hidden="true" focusable="false">'
              '<path class="arrow-shaft" d="M30 6H10" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M0 6l11.5 -4.4v8.8z" fill="currentColor"/></svg>')
STARS = ('<span class="stars" role="img" aria-label="5 out of 5 stars">' + '<svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true" focusable="false">'
         '<path d="M10 1.6l2.6 5.5 6 .8-4.4 4.2 1.1 6-5.3-2.9-5.3 2.9 1.1-6L1.4 7.9l6-.8z" fill="currentColor"/></svg>' * 5 + '</span>')
SERVICE_KEYS = {'cleaning': 1, 'repairs': 2, 'installations': 3, 'inspection': 4, 'bird-nest': 5, 'bird-guard': 6}


# ------------------------------------------------------------------ shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, header strip with the real navigation, main, footer title block, scripts."""
    nav = ''.join('<li><a href="%s"%s><span class="nav-no" aria-hidden="true">%02d</span><span class="nav-name">%s</span>%s</a></li>' % (
        ctx.url(h), ' aria-current="page"' if h == current else '', i, n, ARROW) for i, (h, n) in enumerate(NAV, 1))
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    logo = ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, JS_FLAG)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{logo}</a>
  <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-icon" aria-hidden="true"><i></i><i></i><i></i></span><span class="menu-label">Menu</span></button>
  <nav class="site-nav" id="site-nav" aria-label="Main">
    <ul class="nav-list">{nav}</ul>
    <div class="nav-foot">
      <a class="nav-call" href="{TEL}"><span>Call</span><b>{PHONE}</b></a>
      {book_link(ctx, 'Book Online')}
    </div>
  </nav>
  <a class="hd-call" href="{TEL}" aria-label="Call {PHONE}"><span class="hd-k">Call</span><span class="hd-n">{PHONE}</span></a>
  <a class="hd-book" href="{ctx.url('/booking/')}">Book Online</a>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap">
    <div class="foot-block">
      <div class="foot-cell foot-brand"><span class="plate">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</span><p>Staten Island, New York<br>Serving homes across the area</p></div>
      <nav class="foot-cell" aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
      <nav class="foot-cell" aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
      <div class="foot-cell foot-touch"><h2>Get in touch</h2><ul>
        <li><a class="foot-phone" href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
    </div>
    <p class="foot-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
      <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ small pieces
def book_link(ctx, label='Book Now', cls='button'):
    return '<a class="%s" href="%s"><span>%s</span>%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='button line'):
    return '<a class="%s" href="%s"><span>%s</span></a>' % (cls, TEL, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % '<span class="crumb-sep" aria-hidden="true"></span>'.join(parts)


def titleblock(rows, cls=''):
    """Ruled cells, a mono caption over a value. rows: (caption, value html)."""
    return '<dl class="titleblock %s">%s</dl>' % (cls, ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), v) for k, v in rows))


def sheet_block(name):
    """The title block that every sheet carries: its name, the company, the place, the year."""
    return titleblock([('Sheet', esc(name)), ('Company', 'Dryer Vent Services'), ('Location', 'Staten Island, New York'), ('Since', '2020')], 'tb-sheet')


def drawing_title(title, kind='', note='', level='h2'):
    """A drawing title: caps on a rule, with the type of drawing (and a true count) noted under the rule."""
    notes = ''
    if kind or note:
        notes = '<p class="dt-note">%s%s</p>' % ('<span>%s</span>' % esc(kind) if kind else '<span></span>', '<span>%s</span>' % esc(note) if note else '')
    return '<header class="dt"><%s>%s</%s>%s</header>' % (level, esc(title), level, notes)


def print_fig(ctx, im, cls='', cap=None, tag='', tag_cls='', lazy=True, attrs=''):
    """A photo as a print pinned on the sheet: crop box, frame with corner ticks, mono caption, optional tag plate."""
    if isinstance(im, str):
        im = {'src': im, 'alt': ''}
    if not im or not im.get('src'):
        return ''
    cap = im.get('alt', '') if cap is None else cap
    t = '<span class="tag %s">%s</span>' % (tag_cls, esc(tag)) if tag else ''
    return '<figure class="print %s"><div class="print-box">%s%s</div>%s</figure>' % (
        cls, ctx.img(im, lazy=lazy, attrs=attrs), t, '<figcaption>%s</figcaption>' % cap if cap else '')


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', sheet='', figure=''):
    """Top of every inner page: the sheet's title-block header. Breadcrumb, the exact h1, intro, actions, and either a
    photo print or a drawing (`figure`) at the right. `sheet` names the sheet in the title block (default: the section)."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    fig = figure or (print_fig(ctx, photo, 'ph-photo', lazy=False) if photo else '')
    return f'''<section class="sheet page-head{' has-fig' if fig else ''}">
  <div class="wrap">
    {crumbs(ctx, trail)}
    <div class="ph-grid">
      <div class="ph-copy">
        {extra}
        <h1>{esc(h1)}</h1>
        {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
        {act}
      </div>
      {fig}
    </div>
    {sheet_block(sheet or (trail[0][1] if trail else h1))}
  </div>
</section>'''


def section(title, body, sid='', lead='', cls='paper', kind='', note=''):
    """A sheet band with a drawing title. cls: 'paper' (drafting paper, the default for reading) or '' (blueprint)."""
    return f'''<section class="sheet {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    {drawing_title(title, kind, note)}
    {'<p class="lead">%s</p>' % lead if lead else ''}
    {body}
  </div>
</section>'''


def bare(body, cls='paper', sid=''):
    """A sheet band without a title (when the page header already names what follows)."""
    return '<section class="sheet %s"%s><div class="wrap">%s</div></section>' % (cls, ' id="%s"' % sid if sid else '', body)


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing sheet: the call to action with the phone number set as a dimension across the sheet.
    On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="button" type="button" data-demo-book><span>%s</span>%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn)
    return f'''<section class="sheet closing"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <div class="closing-head">
      <h2>{esc(h2)}</h2>
      {'<p class="lead">%s</p>' % esc(p) if p else ''}
    </div>
    <a class="dim dim-phone" href="{TEL}"><span class="dim-row"><i></i><b class="dim-fig">{PHONE}</b><i></i></span><span class="dim-label">Call</span></a>
    <p class="actions">{first or b} <a class="button line" href="{WA}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span></a></p>
  </div>
</section>'''


def faq_list(ctx, items, name, open_all=False):
    """General notes. open_all=True: a plain numbered list (the home sheet). Otherwise a ruled accordion."""
    if open_all:
        return '<ol class="gnotes">%s</ol>' % ''.join(
            '<li><h3>%s</h3>%s</li>' % (esc(it['q']), ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])) for it in items)
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span class="gn-q">%s</span><span class="gn-x" aria-hidden="true"></span></summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="gnotes acc">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True, intro=''):
    """"As found / As left": the two prints of one real job and the register of all 18. script.js changes the job."""
    first, alt, total = d['ba'][0], d['ba_alt'], len(d['ba'])
    cells = ''.join('<button type="button" class="ba-cell" aria-pressed="%s" aria-label="Job %d">%02d</button>' % ('true' if i == 0 else 'false', i + 1, i + 1) for i in range(total))
    return f'''<div class="ba" data-pairs="{','.join(d['ba'])}">
  <div class="ba-side">
    {intro}
    <div class="ba-register">
      <p class="ba-count" aria-live="polite">Job <b>01</b> of {total}</p>
      <div class="ba-cells" role="group" aria-label="Choose a job">{cells}</div>
      <p class="ba-nav"><button type="button" class="ba-prev" aria-label="Previous job">{ARROW_BACK}</button><button type="button" class="ba-next" aria-label="Next job">{ARROW}</button></p>
    </div>
  </div>
  <div class="ba-prints">
    {print_fig(ctx, {'src': first + '-before.webp', 'alt': alt['before']}, 'ba-found', '<b>Before</b>', 'As found', 'tag-red', lazy, 'data-ba="before"')}
    {print_fig(ctx, {'src': first + '-after.webp', 'alt': alt['after']}, 'ba-left', '<b>After</b>', 'As left', 'tag-yellow', lazy, 'data-ba="after"')}
  </div>
</div>'''


def review_list(rev, limit=None, pick=None):
    """Real Google reviews as field notes. `pick` chooses by position; the first note of the list is set large."""
    items = [rev['items'][i] for i in pick] if pick else (rev['items'][:limit] if limit else rev['items'])
    return '<div class="notes">%s</div>' % ''.join(
        '<figure class="note"><blockquote>%s</blockquote><figcaption><b>%s</b><span class="note-meta"><span>%s</span><span>Google</span>%s</span></figcaption></figure>' % (
            esc(r['text']), esc(reviewer(r)), esc(r['when']), STARS) for r in items)


def stat_list(stats):
    """Real figures between dimension arrows. stats: (value, label) pairs from the live site."""
    return '<dl class="dims">%s</dl>' % ''.join(
        '<div class="dim"><dt class="dim-label">%s</dt><dd class="dim-row"><i></i><b class="dim-fig">%s</b><i></i></dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def step_list(items, drawings=None):
    """Lettered details: A, B, C. `drawings` is an optional list of SVG strings, one per step."""
    out = []
    for i, s in enumerate(items):
        dwg = '<div class="detail-dwg">%s</div>' % drawings[i] if drawings and i < len(drawings) else ''
        out.append('<li class="detail">%s<div class="detail-title"><span class="mark" aria-hidden="true">%s</span><h3>%s</h3></div><p>%s</p></li>' % (
            dwg, 'ABCDEFGH'[i % 8], esc(s['h']), esc(s['p'])))
    return '<ol class="details%s">%s</ol>' % (' with-dwg' if drawings else '', ''.join(out))


def card_grid(ctx, items, eager=0):
    """Prints with a title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card" href="%s">%s<span class="card-text"><strong>%s</strong><span>%s</span></span><span class="card-go">%s</span></a>' % (
            ctx.url(c['href']), print_fig(ctx, c['img'], cap='', lazy=i >= eager), esc(c['title']), esc(c['desc']), ARROW)
        for i, c in enumerate(items))


def schedule(ctx, rows, cls='', start=1, photos=False, head=('No.', 'Item', 'Description', 'Page')):
    """Ruled legend rows. rows: {href, title, desc?, img?}. The whole row is the link."""
    out = []
    for i, r in enumerate(rows):
        ph = '<span class="sch-photo">%s</span>' % ctx.img(r['img']) if photos and r.get('img') else ''
        out.append('<li><a class="sch-row" href="%s"><span class="no">%d</span><span class="sch-item">%s</span>%s%s<span class="sch-go">%s</span></a></li>' % (
            ctx.url(r['href']), start + i, esc(r['title']), '<span class="sch-desc">%s</span>' % esc(r['desc']) if r.get('desc') else '', ph, ARROW))
    hd = '<p class="sch-head" aria-hidden="true">%s</p>' % ''.join('<span>%s</span>' % h for h in head) if head else ''
    return '<div class="schedule %s">%s<ol>%s</ol></div>' % (cls, hd, ''.join(out))


def area_groups(ctx, groups, skip='', desc=False):
    """The twelve service areas as a two-part schedule: New York, New Jersey."""
    out, start = '', 1
    for g in groups:
        rows = [dict(c, desc=c['desc'] if desc else '') for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip))]
        out += '<div class="areas-part"><h3>%s</h3>%s%s</div>' % (
            esc(g['h2'].replace(' Service Zones', '')), '<p class="areas-note">%s</p>' % esc(g['p']) if desc else '', schedule(ctx, rows, 'sch-areas', start, head=None))
        start += len(g['cards'])
    return '<div class="areas">%s</div>' % out


# ------------------------------------------------------------------ the keyed drawing
def keyed_drawing(ctx, rows):
    """The signature piece: the section through the vent line, six balloons keyed to the six services, and the legend
    that answers them. Two drawings (wide, and a compact one for phones) share one set of balloons and one legend."""
    wide, wi = DW.system(DW.WIDE, 'wide')
    tall, ti = DW.system(DW.TALL, 'tall')
    keys = ''.join(
        '<button type="button" class="balloon" data-key="%d" style="--x:%.2f%%;--y:%.2f%%;--tx:%.2f%%;--ty:%.2f%%" aria-label="%d. %s">%d</button>' % (
            k, wi['keys'][k][0], wi['keys'][k][1], ti['keys'][k][0], ti['keys'][k][1], k, esc(r['title']), k)
        for k, r in enumerate(rows, 1))

    def letters(info, which):
        out = ''
        for text, x, y, al in info['labels']:
            parts = ''.join('<span>%s</span>' % esc(p.strip()) for p in text.split('/'))
            out += '<span class="dwg-label on-%s al-%s%s" style="--x:%.2f%%;--y:%.2f%%" aria-hidden="true">%s</span>' % (which, al, ' lb-detail' if text.startswith('Detail') else '', x, y, parts)
        for text, x, y in info['marks']:
            out += '<span class="dwg-mark on-%s" style="--x:%.2f%%;--y:%.2f%%" aria-hidden="true">%s</span>' % (which, x, y, esc(text))
        return out

    cards = ''.join(f'''<div class="legend-card" id="key-{k}" data-key="{k}">
        <p class="legend-title"><span class="no" aria-hidden="true">{k}</span><a href="{ctx.url(r['href'])}">{esc(r['title'])}</a></p>
        <p class="legend-desc">{esc(r['desc'])}</p>
        <p class="legend-link"><a class="more" href="{ctx.url(r['href'])}" aria-label="{esc(r['title'])}: view the service"><span>View service</span>{ARROW}</a></p>
      </div>''' for k, r in enumerate(rows, 1))
    return f'''<div class="dwg" data-dwg data-active="1" style="--ratio:{wi['ratio']};--ratio-t:{ti['ratio']}">
      <div class="dwg-stage">
        {wide}
        {tall}
        {letters(wi, 'wide')}{letters(ti, 'tall')}
        <div class="dwg-keys" aria-label="The six services, keyed to the drawing">{keys}</div>
        <div class="dwg-cross" aria-hidden="true"><i></i><i></i></div>
      </div>
      <div class="legend">
        <p class="legend-bar"><span class="legend-count">Key <b>1</b> of {len(rows)}</span>
          <button type="button" class="legend-prev" aria-label="Previous service">{ARROW_BACK}</button><button type="button" class="legend-next" aria-label="Next service">{ARROW}</button></p>
        <div class="legend-track">{cards}</div>
      </div>
    </div>'''


def service_drawing(key, caption=''):
    """The part of the main drawing that belongs to service `key` (1..6), enlarged and lit. For the service pages."""
    svg, ratio = DW.crop(key)
    return '<figure class="dwg-crop" data-active="%d" style="--ratio:%s"><div class="dwg-crop-box">%s<span class="no" aria-hidden="true">%d</span></div>%s</figure>' % (
        key, ratio, svg, key, '<figcaption>%s</figcaption>' % caption if caption else '')


def split_lines(text, parts):
    """Word positions after which a heading breaks into `parts` lines of similar length."""
    words = text.split()
    cum, acc = [], 0
    for w in words:
        acc += len(w) + (1 if acc else 0)
        cum.append(acc)
    return {min(range(len(words) - 1), key=lambda i: abs(cum[i] - acc * k / parts)) for k in range(1, parts)}


def headline(text):
    """The home h1 with its two-line (wide) and three-line (phone) breaks marked; the text itself is untouched."""
    two, three = split_lines(text, 2), split_lines(text, 3)
    out = []
    for i, w in enumerate(text.split()):
        out.append(esc(w))
        cls = ' '.join(c for c, s in (('br2', two), ('br3', three)) if i in s)
        if cls:
            out.append('<br class="%s">' % cls)
    return ' '.join(out)


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    rows = si['rows']
    hero = f'''<section class="sheet hero">
  <div class="wrap">
    <div class="hero-stage">
      <div class="hero-copy">
        <h1>{headline(h['h1'])}</h1>
        <p class="lead">{esc(h['sub'])}</p>
        <p class="actions">{book_link(ctx)} {call_link()}</p>
      </div>
      {keyed_drawing(ctx, rows)}
    </div>
    <div class="hero-strip">
      <ul class="trust">{''.join('<li>%s</li>' % esc(t) for t in h['trust'])}</ul>
      {sheet_block('Home')}
    </div>
  </div>
</section>'''

    services = section('What We Do', schedule(ctx, rows, 'sch-services', photos=True) + '<p class="sheet-foot">%s</p>' % more_link(ctx, '/services/', 'View All Services'),
                       'services', esc(si['sub']), 'paper', 'Legend', '%d services' % len(rows))

    work = f'''<section class="sheet" id="work">
  <div class="wrap">
    {before_after(ctx, d, intro=drawing_title('Before and After', 'As found / As left', '%d jobs' % len(d['ba'])))}
    <p class="sheet-foot">{more_link(ctx, '/gallery/', 'See more photos')}</p>
  </div>
</section>'''

    process = section(cl['process']['h2'], step_list(cl['process']['steps'], DW.process_details()), 'process', esc(cl['process']['p']), 'paper', 'Details A to C', '%d steps' % len(cl['process']['steps']))

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return esc(v)
    about = f'''<section class="sheet" id="about">
  <div class="wrap">
    <div class="tb-about">
      <div class="tba-photo">{print_fig(ctx, ab['img'], cap='<b>%s.</b> %s' % (esc(ab['card']['h3']), esc(ab['card']['p'])))}</div>
      <div class="tba-title">
        {drawing_title(ab['h1'], 'Title block')}
        <p class="lead">{ctx.rich(ab['story'][1])}</p>
        <p>{more_link(ctx, '/about/', ab['h1'])}</p>
      </div>
      <div class="tba-figs">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</div>
      <div class="tba-way"><h3>{esc(ab['way']['h2'])}</h3>{check_list(ctx, ab['way']['list'])}</div>
      {titleblock([(r[0], cell(r[1])) for r in ab['details']['rows']], 'tba-rows')}
    </div>
  </div>
</section>'''

    reviews = f'''<section class="sheet paper" id="reviews">
  <div class="wrap">
    <div class="rv-head">
      {drawing_title('Customer Reviews', 'Field notes', esc(bk['reviews']['p']))}
      {stat_list(rv['stats'][:2])}
    </div>
    {review_list(bk['reviews'], pick=(0, 3, 7))}
    <p class="sheet-foot">{more_link(ctx, '/reviews/', 'Read All Reviews')}</p>
  </div>
</section>'''

    areas = section(ai['h1'], area_groups(ctx, ai['groups'], desc=True), 'areas', esc(ai['sub']), '', 'Schedule', '%d areas' % sum(len(g['cards']) for g in ai['groups']))

    faq = f'''<section class="sheet paper" id="faq">
  <div class="wrap gn-layout">
    <div class="gn-side">
      {drawing_title('Frequently Asked Questions', 'General notes')}
      <p class="lead">Common questions about dryer vent maintenance.</p>
      <p>{more_link(ctx, '/faq/', 'View All FAQs')}</p>
    </div>
    {faq_list(ctx, h['faq'], 'home-faq', open_all=True)}
  </div>
</section>'''

    body = hero + services + work + process + about + reviews + areas + faq + cta(ctx, ab['cta']['h2'], sid='book')
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
{bare(card_grid(ctx, si['rows'], eager=3))}
{section('Before and After', before_after(ctx, d), '', '', '', 'As found / As left', '%d jobs' % len(d['ba']))}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    rows = d['services_index']['rows']
    others = [r for r in rows if not r['href'].endswith('/%s/' % s['slug'])]
    key = SERVICE_KEYS.get(s['slug'], 1)
    why = '<div class="why"><div class="why-text">%s%s</div>%s</div>' % (
        ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']), check_list(ctx, s['why']['list']), print_fig(ctx, s['why']['img'], 'why-photo', lazy=False))
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], figure=service_drawing(key, esc(rows[key - 1]['title']))) + f'''
{section(s['why']['h2'], why)}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), '', 'Details A to C')}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]) + '<p class="sheet-foot">%s</p>' % more_link(ctx, '/services/', 'View All Services'))}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p']), 'paper' if i == 0 else '', 'Schedule', '%d areas' % len(g['cards'])) for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="label">%s</p>' % esc(a['label']) if a['label'] else ''
    photo = {'src': a['photo'], 'alt': a['h1']} if a.get('photo') else None
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=photo, extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']), 'paper', 'Schedule')}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', '', 'General notes')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']))}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']), '', '', '', 'Schedule')}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
{bare(card_grid(ctx, ax['cards'], eager=3))}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, '/articles/')


def page_article(ctx, d, a):
    """One of the 28 articles. a['lead'], a['blocks'] = [{t: 'h2'|'h3'|'p'|'ul'|'ol'|'quote'|'img', ...}], a['box'] = h3, p, btn,
    a['related'] = [{href, title}], a['final'] = h2, p."""
    parts, first_img = [], True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append(print_fig(ctx, b['img'], lazy=not first_img))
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
<div class="sheet paper"><div class="wrap article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav class="aside-nav" aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
  </aside>
</div></div>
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
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
{bare(stat_list([(n['value'], n['label']) for n in ab['numbers']]))}
{bare('<div class="story">%s<p class="callout"><strong>%s</strong> %s</p></div>' % (story, esc(ab['card']['h3']), esc(ab['card']['p'])), '')}
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', 'paper', 'General notes')}
{section(ab['details']['h2'], titleblock([(r[0], cell(r[1])) for r in ab['details']['rows']], 'tb-wide'), '', '', '', 'Title block')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
{bare(faq_list(ctx, f['items'], 'faq'))}
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="button" href="%s"><span>Contact Us</span>%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
{bare('<div class="gallery">%s</div>' % figs)}
{section('Before and After', before_after(ctx, d), '', '', '', 'As found / As left', '%d jobs' % len(d['ba']))}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="button">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="button" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
{bare(stat_list(r['stats']))}
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), 'paper', 'Field notes')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), '', '', '')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band = ''.join('<li>%s</li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="sheet page-head">
  <div class="wrap">
    {crumbs(ctx, [('', 'Book Online')])}
    <div class="ph-grid">
      <div class="ph-copy">
        <h1>{esc(b['h1'])}</h1>
        <p class="lead">{esc(b['promise'])}</p>
        <p class="actions"><button class="button" type="button" data-demo-book><span>{esc(b['btn'])}</span>{ARROW}</button> {call_link()} <a class="button line" href="{esc(b['wa'])}" target="_blank" rel="noopener"><span>Chat on WhatsApp</span></a></p>
        <p class="note">{esc(b['note'])}</p>
        <p class="note rating">{STARS} {esc(b['rating'])}</p>
        <ul class="trust">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
      </div>
    </div>
    {sheet_block('Book Online')}
  </div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), 'paper', 'Details A to C')}
{section('Before and After', before_after(ctx, d), '', '', '', 'As found / As left', '%d jobs' % len(d['ba']))}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), 'paper', 'General notes')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<p class="serving">Proudly serving</p><ul class="trust">%s</ul>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')), 'paper', 'Field notes')}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), 'paper', 'General notes')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="sheet paper"><div class="wrap contact">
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
  <div><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</div></section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), 'paper', 'Details A to C')}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), '', 'General notes')}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="button" href="%s"><span>Call %s</span>%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = schedule(ctx, [{'href': l['href'], 'title': l['title']} for l in n['popular']['links']], 'sch-links', head=None)
    body = f'''<section class="sheet page-head">
  <div class="wrap">
    <div class="ph-grid">
      <div class="ph-copy">
        <p class="label">Error 404</p>
        <h1>{esc(n['h1'])}</h1>
        <p class="lead">{esc(n['sub'])}</p>
        <p class="actions"><a class="button" href="{ctx.url('/')}"><span>Back to Home</span>{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
      </div>
    </div>
    {sheet_block('Error 404')}
  </div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']), 'paper', 'Schedule')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
