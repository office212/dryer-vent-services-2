"""KINETIC: type that moves like air. The system is described in DESIGN.md.

Fitted type: script.js looks for data-wind (letters react), .fit (a word filled to its box), .wall (rows filled edge to edge).
"""
import re

from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Anybody:wdth,wght@50..150,100..900&family=Instrument+Sans:wght@400..700&display=swap'
THEME_COLOR = '#f4f2ec'
MENU_ROWS = [['/services/'], ['/areas/'], ['/gallery/'], ['/reviews/'], ['/articles/'], ['/about/'], ['/faq/', '/contact/']]
CHEVRON = '<svg viewBox="0 0 24 24" width="24" height="24" fill="none" stroke="currentColor" stroke-width="2.5" aria-hidden="true"><path d="%s"/></svg>'
PREV, NEXT = CHEVRON % 'M15 4l-8 8 8 8', CHEVRON % 'M9 4l8 8-8 8'


# ------------------------------------------------------------------ pieces used on many pages
def label(text):
    """A button label that can widen without moving anything: the ghost in ::after reserves the wide width."""
    return '<span class="btn-t" data-t="%s">%s</span>' % (esc(text), esc(text))


def wall(ctx, rows, current='', cls=''):
    """rows: lists of (href, name). Each row is filled edge to edge with the width axis."""
    return '<div class="wall %s">%s</div>' % (cls, ''.join('<div class="wall-row">%s</div>' % ''.join(
        '<a class="k" href="%s"%s>%s</a>' % (ctx.url(h), ' aria-current="page"' if h == current else '', esc(n)) for h, n in row) for row in rows))


def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real navigation, phone menu, main, footer, scripts."""
    names = dict(NAV)
    nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    menu = wall(ctx, [[(h, names[h]) for h in row] for row in MENU_ROWS], current)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    js = "<script>document.documentElement.className='js'</script>\n"
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, js)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
  <nav class="top-nav" aria-label="Main">{nav}</nav>
  <a class="top-phone" href="{TEL}">{PHONE}</a>
  {book_link(ctx, 'Book', 'btn btn-s')}
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span>Menu</span><i aria-hidden="true"></i></button>
</header>
<div class="menu" id="menu">
  <nav aria-label="Menu">{menu}</nav>
  <div class="menu-foot"><a class="menu-tel k" href="{TEL}">{PHONE}</a>{book_link(ctx, 'Book Now')}</div>
</div>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="foot-grid">
    <div class="foot-id"><a class="plate" href="{ctx.url('/')}">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a><p>Staten Island, New York<br>Serving homes across the area</p></div>
    <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
    <div class="foot-touch"><h2>Get in touch</h2><ul>
      <li><a class="foot-tel k" href="{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
  </div>
  <div class="foot-base"><p>© 2026 Dryer Vent Services. All rights reserved.</p><p>Cleaning - Repairs - Installations</p>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></div>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


def book_link(ctx, text='Book Now', cls='btn'):
    return '<a class="%s" href="%s">%s</a>' % (cls, ctx.url('/booking/'), label(text))


def call_link(text='Call ' + PHONE, cls='btn btn-o'):
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, label(text))


def more_link(ctx, href, text):
    return '<a class="more" href="%s">%s</a>' % (ctx.url(href), esc(text))


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % '<span aria-hidden="true">/</span>'.join(parts)


def title(h1):
    """An inner page title: script.js breaks it into lines and fits each one to the full width."""
    n = len(h1)
    return '<h1 class="title k %s" data-wind>%s</h1>' % ('t-s' if n <= 12 else 't-m' if n <= 46 else 't-l', esc(h1))


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra=''):
    """Top of every inner page: breadcrumb, the fitted h1, then the intro line and actions beside the photo where there is one."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    fig = '<figure class="head-photo">%s</figure>' % ctx.img(photo, lazy=False) if photo else ''
    side = '<div class="head-text">%s%s%s</div>' % (extra, '<p class="lead">%s</p>' % esc(sub) if sub else '', act) if (sub or extra or act) else ''
    return f'''<section class="head{' has-photo' if photo else ''}">
  {crumbs(ctx, trail)}
  {title(h1)}
  {'<div class="head-row">%s%s</div>' % (side, fig) if side or fig else ''}
</section>'''


def section(h2, body, sid='', lead='', cls=''):
    """h2 and its line in the left columns, content in the right ones. cls='wide' puts the content underneath, full width."""
    return f'''<section class="sec {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="sec-h"><h2>{esc(h2)}</h2>{'<p class="lead">%s</p>' % lead if lead else ''}</div>
  <div class="sec-b">{body}</div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing call to action. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="btn" type="button" data-demo-book>%s</button>' % label(btn)) if demo_book else book_link(ctx, btn)
    return f'''<section class="cta"{' id="%s"' % sid if sid else ''}>
  <div class="cta-top"><h2>{esc(h2)}</h2>
  <div>{'<p class="lead">%s</p>' % esc(p) if p else ''}
  <p class="actions">{first or b} <a class="btn btn-o" href="{WA}" target="_blank" rel="noopener">{label('Chat on WhatsApp')}</a></p></div></div>
  <a class="cta-tel k" href="{TEL}" aria-label="Call {PHONE}" data-wind data-lines="{PHONE}">{PHONE}</a>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span class="k">%s</span><i aria-hidden="true"></i></summary><div class="answer">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True):
    """Before/after over the 18 real jobs. The two words share one line and trade width with the divider."""
    first = d['ba'][0]
    alt = d['ba_alt']
    n = len(d['ba'])
    return f'''<figure class="ba" data-pairs="{','.join(d['ba'])}">
  <div class="ba-words k" aria-hidden="true"><span>Before</span><span>After</span></div>
  <div class="ba-view">
    {ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}
    {ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}
    <input type="range" min="0" max="100" value="50" step="0.5" aria-label="Slide between the before and after photo">
    <span class="ba-bar" aria-hidden="true"><i></i></span>
  </div>
  <figcaption class="pager"><span class="ba-count" aria-live="polite">Job 1 of {n}</span>
    <button type="button" class="ba-prev" aria-label="Previous job">{PREV}</button><button type="button" class="ba-next" aria-label="Next job">{NEXT}</button></figcaption>
</figure>'''


def quote(r):
    return '<figure class="quote"><blockquote>%s</blockquote><figcaption><b>%s</b> <span>%s on Google</span></figcaption></figure>' % (
        esc(r['text']), esc(reviewer(r)), esc(r['when']))


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page), all open."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="reviews">%s</div>' % ''.join(quote(r) for r in items)


def quote_strip(items):
    """Reviews set large, one at a time, in a strip that swipes."""
    return f'''<div class="quotes"><div class="quotes-strip" tabindex="0" role="group" aria-label="Reviews">{''.join(quote(r) for r in items)}</div>
  <div class="pager"><span class="q-count" aria-live="polite">Review 1 of {len(items)}</span><button type="button" class="q-prev" aria-label="Previous review">{PREV}</button><button type="button" class="q-next" aria-label="Next review">{NEXT}</button></div></div>'''


def stat_list(stats):
    """stats: (value, label) pairs. One height; each figure is fitted to its own column."""
    return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd class="k fit">%s</dd></div>' % (esc(lab), esc(value)) for value, lab in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def step_list(items):
    return '<ol class="steps">%s</ol>' % ''.join('<li%s><b class="num k" aria-hidden="true">%d</b><div><h3>%s</h3><p>%s</p></div></li>' % (
        ' class="on"' if i == 0 else '', i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def card_grid(ctx, items, eager=0):
    """Cards with photo, title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card" href="%s">%s<strong class="k">%s</strong><span>%s</span></a>' % (ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']))
        for i, c in enumerate(items))


# which names share a row, chosen so that every row has a similar number of letters
AREA_ROWS = [[['staten-island', 'brooklyn'], ['queens', 'five-towns', 'monsey'], ['upstate-ny']],
             [['lakewood', 'linden', 'edison'], ['clifton'], ['teaneck', 'fair-lawn']]]


def area_groups(ctx, groups, skip=''):
    """The twelve service areas as two walls of names. The state is the heading, so it is left off each name."""
    out = ''
    for g, rows in zip(groups, AREA_ROWS):
        by = {c['href'].strip('/').split('/')[-1]: (c['href'], re.sub(r', N[YJ]$', '', c['title'])) for c in g['cards']}
        rr = [[by[s] for s in row if s != skip] for row in rows]
        out += '<div class="zone"><h3>%s</h3>%s</div>' % (esc(g['h2'].replace(' Service Zones', '')), wall(ctx, [r for r in rr if r]))
    return '<div class="zones-wall">%s</div>' % out


def service_words(ctx, rows):
    """The six services as giant words. One is open; hover, tap or focus opens another."""
    out = ''
    for i, r in enumerate(rows):
        out += f'''<li{' class="on"' if i == 0 else ''}><h3><button type="button" class="word k" aria-expanded="{'true' if i == 0 else 'false'}" aria-controls="svc-{i}"><span>{esc(r['title'])}</span></button></h3>
  <div class="word-panel" id="svc-{i}">{ctx.img(r['img'])}<div><p>{esc(r['desc'])}</p><a class="more" href="{ctx.url(r['href'])}" aria-label="See this service: {esc(r['title'])}">See this service</a></div></div></li>'''
    return '<ul class="words">%s</ul>' % out


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    words = ' '.join('<span class="w%d">%s</span>%s' % (i, esc(w), br) for i, (w, br) in enumerate(
        [('Expert', '<br class="m">'), ('Dryer', '<br class="d">'), ('Vent', '<br class="m">'), ('Cleaning', '<br>'), ('& Repair', '')]))
    assert plain(words).replace(' ', '') == esc(h['h1']).replace(' ', '')          # the headline is the live one
    trust = ''.join('<li>%s</li>' % esc(t) for t in h['trust'])
    pick = [bk['reviews']['items'][i] for i in (3, 7, 4, 8, 5)]
    body = f'''<section class="hero">
  <h1 class="k" aria-label="{esc(h['h1'])}" data-wind="breath" data-lines="Expert Dryer|Vent Cleaning|&amp; Repair" data-lines-tall="Expert|Dryer Vent|Cleaning|&amp; Repair">{words}</h1>
  <div class="hero-row">
    <p class="lead">{esc(h['sub'])}</p>
    <p class="actions">{book_link(ctx)} {call_link()}</p>
    <div class="air"><button type="button" class="gust">Send a gust</button><button type="button" class="still" aria-pressed="false">Pause motion</button></div>
  </div>
</section>
<div class="band"><div class="band-run k"><ul>{trust}</ul></div></div>
<section class="sec wide svc" id="services">
  <div class="sec-h"><h2>What We Do</h2><p class="lead">{esc(si['sub'])}</p></div>
  {service_words(ctx, si['rows'])}
  <p class="svc-all">{more_link(ctx, '/services/', 'View All Services')}</p>
</section>
<section class="work" id="work">
  <div class="work-h"><h2>Before and After</h2><p class="lead">Drag the slider to see the difference.</p>{more_link(ctx, '/gallery/', 'See more photos')}</div>
  {before_after(ctx, d)}
</section>
{section(cl['process']['h2'], step_list(cl['process']['steps']), 'process', esc(cl['process']['p']), 'wide')}
<section class="who" id="about">
  <figure>{ctx.img(ab['img'])}</figure>
  <div class="who-t"><h2>{esc(ab['h1'])}</h2><p class="lead">{ctx.rich(ab['story'][1])}</p>{more_link(ctx, '/about/', 'More about us')}</div>
  {stat_list([(n['value'], n['label']) for n in ab['numbers'][:2]])}
  <div class="who-l"><h3>{esc(ab['way']['h2'])}</h3>{check_list(ctx, ab['way']['list'])}</div>
</section>
<section class="said" id="reviews">
  <div class="said-h"><h2>Customer Reviews</h2>
    <p class="score"><b class="k">{esc(bk['reviews']['score'])}</b><span>{esc(bk['reviews']['count'])}</span></p>{more_link(ctx, '/reviews/', 'Read All Reviews')}</div>
  {quote_strip(pick)}
</section>
<section class="where" id="areas">
  <div class="sec-h"><h2>{esc(ai['h1'])}</h2><p class="lead">{esc(ai['sub'])}</p></div>
  {area_groups(ctx, ai['groups'])}
</section>
{section('Frequently Asked Questions', faq_list(ctx, h['faq'], 'home-faq') + '<p>%s</p>' % more_link(ctx, '/faq/', 'View All FAQs'), 'faq')}
{cta(ctx, ab['cta']['h2'], sid='book')}'''
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="sec bare">{card_grid(ctx, si['rows'], eager=3)}</section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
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
    extra = '<p class="tag">%s</p>' % esc(a['label']) if a['label'] else ''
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
<section class="sec bare">{card_grid(ctx, ax['cards'], eager=3)}</section>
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
    body = page_header(ctx, [('/articles/', 'Articles')], a['h1'], a['lead'], actions=False) + f'''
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
<section class="sec bare">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</section>
<section class="sec bare story">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx))}
{section(ab['details']['h2'], rows)}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="sec bare">{faq_list(ctx, f['items'], 'faq')}</section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="btn" href="%s">%s</a>' % (ctx.url('/contact/'), label('Contact Us')))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="sec bare"><div class="gallery">{figs}</div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="btn btn-s" type="submit">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="btn" href="%s" target="_blank" rel="noopener">%s</a>' % (esc(r['rate']['href']), label(r['rate']['btn']))
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="sec bare">{stat_list(r['stats'])}</section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="head">
  {crumbs(ctx, [('', 'Book Online')])}
  {title(b['h1'])}
  <p class="lead">{esc(b['promise'])}</p>
  <p class="actions"><button class="btn" type="button" data-demo-book>{label(b['btn'])}</button> {call_link()} <a class="btn btn-o" href="{esc(b['wa'])}" target="_blank" rel="noopener">{label('Chat on WhatsApp')}</a></p>
  <p class="note">{esc(b['note'])}</p>
  <p class="note"><span aria-hidden="true">★★★★★</span> {esc(b['rating'])}</p>
  <ul class="trust">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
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
<section class="sec bare contact">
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
      <button class="btn" type="submit">{esc(c['submit'])}</button>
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
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="btn" href="%s">%s</a>' % (TEL, label('Call ' + PHONE)))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="head">
  <p class="tag">Error 404</p>
  {title(n['h1'])}
  <p class="lead">{esc(n['sub'])}</p>
  <p class="actions"><a class="btn" href="{ctx.url('/')}">{label('Back to Home')}</a> {more_link(ctx, '/services/', 'View Services')}</p>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
