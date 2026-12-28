"""FLASHLIGHT: the inspection. The visitor holds the light. Read DESIGN.md first: it names every component used here.

Tones: 'dark', 'lit', 'lit2'. A section without a tone gets one from layout(), so that rooms always alternate.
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
    # rooms without a tone of their own alternate: lit, dark, lit2, dark ...
    body = body.replace('class="section', 'class="room room--auto')
    order, n = ['lit', 'dark', 'lit2', 'dark'], [0]

    def tone(_):
        n[0] += 1
        return 'room--' + order[(n[0] - 1) % 4]
    body = re.sub('room--auto', tone, body)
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


def room(body, tone='auto', cls='', sid='', pool=False):
    """A full-width band. The wrap is its own side padding, so children sit straight on the grid."""
    return '<section class="room room--%s %s"%s>%s%s</section>' % (tone, cls, ' id="%s"' % sid if sid else '', '<i class="pool" aria-hidden="true"></i>' if pool else '', body)


def section(title, body, sid='', lead='', cls='', tone='auto'):
    return room(room_head(title, lead) + body, tone, cls, sid)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra=''):
    """Top of every inner page: breadcrumb, the page's h1 (a narrow beam crosses it once), intro line, photo."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    return f'''<section class="page-header{' has-photo' if photo else ''}">
  <i class="sweep" aria-hidden="true"></i>
  <div class="page-title">{crumbs(ctx, trail)}
  <h1>{esc(h1)}</h1>
  {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
  {extra}{act}</div>
  {'<figure class="page-photo">%s</figure>' % ctx.img(photo, lazy=False) if photo else ''}
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing band. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="button" type="button" data-demo-book>%s%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn)
    return f'''<section class="cta"{' id="%s"' % sid if sid else ''}>
  <i class="pool" aria-hidden="true"></i>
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
  <div class="ba-prints">
    <figure class="ba-print ba-found">{ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}<figcaption>{tag('Found', False)}</figcaption></figure>
    <figure class="ba-print ba-fixed">{ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}<figcaption>{tag('Fixed')}</figcaption></figure>
  </div>
  <div class="ba-step"><button type="button" class="round ba-prev" aria-label="Previous job">{BACK}</button>
    <span class="ba-count" aria-live="polite">Job 1 of {n}</span>
    <button type="button" class="round ba-next" aria-label="Next job">{ARROW}</button></div>
</div>'''


def review(r, cls=''):
    return '<figure class="review %s">%s<blockquote>%s</blockquote><figcaption><b>%s</b> <span>%s, Google</span></figcaption></figure>' % (
        cls, stars(), esc(r['text']), esc(reviewer(r)), esc(r['when']))


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page)."""
    return '<div class="reviews">%s</div>' % ''.join(review(r) for r in (rev['items'][:limit] if limit else rev['items']))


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
    return '<div class="points">%s</div>' % ''.join(
        '<a class="panel point%s" href="%s"><i class="spot" aria-hidden="true"></i><span class="point-photo shade">%s</span><span class="point-text"><i class="dot" aria-hidden="true"></i><h3>%s</h3><span class="desc">%s</span></span></a>' % (
            ' point--lead' if i == 0 else '', ctx.url(c['href']), ctx.img(c['img']), esc(c['title']), esc(c['desc'])) for i, c in enumerate(items))


def card_grid(ctx, items, eager=0):
    """Cards with photo, title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="panel card" href="%s"><i class="spot" aria-hidden="true"></i><span class="card-photo shade">%s</span><strong>%s</strong><span class="desc">%s</span></a>' % (ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']))
        for i, c in enumerate(items))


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
    rod = '<figure class="rod">%s<figcaption>%s</figcaption></figure>' % next((ctx.img(f['img']), esc(f['cap'])) for f in d['gallery']['figs'] if f['img']['src'] == 'g-38.webp')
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
  <figure class="van">{ctx.img(ab['img'])}<figcaption>{esc(ab['card']['h3'])}. {esc(ab['card']['p'])}</figcaption></figure>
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
{room(room_head(ai['h1'], esc(ai['sub'])) + area_groups(ctx, ai['groups']), 'dark', 'r-areas', 'areas', True)}
{room(room_head('Frequently Asked Questions', 'Common questions about dryer vent maintenance.', more_link(ctx, '/faq/', 'View All FAQs')) + faq_list(ctx, h['faq'], 'home-faq'), 'lit', 'r-faq', 'faq')}
{cta(ctx, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section">{card_grid(ctx, si['rows'], eager=3)}</section>
{section('Before and After', before_after(ctx, d), '', PAIR_LEAD)}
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
    zones = '<dl class="zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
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
<section class="section">{card_grid(ctx, ax['cards'], eager=3)}</section>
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
<div class="article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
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
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="section">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</section>
<section class="section story">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx))}
{section(ab['details']['h2'], rows)}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="section">{faq_list(ctx, f['items'], 'faq')}</section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="button" href="%s">Contact Us%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="section"><div class="gallery">{figs}</div></section>
{section('Before and After', before_after(ctx, d), '', PAIR_LEAD)}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="button small">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="button" href="%s" target="_blank" rel="noopener">%s%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="section">{stat_list(r['stats'])}</section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header">
  {crumbs(ctx, [('', 'Book Online')])}
  <h1>{esc(b['h1'])}</h1>
  <p class="lead">{esc(b['promise'])}</p>
  <p class="actions"><button class="button" type="button" data-demo-book>{esc(b['btn'])}{ARROW}</button> {call_link()} <a class="phone-link" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
  <p class="note">{esc(b['note'])}</p>
  <p class="note">{stars()} {esc(b['rating'])}</p>
  <ul class="trust">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', before_after(ctx, d), '', PAIR_LEAD)}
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
<section class="section contact">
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
      <button class="button" type="submit">{esc(c['submit'])}{ARROW}</button>
    </form>
  </div>
  <div><h2>Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']))}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="button" href="%s">Call %s%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="page-header">
  <p class="label">Error 404</p>
  <h1>{esc(n['h1'])}</h1>
  <p class="lead">{esc(n['sub'])}</p>
  <p class="actions"><a class="button" href="{ctx.url('/')}">Back to Home{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
