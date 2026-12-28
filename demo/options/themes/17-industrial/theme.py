"""SCAFFOLD THEME: every page of the site with all of its real content, and no design at all.

A design option starts as a copy of this folder and is then rewritten. Nothing here is precious:
change any markup, class name, section order or page composition. What must survive is the content
(the same headings, texts, links, photos and figures that the live pages have) and the few fixed rules in RULES.md.

How it works
    build.py calls one function per page type:  page_home(ctx, d) ... page_404(ctx, d)
    d    the content of the live site (see CONTENT.md for the shape). Photos are already short names in ../img/.
    ctx  knows the current page:  ctx.url('/services/cleaning/')  link to a page of this demo
                                  ctx.asset('style.css')          a file of this theme
                                  ctx.pic('van.webp')             a photo by name;  ctx.pic('') is the photo folder
                                  ctx.img(record_or_name)         a full <img> with width, height and alt
                                  ctx.rich(text)                  inline HTML from the live page, links fixed
                                  ctx.shared('guard.js')          a shared file
                                  ctx.kind / ctx.path             which page this is
"""
from kit import *

import math as _m

FONTS = 'https://fonts.googleapis.com/css2?family=Sofia+Sans:wght@400..800&family=Sofia+Sans+Extra+Condensed:ital,wght@1,900&display=swap'
THEME_COLOR = '#0b3fbf'
ARROW = '<svg class="arrow" viewBox="0 0 24 20" width="22" height="18" fill="currentColor" aria-hidden="true"><path d="M2 8h12L10.6 1h5.400L23 10l-10.5 9H7.100L12.3 12H1.200z"/></svg>'
JS_ON = "<script>document.documentElement.className+=' js'</script>\n"
STARS = '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % ('<svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true"><path d="M12 1l3.3 7.2 7.7.900-5.7 5.3 1.5 7.800L12 18.300l-6.8 3.9 1.5-7.800L1 9.100l7.7-.900z" fill="currentColor"/></svg>' * 5)


# ------------------------------------------------------------------ drawn parts
def _brush_symbol():
    """The rotary brush, seen head on: two layers of bent bristles on a steel hub with a hex shaft."""
    def tufts(n, r0, r1, bend, vary, off=0.0):
        out = []
        for i in range(n):
            a = 2 * _m.pi * i / n + off
            r = r1 - vary * ((i * 7) % 5) / 4
            p = lambda rad, ang: '%.1f %.1f' % (100 + rad * _m.cos(ang), 100 + rad * _m.sin(ang))
            out.append('M%sQ%s %s' % (p(r0, a), p((r0 + r) / 2, a - bend * .15), p(r, a + bend)))
        return ''.join(out)
    hexa = ' '.join('%.1f,%.1f' % (100 + 11 * _m.cos(_m.pi / 3 * k), 100 + 11 * _m.sin(_m.pi / 3 * k)) for k in range(6))
    bolts = ''.join('<circle cx="%.1f" cy="%.1f" r="2.6" fill="#0b0d12"/>' % (100 + 21 * _m.cos(_m.pi / 2 * k + .78), 100 + 21 * _m.sin(_m.pi / 2 * k + .78)) for k in range(4))
    return ('<svg width="0" height="0" class="defs" aria-hidden="true" focusable="false"><symbol id="brush" viewBox="0 0 200 200">'
            '<path class="b-long" d="%s" fill="none" stroke-width="3.2" stroke-linecap="round"/>'
            '<path class="b-short" d="%s" fill="none" stroke-width="3" stroke-linecap="round"/>'
            '<circle cx="100" cy="100" r="33" fill="#0b0d12"/><circle cx="100" cy="100" r="28" fill="#c9d1dc"/>%s'
            '<polygon points="%s" fill="#0b0d12"/></symbol></svg>') % (tufts(60, 30, 98, .2, 9), tufts(44, 30, 68, .14, 8, .05), bolts, hexa)


BRUSH = _brush_symbol()


def brush(cls=''):
    return '<svg class="brush %s" viewBox="0 0 200 200" aria-hidden="true" focusable="false"><use href="#brush"/></svg>' % cls


# ------------------------------------------------------------------ pieces used on many pages
def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real navigation, main, footer, scripts."""
    nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    dock_book = '<button type="button" class="dock-book" data-demo-book>Book Now</button>' if ctx.kind == 'booking' else '<a class="dock-book" href="%s">Book Now</a>' % ctx.url('/booking/')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, JS_ON)}</head>
<body class="page-{ctx.kind}{'' if ctx.kind == 'home' else ' inner'}" data-img="{ctx.pic('')}">
{BRUSH}
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
  <nav class="site-nav" id="site-nav" aria-label="Main"><div class="nav-links">{nav}</div>
    <p class="nav-act"><a class="button" href="{ctx.url('/booking/')}">Book Now{ARROW}</a><a class="nav-tel" href="{TEL}">{PHONE}</a></p></nav>
  <a class="header-phone" href="{TEL}" aria-label="Call {PHONE}"><svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><path d="M6.6 2 3 4.200c-.6 9.6 7.2 17.4 16.8 16.800L22 17.400l-5.2-3.6-2.7 2.200a14 14 0 0 1-6.1-6.100l2.2-2.700z"/></svg><span>{PHONE}</span></a>
  <a class="header-book" href="{ctx.url('/booking/')}">Book Now</a>
  <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><i aria-hidden="true"></i><span>Menu</span></button>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-grid">
    <div class="foot-brand"><a class="plate" href="{ctx.url('/')}">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a><p>Staten Island, New York<br>Serving homes across the area</p></div>
    <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
    <div class="foot-touch"><h2>Get in touch</h2><a class="foot-tel" href="{TEL}">{PHONE}</a><ul>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
  </div>
  <div class="wrap footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span><span>Cleaning - Repairs - Installations</span><a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></div>
</footer>
<button class="edge-brush" type="button" data-top aria-label="Back to top" title="Back to top">{brush('spin')}</button>
<div class="dock"><button type="button" class="dock-brush" data-top aria-label="Back to top">{brush('spin')}</button><a class="dock-call" href="{TEL}">Call</a>{dock_book}</div>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
"""


def book_link(ctx, label='Book Now', cls='button'):
    return '<a class="%s" href="%s">%s%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='phone-link'):
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span class="sl" aria-hidden="true">/</span> '.join(parts)


def band(body, tone='white', cls='', sid='', x='', label=''):
    """A full-width colour field. cls 'cut' = ramped top edge, 'line' = orange livery line on that edge; x = where the ramp starts."""
    return '<section class="band %s %s"%s%s%s><div class="wrap">%s</div></section>' % (
        tone, cls, ' id="%s"' % sid if sid else '', ' style="--x:%s"' % x if x else '', ' aria-label="%s"' % esc(label) if label else '', body)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra=''):
    """Top of every inner page: cobalt band, breadcrumb, h1, intro line, and a slant photo where the live page has one."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    fig = '<figure class="para outline">%s</figure>' % ctx.img(photo, lazy=False) if photo else ''
    return band(f"""{crumbs(ctx, trail)}
<div class="ph-grid"><div><h1>{esc(h1)}</h1>
{'<p class="lead">%s</p>' % esc(sub) if sub else ''}{extra}{act}</div>{fig}</div>""", 'cobalt', 'page-header' + (' has-photo' if photo else ''))


def section(title, body, sid='', lead='', cls=''):
    head_ = '<div class="sec-head"><h2>%s</h2>%s</div>' % (esc(title), '<p class="lead">%s</p>' % lead if lead else '')
    return band(head_ + body, '', 'section ' + cls, sid)


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing orange band. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="button dark" type="button" data-demo-book>%s%s</button>' % (esc(btn), ARROW)) if demo_book else book_link(ctx, btn, 'button dark')
    if first:
        b = first.replace('class="button"', 'class="button dark"')
    return band(f"""{brush('spin big')}
<div class="cta-in"><h2>{esc(h2)}</h2>
{'<p class="lead">%s</p>' % esc(p) if p else ''}
<a class="cta-tel" href="{TEL}" aria-label="Call {PHONE}">{PHONE}</a>
<p class="actions">{b} <a class="phone-link" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></p></div>""", 'orange', 'cta cut', sid, '46%')


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span><i aria-hidden="true"></i></summary><div class="answer">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True, top='', foot=''):
    """The power slider over the 18 real jobs. script.js moves the slanted divider, rolls the brush and swaps the pair."""
    strong = ['ba13', 'ba16', 'ba15', 'ba01', 'ba18', 'ba07']           # the clearest pairs first
    pairs = strong + [p for p in d['ba'] if p not in strong]
    first, alt = pairs[0], d['ba_alt']
    segs = ''.join('<i%s></i>' % (' class="on"' if i > 4 else '') for i in range(12))
    return f"""<div class="power" data-pairs="{','.join(pairs)}">
  <div class="power-stage">
    <div class="power-view">
      {ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}
      {ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}
      <span class="power-cut" aria-hidden="true"></span>
    </div>
    <input type="range" min="0" max="100" value="42" step="1" aria-label="Slide between the before and after photo">
    <span class="tag tag-before">Before</span><span class="tag tag-after">After</span>
    <span class="power-handle" aria-hidden="true">{brush()}</span>
  </div>
  <div class="power-panel">
    {top}
    <div class="meter" aria-hidden="true"><span>Before</span><div>{segs}</div><span>After</span></div>
    <div class="power-nav"><button type="button" class="ba-prev" aria-label="Previous job">{ARROW}</button><button type="button" class="ba-next" aria-label="Next job">{ARROW}</button><p class="ba-count" aria-live="polite">Job <b>1</b> of {len(d['ba'])}</p></div>
    {foot}
  </div>
</div>"""


def review_card(r):
    return '<figure class="review"><blockquote>%s</blockquote><figcaption><b>%s</b> <span>%s on Google</span></figcaption></figure>' % (esc(r['text']), esc(reviewer(r)), esc(r['when']))


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page), as upright spec columns."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="reviews">%s</div>' % ''.join(review_card(r) for r in items)


def review_rail(items):
    return '<div class="rail" tabindex="0" role="region" aria-label="Google reviews, scroll sideways">%s</div>' % ''.join(review_card(r) for r in items)


def fig_value(v):
    """Set the unit of a figure (the plus sign) in orange."""
    return esc(v).replace('+', '<em>+</em>')


def stat_list(stats):
    """stats: (value, label) pairs. All are real figures from the live site."""
    return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), fig_value(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li><span>%s</span></li>' % ctx.rich(i) for i in items)


def step_list(items):
    return '<ol class="steps">%s</ol>' % ''.join('<li><b class="num" aria-hidden="true">%d</b><div><h3>%s</h3><p>%s</p></div></li>' % (i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def card_grid(ctx, items, eager=0):
    """Cards with slant photo, title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card" href="%s"><span class="card-photo para">%s</span><strong>%s</strong><span class="card-desc">%s</span></a>' % (ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), esc(c['desc']))
        for i, c in enumerate(items))


SPEC_TAGS = {'cleaning': 'Rotary brushing', 'repairs': 'Rigid metal', 'installations': 'Vent routing', 'inspection': 'Digital sensors', 'bird-nest': 'Nests & debris', 'bird-guard': 'Specialized guards'}
SERVICE_ORDER = ['cleaning', 'repairs', 'installations', 'bird-nest', 'bird-guard', 'inspection']


def service_cards(ctx, rows):
    """The six services as product cards: slant photo, spec tag, name, description, sliding orange panel."""
    by = {r['href'].strip('/').split('/')[-1]: r for r in rows}
    out = ''
    for k in SERVICE_ORDER:
        r = by[k]
        out += f"""<li class="svc svc-{k}"><a href="{ctx.url(r['href'])}">
  <span class="svc-photo para">{ctx.img(r['img'])}<span class="svc-panel" aria-hidden="true"><span>See service</span>{ARROW}</span></span>
  <span class="svc-text"><span class="spec-tag">{esc(SPEC_TAGS[k])}</span><strong>{esc(r['title'])}</strong><span class="svc-desc">{esc(r['desc'])}</span></span></a></li>"""
    return '<ul class="svcs">%s</ul>' % out


def area_groups(ctx, groups, skip=''):
    """The twelve service areas: a spec table with one row per state, slant-ended chips."""
    out = ''
    for g in groups:
        links = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(c['href']), esc(c['title'].replace(', NY', '').replace(', NJ', ''))) for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div><h3>%s</h3><ul>%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), links)
    return '<div class="area-groups">%s</div>' % out


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    h1 = esc(h['h1'])
    # four lines that step along the 12 degree line
    h1 = h1.replace('Expert ', 'Expert <br>').replace('Vent ', 'Vent <br>').replace('Cleaning ', 'Cleaning <br>')
    trust = ''.join('<li>%s</li>' % esc(t) for t in h['trust'])
    pick = [bk['reviews']['items'][i] for i in (3, 5, 8, 4, 6, 7, 9)]
    n = {x['label']: x['value'] for x in ab['numbers']}
    hero = f"""<section class="hero">
  <div class="hero-field" aria-hidden="true"></div>
  <figure class="hero-photo"><div class="para"><img src="{ctx.pic('van.webp')}" srcset="{ctx.pic('van-900.webp')} 900w, {ctx.pic('van.webp')} 1620w" sizes="(max-width: 760px) 100vw, 1000px" width="1620" height="1080" alt="{esc(ab['img']['alt'])}" fetchpriority="high"></div></figure>
  <div class="wrap hero-text">
    <h1>{h1}</h1>
    <p class="lead">{esc(h['sub'])}</p>
    <p class="actions">{book_link(ctx)}<a class="hero-tel" href="{TEL}"><span>Call</span> {PHONE}</a></p>
  </div>
  <ul class="specbar">{trust}</ul>
</section>"""
    process = f"""<div class="proc-head"><h2>{esc(cl['process']['h2'])}</h2><p class="lead">{esc(cl['process']['p'])}</p></div>
{step_list(cl['process']['steps'])}"""
    about = f"""<div class="about-grid">
<div class="about-text"><h2>{esc(ab['h1'])}</h2><p class="lead">{ctx.rich(ab['story'][1])}</p></div>
<figure class="para outline about-photo">{ctx.img({'src': 'g-35.webp', 'alt': 'Ladder set up against a brick building to reach a high dryer vent'})}</figure>
{stat_list([(n['Dryer vent jobs completed'], 'Dryer vent jobs completed'), (n['Serving since'], 'Serving since')])}
<div class="about-way"><h3>{esc(ab['way']['h2'])}</h3>{check_list(ctx, ab['way']['list'])}{more_link(ctx, '/about/', 'More about us')}</div>
</div>"""
    reviews = f"""<div class="rev-head"><p class="score"><b>{esc(bk['reviews']['score'])}</b><span>{STARS}{esc(bk['reviews']['count'])}</span></p>
<div><h2>{esc(bk['reviews']['h2'])}</h2>{more_link(ctx, '/reviews/', 'Read all reviews')}</div></div>
{review_rail(pick)}"""
    areas = f"""<div class="sec-head"><h2>{esc(ai['h1'])}</h2><p class="lead">{esc(ai['sub'])}</p></div>{area_groups(ctx, ai['groups'])}"""
    faq = f"""<div class="faq-grid"><div><h2>Frequently Asked Questions</h2>{more_link(ctx, '/faq/', 'View all FAQs')}</div>{faq_list(ctx, h['faq'], 'home-faq')}</div>"""
    body = '\n'.join([
        hero,
        band(f"""<div class="sec-head"><h2>{esc(si['h1'])}</h2><p class="lead">{esc(si['sub'])}</p></div>{service_cards(ctx, si['rows'])}""", 'white', 'b-services', 'services'),
        band(before_after(ctx, d, True, '<h2>Before and After</h2><p class="lead">Drag the brush to see the difference.</p>', more_link(ctx, '/gallery/', 'See more photos')), 'cobalt', 'cut line b-power', 'work', '58%'),
        band(process, 'light', 'cut b-process', 'process', '12%'),
        band(about, 'black', 'cut b-about', 'about', '64%'),
        band(reviews, 'white', 'cut b-reviews', 'reviews', '30%'),
        band(areas, 'deep', 'cut line b-areas', 'areas', '8%'),
        band(faq, 'white', 'cut b-faq', 'faq', '66%'),
        cta(ctx, ab['cta']['h2'], sid='book'),
    ])
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section">{card_grid(ctx, si['rows'], eager=3)}</section>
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
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" width="720" height="1559" alt=""><p></p><form method="dialog"><button class="button small">Close</button></form></dialog>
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
