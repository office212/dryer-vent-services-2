"""FLASHLIGHT: the inspection. The visitor holds the light. Read DESIGN.md first: it names every component used here.

Tones: 'dark', 'lit', 'lit2'.
"""
import re
from kit import *

FONTS = ('https://fonts.googleapis.com/css2?family=Red+Hat+Display:wght@700..900&family=Red+Hat+Mono:wght@500'
         '&family=Red+Hat+Text:wght@400..700&display=swap')
THEME_COLOR = '#0b1730'
PAIR_LEAD = 'The same vent, as we found it and as we left it.'
ARROW = '<svg class="arrow" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.4" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
BACK = ARROW.replace('M4 12h15M13 6l6 6-6 6', 'M20 12H5M11 6l-6 6 6 6')
HANDSET = '<svg class="handset" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round" aria-hidden="true"><path d="M5 3.5h4l1.8 4.7-2.3 1.7a12 12 0 0 0 5.6 5.6l1.7-2.3 4.7 1.8v4c0 .8-.7 1.5-1.5 1.5A15.500 15.500 0 0 1 3.500 5c0-.8.7-1.5 1.500-1.500z"/></svg>'
STAR = '<svg viewBox="0 0 20 20" width="18" height="18" fill="currentColor" aria-hidden="true"><path d="M10 1.300l2.700 5.600 6.100.8-4.500 4.200 1.100 6.100L10 15l-5.400 3 1.100-6.100L1.200 7.700l6.100-.8z"/></svg>'
TICK = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="3.200" aria-hidden="true"><path d="M4.500 12.500l5 5 10-11"/></svg>'


# ------------------------------------------------------------------ shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real navigation, main, footer, scripts."""
    nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    js = "<script>document.documentElement.className='js'</script>\n"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, js)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="masthead">
  <a class="plate" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
  <nav class="site-nav" id="site-nav" aria-label="Main">
    <div class="nav-links">{nav}</div>
    <div class="nav-foot">{book_link(ctx, 'Book Online')}{call_link()}<a class="text-link" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></div>
  </nav>
  {call_link(PHONE, 'phone-link bar-phone')}
  {book_link(ctx, 'Book Now', 'button small')}
  <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-word">Menu</span><i aria-hidden="true"></i></button>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="footer-grid">
    <div class="footer-id"><a class="footer-plate" href="{ctx.url('/')}">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a><p>Staten Island, New York<br>Serving homes across the area</p></div>
    <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
    <div class="footer-touch"><h2>Get in touch</h2><ul>
      <li><a href="{TEL}">{PHONE}</a></li>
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


# ------------------------------------------------------------------ small parts
def book_link(ctx, label='Book Now', cls='button'):
    return '<a class="%s" href="%s">%s%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='phone-link'):
    return '<a class="%s" href="%s">%s<span>%s</span></a>' % (cls, TEL, HANDSET, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span><i>%s</i></a>' % (ctx.url(href), esc(label), ARROW)


def stars():
    return '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)


def tag(text, on=True, cls=''):
    """A mono label with a lamp: lit (Fixed, Clear) or unlit (Found, Restricted)."""
    return '<span class="tag %s"><i class="dot%s"></i>%s</span>' % (cls, '' if on else ' dot--off', esc(text))


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span aria-hidden="true">/</span> '.join(parts)


# ------------------------------------------------------------------ rooms
def room_head(title, lead='', extra=''):
    return '<div class="room-head"><h2>%s</h2>%s%s</div>' % (esc(title), '<p class="lead">%s</p>' % lead if lead else '', extra)


def room(body, tone, cls='', sid='', pool=False):
    """A full-width band. The wrap is its own side padding, so children sit straight on the grid."""
    return '<section class="room room--%s %s"%s>%s%s</section>' % (tone, cls, ' id="%s"' % sid if sid else '', '<i class="pool" aria-hidden="true"></i>' if pool else '', body)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', cls='', pre='', after=''):
    """Top of every inner page: breadcrumb, the page's h1 with a narrow beam aimed at it, intro line, photo under the torch."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    return f'''<section class="page-header {'has-photo ' if photo else ''}{cls}">
  <div class="page-title">{crumbs(ctx, trail)}
  <div class="lamp-line"><i class="ray" aria-hidden="true"></i>{pre}<h1>{esc(h1)}</h1></div>
  {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
  {extra}{act}</div>
  {'<figure class="page-photo wall"><span class="shade torch">%s</span></figure>' % ctx.img(photo, lazy=False) if photo else ''}
  {after}
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing band. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="button" type="button" data-demo-book>%s%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn)
    return f'''<section class="cta"{' id="%s"' % sid if sid else ''}>
  <i class="pool" aria-hidden="true"></i><i class="ray" aria-hidden="true"></i>
  <div class="cta-say"><h2>{esc(h2)}</h2>
  {'<p class="lead">%s</p>' % esc(p) if p else ''}</div>
  <div class="cta-do"><a class="big-phone" href="{TEL}" aria-label="Call {PHONE}">{PHONE}</a>
  <p class="actions">{first or b} <a class="text-link" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></p></div>
</section>'''


# ------------------------------------------------------------------ components
def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span><i class="lamp" aria-hidden="true"></i></summary><div class="answer">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True):
    """Found / Fixed: two prints of the same job. script.js steps through the 18 jobs (buttons, arrow keys, swipe)."""
    first, alt, n = d['ba'][0], d['ba_alt'], len(d['ba'])
    return f'''<div class="ba" data-pairs="{','.join(d['ba'])}">
  <div class="ba-prints wall">
    <figure class="ba-print ba-found"><span class="shade">{ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}</span><figcaption>{tag('Found', False)}</figcaption></figure>
    <figure class="ba-print ba-fixed">{ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}<figcaption>{tag('Fixed')}</figcaption></figure>
  </div>
  <div class="ba-step"><button type="button" class="round ba-prev" aria-label="Previous job">{BACK}</button>
    <span class="ba-count" aria-live="polite">Job 1 of {n}</span>
    <button type="button" class="round ba-next" aria-label="Next job">{ARROW}</button></div>
</div>'''


def review(r, cls=''):
    return '<figure class="review %s">%s<blockquote>%s</blockquote><figcaption><b>%s</b> <span>%s, Google</span></figcaption></figure>' % (
        cls, stars(), esc(r['text']), esc(reviewer(r)), esc(r['when']))


def stat_list(stats):
    """The readout. stats: (value, label) pairs, all real figures from the live site."""
    return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s<span>%s</span></li>' % (TICK, ctx.rich(i)) for i in items)


def step_list(items, status=False):
    """The inspection checklist. With status=True the header turns from Restricted to Clear once all boxes are ticked."""
    n = len(items)
    top = '<p class="sheet-top"><span>Airflow</span><span class="status"><span class="st-off">%s</span><span class="st-on">%s</span></span></p>' % (tag('Restricted', False), tag('Clear')) if status else ''
    return '<div class="panel sheet%s"><i class="spot" aria-hidden="true"></i>%s<ol class="steps">%s</ol></div>' % (' sheet--live' if status else '', top, ''.join(
        '<li><span class="box" aria-hidden="true">%s</span><div><h3>%s</h3><p>%s</p></div><span class="of">%d of %d</span></li>' % (TICK, esc(s['h']), esc(s['p']), i + 1, n) for i, s in enumerate(items)))


def point_grid(ctx, items):
    """The six services as inspection points: the first one large, five around it."""
    return '<div class="points wall">%s</div>' % ''.join(
        '<a class="panel point%s" href="%s"><i class="spot" aria-hidden="true"></i><span class="point-photo shade">%s</span><span class="point-text"><i class="dot" aria-hidden="true"></i><h3>%s</h3><span class="desc">%s</span></span></a>' % (
            ' point--lead' if i == 0 else '', ctx.url(c['href']), ctx.img(c['img']), esc(c['title']), esc(c['desc'])) for i, c in enumerate(items))


def area_groups(ctx, groups, skip=''):
    """Coverage: the twelve service areas in their two groups, a beacon at each."""
    out = ''
    for g in groups:
        links = ''.join('<li><a href="%s"><i class="dot" aria-hidden="true"></i><span>%s</span>%s</a></li>' % (ctx.url(c['href']), esc(c['title']), ARROW) for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div><h3>%s</h3><ul>%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), links)
    return '<div class="area-groups">%s</div>' % out


# ------------------------------------------------------------------ pages
def flashlight(ctx, d):
    """The signature: a dark photo, a round window with a bright copy of it, and the switch that shows the same vent cleaned."""
    a, before, after = d['ba_alt'], 'ba13-before.webp', 'ba13-after.webp'
    return f'''<div class="scene">
    <input class="lights" id="lights" type="checkbox" role="switch" aria-label="Lights on">
    <div class="stage" tabindex="0" role="group" aria-label="Flashlight. Move the light with the arrow keys.">
      {ctx.img({'src': before, 'alt': a['before']}, 'st-dark', False)}
      <i class="st-shade" aria-hidden="true"></i>
      <div class="beam" aria-hidden="true">{ctx.img({'src': before, 'alt': ''}, 'st-lit', False)}<i></i></div>
      {ctx.img({'src': after, 'alt': a['after']}, 'st-after', False)}
      <i class="st-fade" aria-hidden="true"></i>
    </div>
    <i class="halo" aria-hidden="true"></i>
    <span class="prompt" aria-hidden="true">Move the light</span>
    <div class="scene-bar"><span class="scene-tags" aria-hidden="true">{tag('Found', False, 'is-found')}{tag('Fixed', True, 'is-fixed')}</span>
      <label class="switch" for="lights"><span>Lights on</span><i aria-hidden="true"></i></label></div>
  </div>'''


def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    by = {reviewer(r): r for r in bk['reviews']['items']}
    score, count = rv['stats'][0], rv['stats'][1]
    rod = '<figure class="rod wall"><span class="shade torch">%s</span><figcaption>%s</figcaption></figure>' % next((ctx.img(f['img']), esc(f['cap'])) for f in d['gallery']['figs'] if f['img']['src'] == 'g-38.webp')
    body = f'''<section class="hero">
  {flashlight(ctx, d)}
  <div class="hero-copy">
    <h1>{esc(h['h1'])}</h1>
    <p class="lead">{esc(h['sub'])}</p>
    <p class="actions">{book_link(ctx)} {call_link()}</p>
  </div>
  <ul class="trust">{''.join('<li>%s</li>' % esc(t) for t in h['trust'])}</ul>
</section>
{room(room_head('What We Do', esc(si['sub']), more_link(ctx, '/services/', 'View All Services')) + point_grid(ctx, si['rows']), 'lit', 'r-services', 'services')}
{room(room_head('Before and After', PAIR_LEAD, more_link(ctx, '/gallery/', 'See more photos')) + before_after(ctx, d), 'dark', 'r-work', 'work', True)}
{room(room_head(cl['process']['h2'], esc(cl['process']['p'])) + step_list(cl['process']['steps'], True) + rod, 'dark', 'r-process', 'process')}
<section class="room room--lit r-about" id="about">
  <figure class="van"><span class="shade dusk">{ctx.img(ab['img'])}</span><figcaption>{esc(ab['card']['h3'])}. {esc(ab['card']['p'])}</figcaption></figure>
  <div class="about-say"><h2>{esc(ab['h1'])}</h2>
    <p class="lead">{ctx.rich(ab['story'][1])}</p>
    {check_list(ctx, ab['way']['list'])}
    {more_link(ctx, '/about/', 'More about us')}</div>
  {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
</section>
<section class="room room--lit2 r-reviews" id="reviews">
  <div class="score"><h2>Customer Reviews</h2>
    <p class="score-line"><b>{esc(score[0])}</b><span>{stars()}<span>{esc(count[0])} {esc(count[1])}</span></span></p>
    {more_link(ctx, '/reviews/', 'Read All Reviews')}</div>
  {review(by['Regina Iannizzotto'], 'review--large')}
  {review(by['jacob kasirer'])}{review(by['Hindy Garfinkel'])}
</section>
{room('<i class="ray" aria-hidden="true"></i>' + room_head(ai['h1'], esc(ai['sub'])) + area_groups(ctx, ai['groups']), 'dark', 'r-areas', 'areas', True)}
{room(room_head('Frequently Asked Questions', 'Common questions about dryer vent maintenance.', more_link(ctx, '/faq/', 'View All FAQs')) + faq_list(ctx, h['faq'], 'home-faq'), 'lit', 'r-faq', 'faq')}
{cta(ctx, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, h['meta'], body, '/')


# ------------------------------------------------------------------ inner page components
def findings(ctx, items, cls=''):
    """Reasons to scan: '<strong>Name:</strong> text' becomes a lit heading and its line."""
    out = ''
    for it in items:
        m = re.match(r'\s*<strong>(.*?):?</strong>:?\s*(.*)', it, re.S)
        out += '<li>%s</li>' % ('<h3>%s<span class="vh">:</span></h3> <p>%s</p>' % (ctx.rich(m.group(1)), ctx.rich(m.group(2))) if m else '<p>%s</p>' % ctx.rich(it))
    return '<ul class="finds %s">%s</ul>' % (cls, out)


def stops(items):
    """A line of light with a beacon at every step."""
    return '<ol class="stops">%s</ol>' % ''.join('<li><i class="dot" aria-hidden="true"></i><h3>%s</h3><p>%s</p></li>' % (esc(s['h']), esc(s['p'])) for s in items)


# the real job that shows each service best (see IMAGES.md)
PROOF = {'cleaning': 1, 'repairs': 4, 'installations': 5, 'inspection': 9, 'bird-nest': 7, 'bird-guard': 8}


def proof(ctx, n):
    """One Found / Fixed pair, edge to edge."""
    def side(kind, label, on):
        return '<figure><span class="shade">%s</span><figcaption>%s</figcaption></figure>' % (ctx.img({'src': 'ba%02d-%s.webp' % (n, kind), 'alt': 'Job %d, %s' % (n, kind)}), tag(label, on))
    return '<div class="proof wall">%s%s</div>' % (side('before', 'Found', False), side('after', 'Fixed', True))


def other_services(ctx, d, slug):
    rows = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % slug)]
    return '<ul class="others wall">%s</ul>' % ''.join('<li><a href="%s"><span class="shade">%s</span><strong>%s</strong>%s</a></li>' % (
        ctx.url(r['href']), ctx.img(r['img']), esc(r['title']), ARROW) for r in rows)


def fallback_area(a):
    return a['h1'].split(' in ')[-1]


# ------------------------------------------------------------------ inner pages
def page_services(ctx, d):
    si = d['services_index']
    rows = ''.join('<li><a href="%s"><span class="shade">%s</span><span class="insp-say"><h2>%s</h2><span class="desc">%s</span></span>%s</a></li>' % (
        ctx.url(r['href']), ctx.img(r['img'], lazy=i > 1), esc(r['title']), esc(r['desc']), ARROW) for i, r in enumerate(si['rows']))
    views = ''.join(ctx.img({**r['img'], 'alt': ''}, 'on' if i == 0 else '', lazy=i > 0) for i, r in enumerate(si['rows']))
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
{room('<div class="viewer" aria-hidden="true">%s</div><ol class="insp">%s</ol>' % (views, rows), 'lit', 'r-insp')}
{room(room_head('Before and After', PAIR_LEAD, more_link(ctx, '/gallery/', 'See more photos')) + before_after(ctx, d), 'dark', 'r-work', '', True)}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """Lit: the reasons, to be scanned. Dark: the work, with a real pair. Lit: the other five. Then the call to action."""
    why = '<div class="why-say"><h2>%s</h2>%s</div>' % (esc(s['why']['h2']), ''.join('<p class="lead">%s</p>' % ctx.rich(p) for p in s['why']['p']))
    body = page_header(ctx, [('/services/', 'Services')], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{room(why + findings(ctx, s['why']['list']), 'lit', 'r-why')}
{room(room_head(s['process']['h2'], esc(s['process']['p'])) + stops(s['process']['steps']) + proof(ctx, PROOF.get(s['slug'], 13)), 'dark', 'r-run', '', True)}
{room(room_head(d['services_index']['h1'], '', more_link(ctx, '/services/', 'View All Services')) + other_services(ctx, d, s['slug']), 'lit2', 'r-others')}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/')


def windows(ctx, cards, eager=0):
    """A facade: each area is a window; the light crosses all of them at once."""
    return '<ul class="windows wall">%s</ul>' % ''.join('<li><a href="%s"><span class="shade">%s</span><strong><i class="dot" aria-hidden="true"></i>%s</strong><span class="desc">%s</span></a></li>' % (
        ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc'])) for i, c in enumerate(cards))


def page_areas(ctx, d):
    ai = d['areas_index']
    ny, nj = ai['groups']
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + f'''
{room(room_head(ny['h2'], esc(ny['p'])) + windows(ctx, ny['cards'], 3), 'dark', 'r-zone r-zone--ny')}
{room(room_head(nj['h2'], esc(nj['p'])) + windows(ctx, nj['cards']), 'lit', 'r-zone r-zone--nj')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """Lit: every place name, set large. Dark: the reasons beside the unlit map window. Lit: the other eleven areas."""
    zones = '<div class="zones">%s</div>' % ''.join('<div><h3>%s</h3><ul>%s</ul></div>' % (esc(z['name']), ''.join('<li>%s</li>' % esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="badge">%s</p>' % tag(a['label']) if a['label'] else ''
    photo = a['photo'] if isinstance(a['photo'], dict) else {'src': a['photo'], 'alt': fallback_area(a)}
    btn = a['btn'] or 'Book Now'
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', fallback_area(a))], a['h1'], a['sub'], photo=photo, extra=extra, btn=btn) + f'''
{room(room_head(a['serve']['h2'], esc(a['serve']['p'])) + zones, 'lit', 'r-serve')}
<section class="room room--dark r-local"><i class="pool" aria-hidden="true"></i>
  <div class="local-why"><h2>{esc(a['why']['h3'])}</h2>{findings(ctx, a['why']['list'], 'finds--dark')}<p class="actions">{book_link(ctx, a['why']['btn'] or 'Book Now')} {call_link()}</p></div>
  <div class="local-map"><h2>{esc(a['map']['h2'])}</h2><p class="lead">{esc(a['map']['p'])}</p><div class="map-pane"><i class="dot" aria-hidden="true"></i>{ctx.embed(a['map']['src'], 'Map of the coverage area')}</div></div>
</section>
{room(room_head(d['areas_index']['h1'], '', more_link(ctx, '/areas/', 'All service areas')) + area_groups(ctx, d['areas_index']['groups'], skip=a['slug']), 'lit2', 'r-near')}
{cta(ctx, d['about']['cta']['h2'], btn=btn)}'''
    return layout(ctx, a['meta'], body, '/areas/')


# The 28 articles sorted into five shelves. The shelf names are interface wording; every card is the live site's own.
SHELVES = [
    ('signs', 'Warning signs', 'lit', ['warnings', 'hot-room', 'exterior-signs', 'condensation', 'towels-vs-shirts', 'burning-smell']),
    ('hazards', 'Fire and gas', 'dark', ['unattended', 'gas', 'stacked', 'diy-trap', 'vent-covers', 'birds', 'winter-hazards']),
    ('upkeep', 'Lint and upkeep', 'lit2', ['how-often', 'lint-trap', 'dryer-sheets', 'pets', 'large-family', 'summer']),
    ('costs', 'Bills and repairs', 'dark', ['energy', 'thermal-fuse', 'clothes-damage', 'new-dryers', 'insurance']),
    ('home', 'Your home', 'lit', ['older-homes', 'air', 'moving', 'local-advantage']),
]


def shelf(ctx, cards, eager=False):
    first, rest = cards[0], cards[1:]
    lead = '<a class="story-lead" href="%s"><span class="shade">%s</span><h3>%s</h3><span class="desc">%s</span></a>' % (ctx.url(first['href']), ctx.img(first['img'], lazy=not eager), esc(first['title']), esc(first['desc']))
    rows = ''.join('<li><a href="%s"><span class="shade">%s</span><span><h3>%s</h3><span class="desc">%s</span></span></a></li>' % (ctx.url(c['href']), ctx.img(c['img']), esc(c['title']), esc(c['desc'])) for c in rest)
    return '<div class="shelf wall">%s<ul>%s</ul></div>' % (lead, rows)


def page_articles(ctx, d):
    ax = d['articles_index']
    by = {c['href'].strip('/').split('/')[-1]: c for c in ax['cards']}
    shelves = [(sid, name, tone, [by.pop(s) for s in slugs if s in by]) for sid, name, tone, slugs in SHELVES]
    shelves[-1][3].extend(by.values())        # an article added later still shows
    jump = '<nav class="jump" aria-label="Topics">%s</nav>' % ''.join('<a href="#%s">%s<b>%d</b></a>' % (sid, name, len(c)) for sid, name, _, c in shelves)
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False, extra=jump)
    body += ''.join(room('<h2>%s</h2>' % name + shelf(ctx, c, i == 0), tone, 'r-shelf%s' % (' r-shelf--flip' if i % 2 else ''), sid) for i, (sid, name, tone, c) in enumerate(shelves))
    return layout(ctx, ax['meta'], body + cta(ctx, d['about']['cta']['h2']), '/articles/')


def page_article(ctx, d, a):
    """Read on paper: the first picture bridges dark and light, the outline keeps the place, the measure is 34em."""
    def fig(b, cls='', lazy=True):
        return '<figure class="%s">%s<figcaption>%s</figcaption></figure>' % (cls, ctx.img(b['img'], lazy=lazy), esc(b['img']['alt']))
    parts, toc, top = [], [], ''
    for b in a['blocks']:
        t = b['t']
        if t == 'img':
            if not top:
                top = fig(b, 'article-top', False)
            else:
                parts.append(fig(b))
        elif t in ('h2', 'h3'):
            sid = 'part-%d' % (len(toc) + 1)
            if t == 'h2':
                toc.append('<li><a href="#%s">%s</a></li>' % (sid, esc(plain(b['html']))))
            parts.append('<%s%s>%s</%s>' % (t, ' id="%s"' % sid if t == 'h2' else '', ctx.rich(b['html']), t))
        elif t == 'p':
            parts.append('<p>%s</p>' % ctx.rich(b['html']))
        elif t in ('ul', 'ol'):
            parts.append('<%s>%s</%s>' % (t, ''.join('<li>%s</li>' % ctx.rich(i) for i in b['items']), t))
        elif t == 'quote':
            parts.append('<blockquote>%s</blockquote>' % ctx.rich(b['html']))
    box = a['box'] or {'h3': 'Book Now', 'p': '', 'btn': 'Book Now'}
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    by = {c['href']: c for c in d['articles_index']['cards']}
    rel = ''.join('<a href="%s">%s<h3>%s</h3></a>' % (ctx.url(r['href']), '<span class="shade">%s</span>' % ctx.img(by[r['href']]['img']) if r['href'] in by else '', esc(r['title'])) for r in a['related'])
    h1 = a['h1'].replace(' ?', '\u00a0?')
    body = page_header(ctx, [('/articles/', 'Articles')], h1, a['lead'], actions=False, cls='page-header--article') + f'''
<div class="read" aria-hidden="true"><i></i></div>
<div class="article-layout">{top}
  <nav class="toc" aria-label="In this article"><p>In this article</p><ol>{''.join(toc)}</ol></nav>
  <article class="prose">{''.join(parts)}
    <div class="panel aside-box"><i class="spot" aria-hidden="true"></i><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
  </article>
</div>
{room(room_head('Keep Reading', '', more_link(ctx, '/articles/', 'All articles')) + '<div class="keep wall">%s</div>' % rel, 'lit2', 'r-keep') if rel else ''}
{cta(ctx, fin['h2'], fin['p'])}'''
    return layout(ctx, a['meta'], body, '/articles/')


def page_about(ctx, d):
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return '<i class="vh"> · </i>'.join('<span>%s</span>' % esc(x) for x in v.split(' · '))
    rows = '<dl class="details">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    st = ab['story']
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img'], cls='page-header--van') + f'''
<section class="room room--lit r-story">
  <p class="statement">{ctx.rich(st[1])}</p>
  <div class="story"><p>{ctx.rich(st[0])}</p><p>{ctx.rich(st[2])}</p><p>{ctx.rich(st[3])}</p></div>
  <p class="callout"><strong>{esc(ab['card']['h3'])}</strong> <span>{esc(ab['card']['p'])}</span></p>
</section>
<section class="room room--dark r-way"><i class="pool" aria-hidden="true"></i>
  <div class="way-head"><h2>{esc(ab['way']['h2'])}</h2><p class="actions">{book_link(ctx)}</p></div>
  <ul class="way">{''.join('<li><span class="box" aria-hidden="true">%s</span><span>%s</span></li>' % (TICK, ctx.rich(i)) for i in ab['way']['list'])}</ul>
  {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
</section>
{room('<h2>%s</h2>' % esc(ab['details']['h2']) + rows, 'lit2', 'r-details')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    ask = f'''<aside class="ask"><h2>{esc(f['cta']['h2'])}</h2><p>{esc(f['cta']['p'])}</p>
  <p class="actions">{call_link()}<a class="button" href="{ctx.url('/contact/')}">Contact Us{ARROW}</a></p></aside>'''
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
{room(faq_list(ctx, f['items'], 'faq') + ask, 'lit', 'r-answers')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, f['meta'], body, '/faq/')


# the gallery wall: which photos (in page order) are hung large, and which are landscape
BIG, WIDE = (0, 11, 24), (2, 17, 36)


def page_gallery(ctx, d):
    """44 real job photos, each with a caption, on one dark wall. script.js opens them in the <dialog>."""
    g = d['gallery']
    n = len(g['figs'])
    figs = ''.join('<li%s><button type="button" class="shot" aria-label="Open photo: %s"><span class="shade">%s</span><span class="cap">%s</span></button></li>' % (
        ' class="big"' if i in BIG else ' class="wide"' if i in WIDE else '', esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False, extra='<p class="jump"><a href="#pairs">Before and After</a></p>') + f'''
<section class="room room--dark r-wall"><ul class="gallery wall">{figs}</ul></section>
{room(room_head('Before and After', PAIR_LEAD) + before_after(ctx, d), 'lit', 'r-work', 'pairs')}
<dialog class="lightbox" aria-label="Photo"><div class="lb-stage"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt="" width="720" height="1559"></div>
  <div class="lb-bar"><p class="lb-cap" aria-live="polite"></p><span class="lb-count">1 of {n}</span>
  <button type="button" class="round lb-prev" aria-label="Previous photo">{BACK}</button><button type="button" class="round lb-next" aria-label="Next photo">{ARROW}</button>
  <form method="dialog"><button class="button small">Close</button></form></div></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    items = bk['reviews']['items']
    rate = '<a class="button" href="%s" target="_blank" rel="noopener">%s%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub'], after=stat_list(r['stats']), cls='page-header--score') + f'''
{room(room_head(bk['reviews']['h2'], esc(bk['reviews']['p'])) + review(items[0], 'review--large') + '<div class="quotes">%s</div>' % ''.join(review(i) for i in items[1:]), 'lit', 'r-quotes')}
{room(room_head(r['h2']) + ctx.embed(r['iframe'], 'Live Google reviews'), 'dark', 'r-live')}
<section class="room room--lit2 r-rate"><div><h2>{esc(r['rate']['text'][0])}</h2><p class="lead">{esc(r['rate']['text'][1])}</p></div><p>{stars()}{rate}</p></section>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The one page where the lights are on from the start. Its main button must stay <button data-demo-book>."""
    b = d['booking']
    first, rest = b['reviews']['items'][0], b['reviews']['items'][1:]
    band = '<p class="band">%s</p>' % ctx.rich(b['band'])
    body = f'''<section class="room room--lit r-book">
  <div class="book-say">{crumbs(ctx, [('', 'Book Online')])}
    <h1>{esc(b['h1'])}</h1>
    <p class="lead">{esc(b['promise'])}</p>
    <p class="actions"><button class="button button--big" type="button" data-demo-book>{esc(b['btn'])}{ARROW}</button></p>
    <p class="actions book-alt">{call_link()} <a class="text-link" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
    <p class="note">{esc(b['note'])}</p>
    <p class="rated">{stars()} <span>{esc(b['rating'])}</span></p></div>
  <div class="book-how"><h2>{esc(b['steps']['h2'])}</h2><p>{esc(b['steps']['p'])}</p>{step_list(b['steps']['items'])}</div>
  <ul class="assure">{''.join('<li>%s<span>%s</span></li>' % (TICK, esc(x)) for x in b['assurances'])}</ul>
</section>
<section class="room room--dark r-incl"><i class="pool" aria-hidden="true"></i>
  <div class="incl-say">{room_head(b['included']['h2'], esc(b['included']['p']))}{check_list(ctx, b['included']['items'])}<p class="note">{esc(b['included']['note'])}</p></div>
  {before_after(ctx, d)}
</section>
{room('<div class="score"><h2>%s</h2><p class="score-line"><b>%s</b><span>%s<span>%s</span></span></p><p>%s</p>%s%s</div>' % (esc(b['reviews']['h2']), esc(b['reviews']['score']), stars(), esc(b['reviews']['count']), esc(b['reviews']['p']), more_link(ctx, '/reviews/', 'Read all reviews'), band) + '<div class="quote-rail" tabindex="0" role="region" aria-label="Reviews">%s</div>' % ''.join(review(i) for i in [first] + rest), 'lit2', 'r-neighbors')}
{room(room_head(b['faq']['h2'], esc(b['faq']['p'])) + faq_list(ctx, b['faq']['items'], 'booking-faq'), 'lit', 'r-faq')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """A door left open: the ways to reach us in the dark half, the form in the lit half. Every field, label and id is the live one."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = f'''<section class="contact">
  <div class="page-header contact-dark">
    <div class="page-title">{crumbs(ctx, [('', 'Contact')])}<div class="lamp-line"><i class="ray" aria-hidden="true"></i><h1>{esc(c['h1'])}</h1></div></div>
    <div class="reach"><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
  </div>
  <div class="room room--lit contact-lit">
    <h2>{esc(c['form_h2'])}</h2><p class="lead">{esc(c['form_note'])}</p>
    <form class="form" id="contact-form" novalidate>
      <div class="field field--full"><label for="name">Full Name *</label><input id="name" name="name" type="text" autocomplete="name" required></div>
      <div class="field"><label for="email">Email *</label><input id="email" name="email" type="email" autocomplete="email" required></div>
      <div class="field"><label for="zip">ZIP code *</label><input id="zip" name="zip" type="text" inputmode="numeric" autocomplete="postal-code" required></div>
      <div class="field"><label for="phone">Phone *</label><input id="phone" name="phone" type="tel" autocomplete="tel" required></div>
      <div class="field"><label for="phone2">Confirm Phone *</label><input id="phone2" name="phone2" type="tel" autocomplete="tel" required></div>
      <fieldset class="field--full"><legend>Which service do you need? (select at least one) *</legend><div class="picks">
        <label><input type="checkbox" id="svc-cleaning" name="service" value="cleaning"> <i class="box" aria-hidden="true">{TICK}</i><span>Dryer Vent Cleaning</span></label>
        <label><input type="checkbox" id="svc-repair" name="service" value="repair"> <i class="box" aria-hidden="true">{TICK}</i><span>Repair</span></label>
        <label><input type="checkbox" id="svc-install" name="service" value="install"> <i class="box" aria-hidden="true">{TICK}</i><span>New Installation</span></label></div>
      </fieldset>
      <div class="field field--full"><label for="message">How can we help? (optional)</label><textarea id="message" name="message" rows="5"></textarea></div>
      <button class="button button--big" type="submit">{esc(c['submit'])}{ARROW}</button>
    </form>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False, cls='page-header--thanks', pre='<span class="box done" aria-hidden="true">%s</span>' % TICK) + f'''
{room(room_head(t['next']['h2'], esc(t['next']['p'])) + stops(t['next']['steps']), 'lit', 'r-run')}
{room(room_head(t['tips']['h2'], esc(t['tips']['p'])) + findings(ctx, t['tips']['items'], 'finds--dark finds--three'), 'dark', 'r-tips', '', True)}
{room('<div><h2>%s</h2><p class="lead">%s</p></div><p><a class="button" href="%s">Call %s%s</a></p>' % (esc(t['help']['h']), esc(t['help']['p']), TEL, PHONE, ARROW), 'lit2', 'r-rate')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    """A dark duct with 404 on its wall. The light finds the number; everything that matters is readable without it."""
    n = d['notfound']
    four = 'M150 20L20 215V262H150V330H206V262H240V214H206V20ZM150 104V214H78Z'
    rings = ''.join('<circle cx="370" cy="175" r="%d"/>' % r for r in (156, 134, 114, 96, 80, 66))
    art = '<svg viewBox="0 0 740 350" aria-hidden="true"><path fill-rule="evenodd" d="%s"/><g>%s</g><path fill-rule="evenodd" transform="translate(490)" d="%s"/></svg>' % (four, rings, four)
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a href="%s"><i class="dot" aria-hidden="true"></i>%s</a></li>' % (ctx.url(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="page-header lost">
  <div class="lost-art wall" aria-hidden="true"><div class="lost-dark">{art}</div><div class="lost-lit">{art}</div><span class="prompt">Move the light</span></div>
  <div class="page-title"><p class="badge">{tag('Error 404', False)}</p>
  <h1>{esc(n['h1'])}</h1>
  <p class="lead">{esc(n['sub'])}</p>
  <p class="actions"><a class="button" href="{ctx.url('/')}">Back to Home{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p></div>
</section>
{room(room_head(n['popular']['h2'], esc(n['popular']['p'])) + links, 'lit', 'r-popular')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
