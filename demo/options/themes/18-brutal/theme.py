"""18 · BRUTAL: neo-brutal, on brand. Cream, royal blue, orange, thick black lines.

The system is written down in DESIGN.md. In short: everything is a solid block (square corners, 3px line, hard shadow)
or a pill / sticker (fully round). Photos live in windows with a title bar. Buttons press into their shadow.

Every page is composed from the helpers in the first half of this file. Keep using them: that is what keeps 58 pages
in one language.
"""
from kit import *

FONTS = ('https://fonts.googleapis.com/css2?family=Martian+Mono:wght@500;700'
         '&family=Public+Sans:wght@400;500;600;700&family=Unbounded:wght@700;800;900&display=swap')
THEME_COLOR = '#fff6e5'
JS_FLAG = '<script>document.documentElement.classList.add("js")</script>\n'


# ------------------------------------------------------------------ drawn details
def _svg(body, cls='', vb='0 0 24 24', w=24, h=24):
    return '<svg class="ico%s" viewBox="%s" width="%s" height="%s" aria-hidden="true" focusable="false">%s</svg>' % (
        ' ' + cls if cls else '', vb, w, h, body)


_LINE = 'fill="none" stroke="currentColor" stroke-width="3.2" stroke-linecap="square" stroke-linejoin="miter"'
ARROW = _svg('<path d="M3.5 12h15M12.5 5.5 19 12l-6.5 6.5" %s/>' % _LINE, 'ico-arrow')
ARROW_DOWN = _svg('<path d="M12 3.5v15M5.5 12.5 12 19l6.5-6.5" %s/>' % _LINE, 'ico-arrow')
CHEV_L = _svg('<path d="M14.5 5 7.5 12l7 7" %s/>' % _LINE)
CHEV_R = _svg('<path d="M9.5 5l7 7-7 7" %s/>' % _LINE)
PLUS = _svg('<path d="M12 4v16M4 12h16" %s/>' % _LINE, 'ico-plus')
CLOSE = _svg('<path d="M5.5 5.5l13 13M18.5 5.5l-13 13" %s/>' % _LINE)
CHECK = _svg('<path d="M5.5 12.5l4.5 4.5 8.5-9.5" %s/>' % _LINE, 'ico-check')
BARS = _svg('<path d="M3 6.5h18M3 12h18M3 17.5h18" %s/>' % _LINE, 'ico-bars')
PHONE_ICO = _svg('<path fill="currentColor" d="M6.6 10.8a15.1 15.1 0 0 0 6.6 6.6l2.2-2.2a1 1 0 0 1 1-.25c1.12.37 2.33.57 3.6.57a1 1 0 0 1 1 1V20a1 1 0 0 1-1 1A17 17 0 0 1 3 4a1 1 0 0 1 1-1h3.5a1 1 0 0 1 1 1c0 1.25.2 2.45.57 3.57a1 1 0 0 1-.25 1.02z"/>', 'ico-phone')
GRIP = _svg('<g fill="currentColor"><rect x="1" y="1" width="4" height="4"/><rect x="9" y="1" width="4" height="4"/><rect x="1" y="9" width="4" height="4"/>'
            '<rect x="9" y="9" width="4" height="4"/><rect x="1" y="17" width="4" height="4"/><rect x="9" y="17" width="4" height="4"/></g>', 'ico-grip', '0 0 14 22', 14, 22)
# the brand bullet: the front of a dryer, panel on top and the round door
DRYER = _svg('<path d="M2.5 2.5h23v23h-23zM2.5 8.5h23" fill="none" stroke="currentColor" stroke-width="3"/><circle cx="14" cy="17" r="4" fill="none" stroke="currentColor" stroke-width="3"/>',
             'ico-dryer', '0 0 28 28', 28, 28)
STAR = '<svg class="star" viewBox="0 0 24 24" width="24" height="24" aria-hidden="true" focusable="false"><path d="M12 2.2l2.9 6.5 7 .8-5.2 4.8 1.4 7L12 17.8l-6.1 3.5 1.4-7L2.1 9.5l7-.8z"/></svg>'
# the handle of the before/after divider
BA_GRIP = _svg('<path d="M9 6.5 3.5 12 9 17.5M15 6.5l5.5 5.5-5.5 5.5" %s/>' % _LINE, 'ico-ba')
# a duct elbow that ends in an arrow head: joins two process steps
STEP_ARROW = ('<svg class="step-arrow" viewBox="0 0 96 96" width="96" height="96" aria-hidden="true" focusable="false">'
              '<path d="M4 22h46v52h30" fill="none" stroke="currentColor" stroke-width="7" stroke-linejoin="miter"/>'
              '<path d="M66 56l20 18-20 18" fill="none" stroke="currentColor" stroke-width="7" stroke-linecap="square" stroke-linejoin="miter"/></svg>')


def stars():
    return '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)


# ------------------------------------------------------------------ buttons and links
def btn(label, href='', cls='', icon=ARROW, lead='', attrs=''):
    """The pressable block button. With href it is a link, without it a real <button type="button">."""
    inner = '%s<span class="btn-label">%s</span>%s' % (lead, esc(label), icon)
    c = ('btn ' + cls).strip()
    if href:
        return '<a class="%s" href="%s"%s>%s</a>' % (c, href, attrs, inner)
    return '<button class="%s" type="button"%s>%s</button>' % (c, attrs, inner)


def ext(label, href, cls='btn--white', icon=ARROW, lead=''):
    """A button that leaves the site (WhatsApp, Google): the demo guard stops it."""
    return btn(label, esc(href), cls, icon, lead, ' target="_blank" rel="noopener"')


def book_link(ctx, label='Book Now', cls=''):
    return btn(label, ctx.url('/booking/'), cls)


def call_link(label='Call ' + PHONE, cls='btn--white'):
    return btn(label, TEL, cls, icon='', lead=PHONE_ICO)


def more_link(ctx, href, label, cls='btn--white'):
    return btn(label, ctx.url(href), cls)


def actions(*items):
    return '<p class="actions">%s</p>' % ' '.join(i for i in items if i)


# ------------------------------------------------------------------ blocks used on many pages
def window(title, body, cls='', foot='', meta='', dot='orange', tag='div', drag=False, attrs=''):
    """A block with a title bar. With drag=True it can be carried around the hero (script.js "pile")."""
    grip = ('<button type="button" class="win-grip" data-grip aria-label="Move the %s window. Use the arrow keys.">%s</button>' % (esc(title), GRIP)) if drag else ''
    ft = 'figcaption' if tag == 'figure' else 'div'
    return '''<%s class="win %s"%s%s>
  <div class="win-bar"%s><span class="win-dot dot-%s" aria-hidden="true"></span><span class="win-title">%s</span>%s%s</div>
  <div class="win-body">%s</div>%s
</%s>''' % (tag, cls, ' data-win' if drag else '', ' ' + attrs if attrs else '', ' data-handle' if drag else '', dot, esc(title), meta, grip,
            body, '\n  <%s class="win-foot">%s</%s>' % (ft, foot, ft) if foot else '', tag)


def band(items, cls='band--orange', halves=2):
    """A marquee between two black rules. `items` are escaped strings. The first group is the real list, the clones are hidden from readers."""
    group = ''.join('<li>%s%s</li>' % (i, DRYER) for i in items)
    clones = ''.join('<ul class="band-group" aria-hidden="true">%s</ul>' % group for _ in range(2 * halves - 1))
    return '<div class="band %s" data-band><div class="band-track"><ul class="band-group">%s</ul>%s</div></div>' % (cls, group, clones)


def crumbs(ctx, trail):
    parts = ['<li><a href="%s">Home</a></li>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<li><a href="%s">%s</a></li>' % (ctx.url(href), esc(name)) if href else '<li class="crumb-here"><span aria-current="page">%s</span></li>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb"><ol class="crumbs-pill">%s</ol></nav>' % ''.join(parts)


TONES = {'services': 'blue', 'service': 'blue', 'areas': 'orange', 'area': 'orange', 'articles': 'mint', 'article': 'mint', 'about': 'yellow',
         'faq': 'mint', 'gallery': 'ink', 'reviews': 'yellow', 'booking': 'orange', 'contact': 'blue', 'thanks': 'mint', 'notfound': 'ink'}


def page_header(ctx, trail, h1, sub='', photo=None, show_actions=True, btn_label='Book Now', extra='', tone='', photo_title='', primary=''):
    """Top of every inner page: a full-bleed colour block with the breadcrumb pill, the page's h1, its intro and (where the
    live page has one) the photo in a window that hangs over the bottom edge. `primary` replaces the booking button."""
    tone = tone or TONES.get(ctx.kind, 'blue')
    act = actions(primary or book_link(ctx, btn_label, 'btn--lg'), call_link(cls='btn--white btn--lg')) if show_actions else ''
    pic = ''
    if photo:
        rec = photo if isinstance(photo, dict) else {'src': photo, 'alt': ''}
        pic = window(photo_title or rec.get('alt') or 'Photo', '<div class="win-photo">%s</div>' % ctx.img(rec, lazy=False), cls='phead-photo', tag='figure', dot='yellow' if tone == 'blue' else 'orange')
    return f'''<section class="phead fill-{tone}{' phead--photo' if pic else ''}">
  <div class="wrap phead-in">
    <div class="phead-copy">
      {crumbs(ctx, trail)}
      <h1{' class="h1-long"' if len(h1) > 44 else ''}>{esc(h1)}</h1>
      {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {extra}{act}
    </div>
    {pic}
  </div>
</section>'''


def sec_head(title, lead='', more=''):
    """h2 on the left, the intro line and an optional button on the right. `lead` is HTML."""
    return '<div class="sec-head"><h2>%s</h2>%s</div>' % (
        esc(title), '<div class="sec-side">%s%s</div>' % ('<p class="lead">%s</p>' % lead if lead else '', '<p class="sec-more">%s</p>' % more if more else '') if (lead or more) else '')


def section(title, body, sid='', lead='', cls='', more=''):
    return f'''<section class="section {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
  {sec_head(title, lead, more) if title else ''}
  {body}
  </div>
</section>'''


def cta(ctx, h2, p='', btn_label='Book Now', first=None, demo_book=False, sid='', show_call=True):
    """The closing block: ink, cream text, one giant orange button. On the booking page the button is the demo-safe one."""
    b = btn(btn_label, '', 'btn--giant', attrs=' data-demo-book') if demo_book else book_link(ctx, btn_label, 'btn--giant')
    alt = (call_link(cls='btn--white') if show_call else '') + ' ' + ext('Chat on WhatsApp', WA, 'btn--white')
    return f'''<section class="closing-sec"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    <div class="closing fill-ink">
      <div class="closing-copy">
        <h2>{esc(h2)}</h2>
        {'<p class="lead">%s</p>' % esc(p) if p else ''}
      </div>
      <div class="closing-actions">
        {first or b}
        <p class="actions">{alt}</p>
      </div>
    </div>
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span class="faq-q">%s</span><span class="faq-plus" aria-hidden="true">%s</span></summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), PLUS, ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True, start=0, cls='', drag=False, stepper=True, foot='', title='Before / After', show_count=True):
    """The before/after window over the 18 real jobs. script.js ("ba") moves the divider and changes the job.
    Put it inside an element with data-ba-scope together with ba_keys() to get the numbered job keys."""
    pairs = d['ba']
    n = len(pairs)
    p = pairs[start]
    if start == 0:
        alt_b, alt_a = d['ba_alt']['before'], d['ba_alt']['after']
    else:
        alt_b, alt_a = 'Before, job %d of %d' % (start + 1, n), 'After, job %d of %d' % (start + 1, n)
    meta = '<span class="win-meta ba-count" aria-live="polite">Job %d of %d</span>' % (start + 1, n) if show_count else ''
    view = f'''<div class="ba-view">
      {ctx.img({'src': p + '-before.webp', 'alt': alt_b}, 'ba-before', lazy)}
      {ctx.img({'src': p + '-after.webp', 'alt': alt_a}, 'ba-after', lazy)}
      <span class="tag ba-tag ba-tag--before">Before</span><span class="tag ba-tag ba-tag--after">After</span>
      <input class="ba-range" type="range" min="0" max="100" value="50" step="1" aria-label="Slide between the before and after photo">
      <span class="ba-handle" aria-hidden="true">{BA_GRIP}</span>
    </div>'''
    if stepper:
        foot = ('<button type="button" class="ba-step ba-prev" aria-label="Previous job">%s</button>'
                '<span class="ba-hint">Drag to compare</span>'
                '<button type="button" class="ba-step ba-next" aria-label="Next job">%s</button>') % (CHEV_L, CHEV_R)
    return window(title, view, cls='ba ' + cls, foot=foot, meta=meta, tag='figure', drag=drag, dot='orange',
                  attrs='data-ba data-pairs="%s" data-start="%d" data-alt-before="%s" data-alt-after="%s"' % (','.join(pairs), start, esc(d['ba_alt']['before']), esc(d['ba_alt']['after'])))


def ba_keys(d, start=0):
    """The numbered job keys: one pressable key per real job."""
    n = len(d['ba'])
    keys = ''.join('<button type="button" class="ba-key" data-job="%d" aria-pressed="%s" aria-label="Job %d of %d">%02d</button>' % (
        i, 'true' if i == start else 'false', i + 1, n, i + 1) for i in range(n))
    return '<div class="ba-keys" role="group" aria-label="Choose a job">%s</div>' % keys


def ba_section(ctx, d, title='Before and After', lead='Drag the slider to see the difference.', more='', sid='', lazy=True, start=0):
    """The blue before/after band used on several pages: words and job keys on the left, the window on the right."""
    return f'''<section class="work fill-blue"{' id="%s"' % sid if sid else ''} data-ba-scope>
  <div class="wrap work-grid">
    <div class="work-copy">
      <h2>{esc(title)}</h2>
      <p class="lead">{esc(lead)}</p>
      {ba_keys(d, start)}
    </div>
    {before_after(ctx, d, lazy=lazy, start=start, cls='work-win')}
    {'<p class="work-more">%s</p>' % more if more else ''}
  </div>
</section>'''


def quote(r, i=0):
    return ('<figure class="quote q%d"><div class="quote-top">%s<span class="tag">Google</span></div><blockquote>%s</blockquote>'
            '<figcaption><b>%s</b><span>%s</span></figcaption></figure>') % (i % 4, stars(), esc(r['text']), esc(reviewer(r)), esc(r['when']))


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page) as a grid of quote cards."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="quotes">%s</div>' % ''.join(quote(r, i) for i, r in enumerate(items))


def review_rail(rev, limit=None, label='Customer Reviews'):
    """The same quote cards in a rail that can be dragged, swiped or scrolled with the arrow keys."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="rail" data-rail tabindex="0" role="region" aria-label="%s">%s</div>' % (esc(label), ''.join(quote(r, i) for i, r in enumerate(items)))


def stat_list(stats):
    """stats: (value, label) pairs. All are real figures from the live site."""
    return '<dl class="stats">%s</dl>' % ''.join('<div class="stat s%d"><dt>%s</dt><dd>%s</dd></div>' % (i % 4, esc(label), esc(value)) for i, (value, label) in enumerate(stats))


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li><span class="check-box" aria-hidden="true">%s</span><span>%s</span></li>' % (CHECK, ctx.rich(i)) for i in items)


def step_list(items):
    fills = ['orange', 'blue', 'mint']
    n = len(items)
    return '<ol class="steps">%s</ol>' % ''.join(
        '<li class="step"><span class="step-num fill-%s" aria-hidden="true">%d</span><h3>%s</h3><p>%s</p>%s</li>' % (
            fills[i % 3], i + 1, esc(s['h']), esc(s['p']), STEP_ARROW if i < n - 1 else '') for i, s in enumerate(items))


def card_grid(ctx, items, eager=0, level=3, cls=''):
    """Cards with a framed photo, a title and one line: areas, articles, the other services."""
    return '<div class="cards %s">%s</div>' % (cls, ''.join(
        '<article class="card"><figure class="card-photo">%s</figure><div class="card-body"><h%d><a href="%s">%s</a></h%d><p>%s</p></div><span class="card-go" aria-hidden="true">%s</span></article>' % (
            ctx.img(c['img'], lazy=i >= eager), level, ctx.url(c['href']), esc(c['title']), level, esc(c['desc']), ARROW)
        for i, c in enumerate(items)))


SVC_FILLS = ['blue', 'white', 'orange', 'white', 'white', 'ink']
SVC_WIDE = [True, False, False, True, True, False]


def svc_grid(ctx, rows, eager=0, level=3):
    """The six services as numbered blocks in an uneven 7 / 5 grid. The whole block is the link, and it presses."""
    out = []
    for i, r in enumerate(rows):
        out.append('''<article class="svc fill-%s%s">
  <span class="svc-num" aria-hidden="true">%02d</span>
  <div class="svc-text"><h%d class="svc-title"><a href="%s">%s</a></h%d><p>%s</p></div>
  <figure class="svc-photo">%s</figure>
  <span class="svc-go" aria-hidden="true">%s</span>
</article>''' % (SVC_FILLS[i % 6], ' svc--wide' if SVC_WIDE[i % 6] else '', i + 1, level, ctx.url(r['href']), esc(r['title']), level, esc(r['desc']),
                 ctx.img(r['img'], lazy=i >= eager), ARROW))
    return '<div class="svc-grid">%s</div>' % ''.join(out)


def area_groups(ctx, groups, skip='', level=3):
    """The twelve service areas as two big blocks (New York blue, New Jersey orange) of pills."""
    out = ''
    for i, g in enumerate(groups):
        name = g['h2'].replace(' Service Zones', '')
        pills = ''.join('<li><a class="pill" href="%s"><span>%s</span>%s</a></li>' % (ctx.url(c['href']), esc(c['title']), ARROW)
                        for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div class="block area-block fill-%s"><h%d>%s</h%d><p>%s</p><ul class="pills">%s</ul></div>' % (
            'blue' if i % 2 == 0 else 'orange', level, esc(name), level, esc(g['p']), pills)
    return '<div class="areas">%s</div>' % out


def sticker(value, label, cls=''):
    """A figure sticker: one real number and its label, turned a few degrees."""
    return '<div class="sticker sticker--fig %s"><b>%s</b><span>%s</span></div>' % (cls, esc(value), esc(label))


def split_lines(text, groups):
    """Wrap word groups in spans so that a headline only breaks between them."""
    words = text.split()
    if sum(groups) != len(words):
        return esc(text)
    out, i = [], 0
    for g in groups:
        out.append('<span>%s</span>' % esc(' '.join(words[i:i + g])))
        i += g
    return ' '.join(out)


# ------------------------------------------------------------------ the shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real logo and navigation, the phone menu, main, footer, dock, scripts."""
    def cur(h):
        return ' aria-current="page"' if h == current else ''
    nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.url(h), cur(h), n) for h, n in NAV)
    menu = ''.join('<li><a href="%s"%s><span>%s</span>%s</a></li>' % (ctx.url(h), cur(h), n, ARROW) for h, n in [('/', 'Home')] + NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    booking = ctx.kind == 'booking'
    dock_book = btn('Book Online Now', '', '', attrs=' data-demo-book') if booking else book_link(ctx)
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, JS_FLAG)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="wrap site-bar">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
    <nav class="site-nav" aria-label="Main">{nav}</nav>
    <a class="bar-phone" href="{TEL}">{PHONE_ICO}<span>{PHONE}</span></a>
    {book_link(ctx, 'Book Now', 'btn--sm bar-book')}
    <button class="menu-button" type="button" aria-haspopup="dialog" aria-controls="menu" aria-expanded="false"><span>Menu</span>{BARS}</button>
  </div>
</header>
<dialog class="menu" id="menu" aria-label="Menu">
  <div class="win menu-win">
    <div class="win-bar"><span class="win-dot dot-orange" aria-hidden="true"></span><span class="win-title">Menu</span><button type="button" class="menu-close" data-menu-close aria-label="Close menu">{CLOSE}</button></div>
    <nav class="menu-nav" aria-label="Menu"><ul>{menu}</ul></nav>
    <div class="menu-foot">{book_link(ctx, 'Book Now', 'btn--lg')}{call_link(cls='btn--white btn--lg')}</div>
  </div>
</dialog>
<main id="main">
{body}
</main>
<footer class="site-footer">
  {band(['Cleaning', 'Repairs', 'Installations'], 'band--blue', halves=5)}
  <div class="wrap">
    <a class="foot-call" href="{TEL}"><span class="foot-call-label">{PHONE_ICO}Call</span><span class="foot-call-num">{PHONE}</span></a>
    <div class="foot-grid">
      <div class="foot-brand">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}<p>Staten Island, New York<br>Serving homes across the area</p></div>
      <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
      <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
      <div><h2>Get in touch</h2><ul>
        <li><a href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
    </div>
    <p class="foot-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
      <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
</footer>
<div class="dock" data-dock>{call_link('Call', 'btn--white')}{dock_book}</div>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    n_jobs = len(d['ba'])
    hero_job = 14 if n_jobs > 14 else 0            # ba15: the wall box matted with lint, then clear with new foil duct
    van = {'src': 'van-900.webp', 'alt': ab['img']['alt']}

    # --- the pile of windows (signature interaction)
    win_ba = before_after(ctx, d, lazy=False, start=hero_job, cls='win--ba', drag=True, stepper=False, show_count=False,
                          foot='<span class="ba-hint">Drag to compare</span><a class="win-link" href="#work">All %d jobs%s</a>' % (n_jobs, ARROW_DOWN))
    win_van = window('Staten Island, NY', '<div class="win-photo">%s</div>' % ctx.img(van, lazy=False), cls='win--van', dot='mint', drag=True, tag='figure',
                     foot='<span>%s</span>' % esc(ab['card']['p']))
    win_rate = window(rv['stats'][0][1], f'''<div class="rate">
      <p class="rate-score"><b>{esc(rv['stats'][0][0])}</b>{stars()}</p>
      <p class="rate-count">{esc(rv['stats'][1][0])} {esc(rv['stats'][1][1])}</p>
      <a class="win-link" href="{ctx.url('/reviews/')}">Read All Reviews{ARROW}</a>
    </div>''', cls='win--rate', dot='yellow', drag=True)
    since = '''<div class="sticker sticker--since" data-win data-handle>
      <span class="since-in"><span>Since</span><b>2020</b></span>
      <button type="button" class="win-grip win-grip--ghost" data-grip aria-label="Move the Since 2020 sticker. Use the arrow keys."></button>
    </div>'''

    hero = f'''<section class="hero">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <h1>{split_lines(h['h1'], [1, 2, 1, 2])}</h1>
      <div class="block fill-blue hero-cta">
        <p class="hero-sub">{esc(h['sub'])}</p>
        {actions(book_link(ctx, 'Book Now', 'btn--lg'), call_link(cls='btn--white btn--lg'))}
      </div>
    </div>
    <div class="pile" data-pile role="group" aria-label="Windows you can move around">
      {win_ba}
      {win_van}
      {win_rate}
      {since}
      <p class="pile-hint" data-pile-hint aria-hidden="true">{GRIP}<span>Drag the windows</span></p>
      <button type="button" class="pile-tidy" data-pile-tidy hidden>Tidy up</button>
    </div>
    <div class="deck-nav" data-deck-nav>
      <button type="button" class="ba-step" data-deck-prev aria-label="Previous card">{CHEV_L}</button>
      <span class="deck-count" data-deck-count aria-live="polite">1 / 3</span>
      <button type="button" class="ba-step" data-deck-next aria-label="Next card">{CHEV_R}</button>
    </div>
  </div>
</section>'''

    # --- about: the yellow block with the van window and the figure stickers
    figs = ''.join(sticker(n['value'], n['label'], 'fig%d' % i) for i, n in enumerate(ab['numbers']))
    about = f'''<section class="section about" id="about">
  <div class="wrap">
    <div class="block fill-yellow about-block">
      <div class="about-copy">
        <h2>{esc(ab['h1'])}</h2>
        <p class="lead">{esc(ab['sub'])}</p>
        <p>{ctx.rich(ab['story'][1])}</p>
        <h3>{esc(ab['way']['h2'])}</h3>
        {check_list(ctx, ab['way']['list'])}
        {actions(more_link(ctx, '/about/', 'About Dryer Vent Services'))}
      </div>
      <div class="about-side">
        {window('Staten Island, NY', '<div class="win-photo">%s</div>' % ctx.img(van), cls='about-win', dot='mint', tag='figure')}
        <div class="about-figs">{figs}</div>
      </div>
    </div>
  </div>
</section>'''

    # --- reviews: the rating line and the rail
    reviews = f'''<section class="section reviews" id="reviews">
  <div class="wrap">
    <div class="sec-head">
      <h2>Customer Reviews</h2>
      <div class="sec-side">
        <p class="rating-line"><b>{esc(rv['stats'][0][0])}</b>{stars()}<span>{esc(rv['stats'][1][0])} {esc(rv['stats'][1][1])}</span></p>
        <p class="sec-more">{more_link(ctx, '/reviews/', 'Read All Reviews')}
          <span class="rail-nav"><button type="button" class="ba-step" data-rail-prev aria-label="Previous reviews">{CHEV_L}</button><button type="button" class="ba-step" data-rail-next aria-label="Next reviews">{CHEV_R}</button></span></p>
      </div>
    </div>
  </div>
  {review_rail(bk['reviews'], 6)}
</section>'''

    body = f'''{hero}
{band([esc(t) for t in h['trust']], 'band--orange', halves=2)}
{section('What We Do', svc_grid(ctx, si['rows']), 'services', esc(si['sub']), 'services', more_link(ctx, '/services/', 'View All Services'))}
{ba_section(ctx, d, more=more_link(ctx, '/gallery/', 'See more photos'), sid='work', start=15 if len(d['ba']) > 15 else 0)}
{section(cl['process']['h2'], step_list(cl['process']['steps']), 'process', esc(cl['process']['p']), 'process')}
{about}
{reviews}
{section(ai['h1'], area_groups(ctx, ai['groups']), 'areas', esc(ai['sub']), 'areas-sec')}
<section class="section faq-sec" id="faq">
  <div class="wrap faq-grid">
    <div class="faq-head">
      <h2>Frequently Asked Questions</h2>
      <p class="lead">Common questions about dryer vent maintenance.</p>
      {actions(more_link(ctx, '/faq/', 'View All FAQs'))}
    </div>
    {faq_list(ctx, h['faq'], 'home-faq')}
  </div>
</section>
{cta(ctx, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section services"><div class="wrap">{svc_grid(ctx, si['rows'], eager=2, level=2)}</div></section>
{ba_section(ctx, d)}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = '<div class="prose-block">%s%s</div>' % (''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']), check_list(ctx, s['why']['list']))
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why, cls='why')}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), 'process')}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]), more=more_link(ctx, '/services/', 'View All Services'))}
{cta(ctx, s['cta']['h2'], btn_label=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p']), 'area-cards') for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="zones">%s</dl>' % ''.join('<div class="block"><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="label"><span class="tag tag--lg">%s</span></p>' % esc(a['label']) if a['label'] else ''
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], extra=extra, btn_label=a['btn'] or 'Book Now', photo_title=a['label'] or 'Photo') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']), 'serve')}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + actions(book_link(ctx, a['why']['btn'] or 'Book Now')), cls='why')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']), 'map')}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']), cls='areas-sec')}
{cta(ctx, d['about']['cta']['h2'], btn_label=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], show_actions=False) + f'''
<section class="section"><div class="wrap">{card_grid(ctx, ax['cards'], eager=3, level=2, cls='cards--articles')}</div></section>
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
    related = ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(r['href']), esc(r['title']), ARROW) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], show_actions=False) + f'''
<div class="wrap article-layout">
  <article class="prose sheet">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="block fill-blue aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p>{actions(book_link(ctx, box['btn'] or 'Book Now'), call_link())}</div>
    {'<nav class="block fill-white aside-more" aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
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
    rows = '<dl class="details">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img'], photo_title='Staten Island, NY') + f'''
<section class="section"><div class="wrap">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</div></section>
<section class="section story"><div class="wrap"><div class="prose-block">{story}<p class="callout block fill-yellow"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + actions(book_link(ctx)), cls='why')}
{section(ab['details']['h2'], rows, cls='details-sec')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], show_actions=False) + f'''
<section class="section"><div class="wrap wrap--narrow">{faq_list(ctx, f['items'], 'faq')}</div></section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first=btn('Contact Us', ctx.url('/contact/'), 'btn--giant'))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], show_actions=False) + f'''
<section class="section"><div class="wrap"><div class="gallery">{figs}</div></div></section>
{ba_section(ctx, d)}
<dialog class="lightbox" aria-label="Photo"><div class="win"><div class="win-bar"><span class="win-dot dot-orange" aria-hidden="true"></span><span class="win-title">Photo</span><form method="dialog"><button class="menu-close" aria-label="Close">{CLOSE}</button></form></div>
  <div class="win-body"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""></div><div class="win-foot"><p></p></div></div></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = ext(r['rate']['btn'], r['rate']['href'], 'btn--giant')
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="section"><div class="wrap">{stat_list(r['stats'])}</div></section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), cls='map')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band_li = ''.join('<li class="tag tag--lg">%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    extra = f'''<p class="note">{esc(b['note'])}</p>
      <p class="rating-line">{stars()}<span>{esc(b['rating'])}</span></p>'''
    primary = btn(b['btn'], '', 'btn--lg', attrs=' data-demo-book')
    head_ = f'''<section class="phead fill-{TONES['booking']}">
  <div class="wrap phead-in">
    <div class="phead-copy">
      {crumbs(ctx, [('', 'Book Online')])}
      <h1>{esc(b['h1'])}</h1>
      <p class="lead">{esc(b['promise'])}</p>
      {actions(primary, call_link(cls='btn--white btn--lg'), ext('Chat on WhatsApp', b['wa'], 'btn--white btn--lg'))}
      {extra}
    </div>
    <ul class="trust block fill-white">{''.join('<li><span class="check-box" aria-hidden="true">%s</span><span>%s</span></li>' % (CHECK, esc(x)) for x in b['assurances'])}</ul>
  </div>
</section>'''
    body = head_ + f'''
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), 'process')}
{ba_section(ctx, d)}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), 'why')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="serving"><p>Proudly serving</p><ul class="tags">%s</ul></div>' % band_li, '',
         '<span class="rating-line"><b>%s</b>%s<span>%s</span></span>' % (esc(b['reviews']['score']), stars(), esc(b['reviews']['count'])), more=more_link(ctx, '/reviews/', 'Read all reviews'))}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), 'faq-narrow')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn_label=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div class="block fill-white"><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', show_actions=False) + f'''
<section class="section"><div class="wrap contact">
  <div class="block fill-white contact-form">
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
      <div class="field field--wide"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="5"></textarea></div>
      <button class="btn btn--lg" type="submit"><span class="btn-label">{esc(c['submit'])}</span>{ARROW}</button>
    </form>
  </div>
  <div class="contact-ways"><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</div></section>
{cta(ctx, c['skip'], btn_label=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], show_actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), 'process')}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), 'why')}
{cta(ctx, t['help']['h'], t['help']['p'], first=btn('Call ' + PHONE, TEL, 'btn--giant', icon='', lead=PHONE_ICO), show_call=False)}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="pills pills--links">%s</ul>' % ''.join('<li><a class="pill" href="%s"><span>%s</span>%s</a></li>' % (ctx.url(l['href']), esc(l['title']), ARROW) for l in n['popular']['links'])
    extra = '<p class="label"><span class="sticker sticker--tag">Error 404</span></p>'
    body = f'''<section class="phead fill-{TONES['notfound']}">
  <div class="wrap phead-in">
    <div class="phead-copy">
      {extra}
      <h1>{esc(n['h1'])}</h1>
      <p class="lead">{esc(n['sub'])}</p>
      {actions(btn('Back to Home', ctx.url('/'), 'btn--lg'), more_link(ctx, '/services/', 'View Services', 'btn--white btn--lg'))}
    </div>
  </div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn_label='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
