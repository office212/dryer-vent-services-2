#!/usr/bin/env python3
"""Builds the redesign demo. Reads the live pages (never writes to them) and writes new pages under demo/.

    python3 demo/build.py                 -> demo/<page>/index.html, linked under /demo/
    python3 demo/build.py --standalone D  -> a self-contained copy in folder D with relative links and its own assets
"""
import html
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(HERE, 'src'))
import extract  # noqa: E402

PHONE = '347-244-9382'
TEL = 'tel:+13472449382'
WA = 'https://wa.me/13472449382'
MAIL = 'office@dryer-ventservices.com'
TERMS = 'https://pro.housecallpro.com/DryerVentServices/556059/terms'
FONTS = ('https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@700;800;900'
         '&family=Hanken+Grotesk:wght@400;500;600&family=JetBrains+Mono:wght@400;500&display=swap')
OWN = ['site.css', 'site.js', 'air.js', 'tunnel.js', 'vendor/gsap.min.js', 'vendor/ScrollTrigger.min.js',
       'vendor/lenis.min.js', 'vendor/three.module.min.js']
ARROW = '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h16M13 5l7 7-7 7"/></svg>'
MARK = ('<svg class="brand-mark" viewBox="0 0 40 40" fill="none" aria-hidden="true"><circle cx="20" cy="20" r="18.5" stroke="currentColor" stroke-width="2"/>'
        '<path d="M8 15c6-3 10 3 16 0s6-2 8-1M8 21c6-3 10 3 16 0s6-2 8-1M8 27c6-3 10 3 16 0s6-2 8-1" stroke="#ff5b1f" stroke-width="2.2" stroke-linecap="round"/></svg>')
NAV = [('/', 'Home'), ('/services/', 'Services'), ('/areas/', 'Service Areas'), ('/gallery/', 'Gallery'), ('/reviews/', 'Reviews'),
       ('/articles/', 'Articles'), ('/about/', 'About'), ('/faq/', 'FAQ'), ('/contact/', 'Contact')]
TOPNAV = [('/services/', 'Services'), ('/areas/', 'Areas'), ('/articles/', 'Articles'), ('/reviews/', 'Reviews'), ('/about/', 'About')]


def esc(s):
    return html.escape(s or '', quote=True)


class Ctx:
    """Knows where a page lives, so links and files resolve in both build modes."""

    def __init__(self, path, standalone, used):
        self.path = path
        self.standalone = standalone
        self.used = used
        self.rel = '../' * path.count('/')

    def page(self, href):
        if not href.startswith('/'):
            return href
        if self.standalone:
            inner = href.strip('/')
            return self.rel + (inner + '/' if inner else '') + 'index.html'
        return '/demo' + href

    def asset(self, src):
        if not self.standalone:
            return src
        self.used.add(src.lstrip('/'))
        return self.rel + src.lstrip('/')

    def own(self, name):
        return (self.rel + name) if self.standalone else '/demo/' + name

    def rich(self, s):
        """Inline HTML taken from the live page: point its internal links at the demo."""
        return re.sub(r'href="(/[^"]*)"', lambda m: 'href="%s"' % self.page(m.group(1)), s or '')

    def img(self, im, cls='', lazy=True, extra=''):
        if not im or not im.get('src'):
            return ''
        wh = ' width="%s" height="%s"' % (im['w'], im['h']) if im.get('w') and im.get('h') else ''
        return '<img src="%s" alt="%s"%s%s%s%s decoding="async">' % (
            self.asset(im['src']), esc(im.get('alt', '')), wh, ' class="%s"' % cls if cls else '', ' loading="lazy"' if lazy else '', extra)


# ---------------------------------------------------------------- shared parts
def book(ctx, label='Book Now', cls='btn'):
    return '<a class="%s" href="%s">%s%s</a>' % (cls, ctx.page('/booking/'), esc(label), ARROW)


def call(label='Call ' + PHONE):
    return '<a class="link phone" href="%s">%s</a>' % (TEL, esc(label))


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.page('/')]
    for href, name in trail:
        parts.append('<span aria-hidden="true">/</span>')
        parts.append('<a href="%s">%s</a>' % (ctx.page(href), esc(name)) if href else '<span>%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ''.join(parts)


def page_hero(ctx, trail, h1, sub='', photo=None, wide=False, bg=None, extra='', actions=True, long=False, btn='Book Now'):
    pic = ''
    if photo:
        pic = '<div class="ph-photo%s" data-reveal>%s</div>' % (' wide' if wide else '', ctx.img(photo, lazy=False, extra=' data-parallax'))
    bgh = '<div class="ph-bg" aria-hidden="true"><img src="%s" alt=""></div>' % ctx.asset(bg) if bg else ''
    act = '<div class="actions">%s%s</div>' % (book(ctx, btn), call()) if actions else ''
    return f'''<section class="ph{' long' if long or len(h1) > 34 else ''}">{bgh}
  <div class="wrap ph-grid">
    <div class="ph-text">
      {crumbs(ctx, trail)}
      <h1 class="d2" data-split>{esc(h1)}</h1>
      {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {act}{extra}
    </div>
    {pic}
  </div>
</section>'''


def closing(ctx, h2, p='', btn='Book Now', demo_book=False):
    b = ('<button class="btn big" type="button" data-demo-book>%s%s</button>' % (esc(btn), ARROW)) if demo_book else book(ctx, btn, 'btn big')
    return f'''<section class="closing">
  <div class="wrap">
    <h2 class="d2" data-split>{esc(h2)}</h2>
    {'<p class="lead" style="margin-top:24px" data-reveal>%s</p>' % esc(p) if p else ''}
    <div class="closing-row" data-reveal>{b}{call()}<a class="link" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></div>
  </div>
</section>'''


def faq_block(ctx, items, name):
    out = ['<div class="faq" data-reveal>']
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary>%s</summary><div class="ans">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    out.append('</div>')
    return ''.join(out)


def ba_block(ctx, data, h2='Before and After', p='Drag the slider to see the difference.'):
    pairs = data['ba']
    first = pairs[0]
    thumbs = ''.join('<button type="button" data-base="%s" aria-pressed="%s" aria-label="Show job %d"><img src="%s" alt="" loading="lazy" width="80" height="80"></button>' % (
        ctx.asset(b + '-after.webp')[:-len('-after.webp')], 'true' if i == 0 else 'false', i + 1, ctx.asset(b + '-before.webp')) for i, b in enumerate(pairs))
    alt = data['home']['ba_first']
    return f'''<section class="sec solid">
  <div class="wrap ba">
    <div class="ba-view" data-reveal>
      <img class="ba-before" src="{ctx.asset(first + '-before.webp')}" alt="{esc(alt['before'])}" width="800" height="1200">
      <img class="ba-after" src="{ctx.asset(first + '-after.webp')}" alt="{esc(alt['after'])}" width="800" height="1200">
      <span class="ba-lab b">Before</span><span class="ba-lab a">After</span>
      <input type="range" min="0" max="100" value="50" step="0.1" aria-label="Slide between the before and after photo" id="ba-range">
      <div class="ba-handle" aria-hidden="true"></div>
    </div>
    <div class="ba-side">
      <h2 class="d2" data-split>{esc(h2)}</h2>
      <p class="lead" data-reveal>{esc(p)}</p>
      <div class="ba-thumbs" data-reveal>{thumbs}</div>
    </div>
  </div>
</section>'''


def quotes(ctx, rev):
    cards = ''.join('''<figure class="quote panel"><div><div class="stars" aria-label="5 out of 5 stars">★★★★★</div><blockquote style="margin-top:16px">%s</blockquote></div>
<footer><b>%s</b><span>%s</span></footer></figure>''' % (esc(r['text']), esc(r['name'].replace(r['when'], '').strip()), esc(r['when'])) for r in rev['items'])
    return '<div class="rail" tabindex="0" role="region" aria-label="Customer reviews, scroll sideways">%s</div>' % cards


def nums(stats):
    out = []
    for value, label in stats:
        if value.lower().startswith('since '):
            value, label = value[6:], label + ' since'
        out.append('<div class="num"><b data-count>%s</b><span>%s</span></div>' % (esc(value), esc(label)))
    return '<div class="nums" data-reveal>%s</div>' % ''.join(out)


def checks(ctx, items):
    return '<ul class="checks" data-reveal>%s</ul>' % ''.join('<li><span>%s</span></li>' % ctx.rich(i) for i in items)


def steps(items):
    return '<div class="steps"><div class="steps-line" aria-hidden="true"><i></i></div>%s</div>' % ''.join(
        '<div class="step"><h3 class="d3">%s</h3><p>%s</p></div>' % (esc(s['h']), esc(s['p'])) for s in items)


def marquee(items, rev=False):
    """items: list of (label, href or None). The row is written twice so the loop has no seam."""
    def row(hidden):
        cells = []
        for i, (label, href) in enumerate(items):
            cls = ' class="hollow"' if i % 2 else ''
            cells.append('<a href="%s"%s%s>%s</a>' % (href, cls, ' tabindex="-1"' if hidden else '', esc(label)) if href else '<span%s>%s</span>' % (cls, esc(label)))
            cells.append('<i class="dot"></i>')
        return '<div%s>%s</div>' % (' aria-hidden="true"' if hidden else '', ''.join(cells))
    return '<div class="mq%s"><div class="mq-track">%s%s</div></div>' % (' rev' if rev else '', row(False), row(True))


def frame(ctx, src, title, height):
    if ctx.standalone:
        return '<p class="note">This spot shows a live frame from another site (%s). It is left out of this preview copy and appears in the version that runs from the repository.</p>' % esc(title)
    return '<iframe data-src="%s" title="%s" height="%s" loading="lazy" style="width:100%%;border:0"></iframe>' % (esc(src), esc(title), height)


def layout(ctx, meta, body, kind, current=''):
    def cur(href):
        return ' aria-current="page"' if href == current else ''
    top_nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.page(h), cur(h), n) for h, n in TOPNAV)
    menu = ''.join('<li><a href="%s"%s>%s</a></li>' % (ctx.page(h), cur(h), n) for h, n in NAV)
    svc = ''.join('<li><a href="%s">%s</a></li>' % (ctx.page(h), n) for h, n in [
        ('/services/cleaning/', 'Dryer Vent Cleaning'), ('/services/repairs/', 'Vent Repair'), ('/services/installations/', 'Vent Installation'),
        ('/areas/', 'Service Areas'), ('/booking/', 'Book Online')])
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.page(h), n) for h, n in [
        ('/', 'Home'), ('/about/', 'About'), ('/gallery/', 'Gallery'), ('/reviews/', 'Reviews'), ('/faq/', 'FAQ'), ('/articles/', 'Articles')])
    search = ('\n<meta name="claude:search" content="Demo of a full redesign of a dryer vent cleaning company website, 58 pages. Dark design with a live airflow background '
              'that cools from orange to blue as you scroll; the homepage has a scroll-driven 3D flight through a vent line being cleaned. Use the Menu button to browse services, service areas, articles, gallery, reviews, booking and contact.">'
              if ctx.standalone and ctx.path == '' and kind == 'home' else '')
    scripts = ''.join('<script src="%s" defer></script>' % ctx.own(n) for n in ['vendor/gsap.min.js', 'vendor/ScrollTrigger.min.js', 'vendor/lenis.min.js', 'air.js', 'site.js'])
    if kind == 'home':
        scripts += '<script type="module" src="%s"></script>' % ctx.own('tunnel.js')
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Demo: {esc(meta['title'])}</title>{search}
<meta name="description" content="{esc(meta['description'])}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#07090d">
<link rel="icon" href="{ctx.asset('/favicon.ico')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{ctx.own('site.css')}">
</head>
<body class="pg-{kind}">
<a class="sr" href="#main">Skip to content</a>
<canvas class="air" id="air" aria-hidden="true"></canvas><div class="air-veil" aria-hidden="true"></div>
<header class="top">
  <div class="top-in">
    <a class="brand" href="{ctx.page('/')}" aria-label="Dryer Vent Services, home">{MARK}<span class="brand-name">Dryer Vent<br><span>Services</span></span></a>
    <nav class="top-nav" aria-label="Main">{top_nav}</nav>
    <a class="link phone" href="{TEL}">{PHONE}</a>
    {book(ctx, 'Book', 'btn small')}
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span class="bars" aria-hidden="true"></span><span class="menu-btn-label">Menu</span></button>
  </div>
</header>
<div class="menu" id="menu">
  <div class="menu-in">
    <nav aria-label="All pages"><ul class="menu-list">{menu}</ul></nav>
    <div class="menu-side">
      <div><h3>Call</h3><a class="big-phone" href="{TEL}">{PHONE}</a></div>
      <div><h3>Write</h3><ul><li><a class="link" href="mailto:{MAIL}">{MAIL}</a></li><li><a class="link" href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
      <div>{book(ctx, 'Book Online Now', 'btn')}</div>
    </div>
  </div>
</div>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <p class="tag">Call us</p>
    <a class="foot-call" href="{TEL}" aria-label="Call {PHONE}">{PHONE}</a>
    <div class="foot-grid">
      <div><span class="foot-logo"><img src="{ctx.asset('/logo.webp')}" alt="Dryer Vent Services logo" width="250" height="146" loading="lazy"></span>
        <p class="dim" style="margin-top:18px;max-width:22em">Staten Island, New York<br>Serving homes across the area</p></div>
      <nav aria-label="Explore"><h3>Explore</h3><ul>{explore}</ul></nav>
      <nav aria-label="Services"><h3>Services</h3><ul>{svc}</ul></nav>
      <div><h3>Get in touch</h3><ul><li><a href="{TEL}">{PHONE}</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li><li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
    </div>
    <div class="foot-base"><span>© <span data-year>2026</span> Dryer Vent Services. All rights reserved.</span><span>Cleaning - Repairs - Installations</span><a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></div>
  </div>
</footer>
<nav class="dock" aria-label="Quick actions"><a href="{ctx.page('/booking/')}">Book Now</a><a href="{TEL}">Call</a><a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></nav>
<div class="demo-flag">Demo</div>
<div class="toast" role="status" aria-live="polite"></div>
<div class="curtain" aria-hidden="true"></div>
{scripts}
</body>
</html>
'''


# ---------------------------------------------------------------- pages
def p_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    areas = [c for g in ai['groups'] for c in g['cards']]
    readouts = ''.join('<li><i></i>%s</li>' % esc(t) for t in h['trust'])
    chapters = [{'h': cl['why']['h2'], 'p': re.sub(r'<[^>]+>', '', cl['why']['p'][0])}] + cl['process']['steps']
    steps_html = ''.join('<div class="tunnel-step%s"><h3 class="d3">%s</h3><p>%s</p></div>' % (' is-on' if i == 0 else '', esc(c['h']), esc(c['p'])) for i, c in enumerate(chapters))
    cards = ''.join(f'''<a class="hs-card" href="{ctx.page(r['href'])}">{ctx.img(r['img'])}
  <span class="hs-go" aria-hidden="true">{ARROW}</span>
  <span class="hs-card-in"><span class="hs-count">{i + 1:02d} / {len(si['rows']):02d}</span><span class="d3" style="display:block">{esc(r['title'])}</span><p>{esc(r['desc'])}</p></span></a>''' for i, r in enumerate(si['rows']))
    hl = ''.join('<a href="%s" data-img="%s"><span>%s</span><small>%s</small></a>' % (ctx.page(c['href']), ctx.asset(c['img']['src']), esc(c['title']), esc(c['desc'])) for c in areas)
    body = f'''<section class="hero">
  <div class="port" aria-hidden="true"><img src="{ctx.asset(d['ba'][0] + '-before.webp')}" alt="" width="800" height="1200"></div>
  <div class="wrap hero-main">
    <h1 class="d1 hero-title" data-split>{esc(h['h1'])}</h1>
    <div class="hero-row">
      <p class="lead">{esc(h['sub'])}</p>
      <div class="actions">{book(ctx, 'Book Now', 'btn big')}{call()}</div>
    </div>
  </div>
  <div class="wrap"><ul class="readouts">{readouts}</ul></div>
</section>

{marquee([(c['title'], ctx.page(c['href'])) for c in areas])}

<section class="sec">
  <div class="wrap">
    <p class="statement" data-scrub>{ab['story'][1]}</p>
    <div class="actions" style="margin-top:clamp(28px,4vw,60px)" data-reveal><a class="link" href="{ctx.page('/about/')}">{esc(ab['h1'])} {ARROW}</a></div>
  </div>
</section>

<section class="tunnel" data-tunnel aria-label="{esc(cl['process']['h2'])}: a 3D illustration of a vent line being cleaned">
  <div class="tunnel-stage">
    <canvas class="tunnel-canvas" aria-hidden="true"></canvas>
    <div class="tunnel-ui">
      <div class="tunnel-head"><h2 class="d4">{esc(cl['process']['h2'])}</h2><span class="tag is-cool">3D illustration</span></div>
      <div></div>
      <div>
        <div class="tunnel-steps">{steps_html}</div>
        <div class="gauge" aria-hidden="true"><div class="gauge-row"><span>Airflow</span><span data-gauge-word>Restricted</span></div><div class="gauge-bar"><i></i></div></div>
      </div>
    </div>
  </div>
</section>

<section class="hs" aria-label="Services">
  <div class="wrap hs-head"><h2 class="d2" data-split>What We Do</h2><a class="link" href="{ctx.page('/services/')}">View All Services {ARROW}</a></div>
  <div class="hs-track">{cards}
    <div class="hs-end"><p class="d3">{esc(si['h1'])}</p>{book(ctx)}</div>
  </div>
</section>

{ba_block(ctx, d)}

<section class="sec">
  <div class="wrap">
    <div class="sec-head split"><h2 class="d2" data-split>Customer Reviews</h2><p class="lead" data-reveal>{esc(bk['reviews']['p'])} <a class="link" href="{ctx.page('/reviews/')}">Read all reviews</a></p></div>
    {nums(rv['stats'])}
  </div>
  <div style="margin-top:clamp(30px,4vw,60px)" data-reveal>{quotes(ctx, bk['reviews'])}</div>
</section>

<section class="sec solid">
  <div class="wrap">
    <div class="sec-head split"><h2 class="d2" data-split>{esc(ai['h1'])}</h2><p class="lead" data-reveal>{esc(ai['sub'])}</p></div>
    <div class="hl" data-reveal>{hl}</div>
  </div>
  <div class="hl-img" aria-hidden="true"><img src="{ctx.asset(areas[0]['img']['src'])}" alt=""></div>
</section>

<section class="sec">
  <div class="wrap two sticky">
    <div><h2 class="d2" data-split>Frequently Asked Questions</h2><div class="actions" style="margin-top:28px" data-reveal><a class="link" href="{ctx.page('/faq/')}">View All FAQs {ARROW}</a></div></div>
    {faq_block(ctx, h['faq'], 'home-faq')}
  </div>
</section>

{closing(ctx, ab['cta']['h2'])}'''
    return layout(ctx, h['meta'], body, 'home', '/')


def p_services(ctx, d):
    si = d['services_index']
    rows = ''.join(f'''<a class="srow" href="{ctx.page(r['href'])}"><h2 class="d3">{esc(r['title'])}</h2><p>{esc(r['desc'])}</p><span class="srow-img">{ctx.img(r['img'])}</span></a>''' for r in si['rows'])
    body = page_hero(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="sec-tight"><div class="wrap" data-reveal>{rows}</div></section>
{ba_block(ctx, d)}
{closing(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, 'services', '/services/')


def p_service(ctx, d, s):
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    cards = ''.join(f'''<a class="card" href="{ctx.page(r['href'])}"><span class="card-img">{ctx.img(r['img'])}</span><span class="card-in"><span class="d4">{esc(r['title'])}</span><p>{esc(r['desc'])}</p></span></a>''' for r in others[:3])
    body = page_hero(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
<section class="sec">
  <div class="wrap two sticky">
    <div><h2 class="d2" data-split>{esc(s['why']['h2'])}</h2></div>
    <div><div class="prose" data-reveal>{''.join('<p class="lead">%s</p>' % ctx.rich(p) for p in s['why']['p'])}</div>
      <div style="margin-top:clamp(24px,3vw,44px)">{checks(ctx, s['why']['list'])}</div></div>
  </div>
</section>
<section class="sec solid">
  <div class="wrap two sticky">
    <div><h2 class="d2" data-split>{esc(s['process']['h2'])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(s['process']['p'])}</p></div>
    {steps(s['process']['steps'])}
  </div>
</section>
<section class="sec">
  <div class="wrap"><div class="sec-head split"><h2 class="d2" data-split>{esc(d['services_index']['h1'])}</h2><a class="link" href="{ctx.page('/services/')}" data-reveal>View All Services {ARROW}</a></div>
  <div class="cards" data-reveal>{cards}</div></div>
</section>
{closing(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, 'service', '/services/')


def p_areas(ctx, d):
    ai = d['areas_index']
    groups = ''
    for g in ai['groups']:
        cards = ''.join(f'''<a class="card" href="{ctx.page(c['href'])}"><span class="card-img">{ctx.img(c['img'])}</span><span class="card-in"><span class="d3">{esc(c['title'])}</span><p>{esc(c['desc'])}</p></span></a>''' for c in g['cards'])
        groups += f'''<section class="sec-tight"><div class="wrap"><div class="sec-head split"><h2 class="d2" data-split>{esc(g['h2'])}</h2><p class="lead" data-reveal>{esc(g['p'])}</p></div><div class="cards" data-reveal>{cards}</div></div></section>'''
    allc = [c for g in ai['groups'] for c in g['cards']]
    body = page_hero(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + marquee([(c['title'], ctx.page(c['href'])) for c in allc]) + groups + closing(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, 'areas', '/areas/')


def p_area(ctx, d, a):
    zones = ''.join('<div class="zone"><h3 class="d4">%s</h3><ul class="chips">%s</ul></div>' % (esc(z['name']), ''.join('<li>%s</li>' % esc(p) for p in z['places'])) for z in a['serve']['zones'])
    others = [(c['title'], ctx.page(c['href'])) for g in d['areas_index']['groups'] for c in g['cards'] if not c['href'].endswith('/%s/' % a['slug'])]
    extra = '<p class="tag" style="margin-top:6px">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_hero(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], bg=a['photo'], extra=extra, btn=a['btn'] or 'Book Now', long=True) + f'''
<section class="sec">
  <div class="wrap two sticky">
    <div><h2 class="d2" data-split>{esc(a['serve']['h2'])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(a['serve']['p'])}</p></div>
    <div data-reveal>{zones}</div>
  </div>
</section>
<section class="sec solid">
  <div class="wrap two sticky">
    <div><h2 class="d2" data-split>{esc(a['why']['h3'])}</h2><div class="actions" style="margin-top:28px" data-reveal>{book(ctx, a['why']['btn'] or 'Book Now')}</div></div>
    {checks(ctx, a['why']['list'])}
  </div>
</section>
<section class="sec">
  <div class="wrap"><div class="sec-head split"><h2 class="d2" data-split>{esc(a['map']['h2'])}</h2><p class="lead" data-reveal>{esc(a['map']['p'])}</p></div>
  <div class="map" data-reveal>{frame(ctx, a['map']['src'], 'Map of the coverage area', '100%')}</div></div>
</section>
{marquee(others, rev=True)}
{closing(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, 'area', '/areas/')


def p_articles(ctx, d):
    ax = d['articles_index']
    cards = ''
    for i, c in enumerate(ax['cards']):
        cards += f'''<a class="card{' feature' if i == 0 else ''}" href="{ctx.page(c['href'])}"><span class="card-img">{ctx.img(c['img'], lazy=i > 2)}</span><span class="card-in"><span class="{'d3' if i == 0 else 'd4'}">{esc(c['title'])}</span><p>{esc(c['desc'])}</p><span class="more">Read Article →</span></span></a>'''
    body = page_hero(ctx, [('', 'Articles')], ax['h1'], ax['sub'], long=True) + f'''
<section class="sec-tight"><div class="wrap"><div class="cards" data-reveal>{cards}</div></div></section>
{closing(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, 'articles', '/articles/')


def p_article(ctx, d, a):
    parts = []
    first_img = True
    for b in a['blocks']:
        if b['t'] == 'img':
            parts.append(ctx.img(b['img'], lazy=not first_img))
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
    related = ''.join('<a href="%s">%s</a>' % (ctx.page(r['href']), esc(r['title'])) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = '<div class="progress" aria-hidden="true"></div>' + page_hero(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False, long=True) + f'''
<section class="paper sec-tight" data-progress-for>
  <div class="wrap article">
    <article class="article-body">{''.join(parts)}</article>
    <aside class="aside">
      <div class="aside-card"><p class="d4">{esc(box['h3'])}</p><p>{ctx.rich(box['p'])}</p>{book(ctx, box['btn'] or 'Book Now', 'btn small')}<a class="link phone" href="{TEL}">Call {PHONE}</a></div>
      {'<div><h3>Keep Reading</h3><div class="aside-list" style="margin-top:12px">%s</div></div>' % related if related else ''}
    </aside>
  </div>
</section>
<div class="solid">{closing(ctx, fin['h2'], fin['p'])}</div>'''
    return layout(ctx, a['meta'], body, 'article', '/articles/')


def p_about(ctx, d):
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return esc(v)
    rows = ''.join('<div><span>%s</span><span>%s</span></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    body = page_hero(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img'], wide=True) + f'''
<section class="sec-tight"><div class="wrap">{nums([(n['value'], n['label']) for n in ab['numbers']])}</div></section>
<section class="sec">
  <div class="wrap">
    <p class="statement" data-scrub>{ab['story'][1]}</p>
    <div class="two" style="margin-top:clamp(40px,6vw,100px)">
      <div class="prose" data-reveal>{''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:1] + ab['story'][2:])}</div>
      <div class="panel" style="padding:clamp(22px,2.4vw,36px)" data-reveal><p class="d3">{esc(ab['card']['h3'])}</p><p class="dim" style="margin-top:12px">{esc(ab['card']['p'])}</p></div>
    </div>
  </div>
</section>
<section class="sec solid">
  <div class="wrap two sticky">
    <div><h2 class="d2" data-split>{esc(ab['way']['h2'])}</h2><div class="actions" style="margin-top:28px" data-reveal>{book(ctx)}</div></div>
    {checks(ctx, ab['way']['list'])}
  </div>
</section>
<section class="sec">
  <div class="wrap two"><h2 class="d2" data-split>{esc(ab['details']['h2'])}</h2><div class="rows" data-reveal>{rows}</div></div>
</section>
{closing(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, 'about', '/about/')


def p_faq(ctx, d):
    f = d['faq']
    body = page_hero(ctx, [('', 'FAQ')], f['h1'], f['sub'], long=True) + f'''
<section class="sec-tight"><div class="wrap">{faq_block(ctx, f['items'], 'faq')}</div></section>
<section class="closing"><div class="wrap"><h2 class="d2" data-split>{esc(f['cta']['h2'])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(f['cta']['p'])}</p>
<div class="closing-row" data-reveal><a class="btn big" href="{ctx.page('/contact/')}">Contact Us{ARROW}</a>{call()}</div></div></section>'''
    return layout(ctx, f['meta'], body, 'faq', '/faq/')


def p_gallery(ctx, d):
    g = d['gallery']
    figs = ''.join('<button type="button" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_hero(ctx, [('', 'Gallery')], g['h1'], g['sub']) + ba_block(ctx, d) + f'''
<section class="sec"><div class="wrap"><div class="masonry">{figs}</div></div></section>
<div class="lightbox" role="dialog" aria-modal="true" aria-label="Photo"><img src="{ctx.asset(g['figs'][0]['img']['src'])}" alt=""><p></p><button class="btn small ghost" type="button">Close</button></div>
{closing(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, 'gallery', '/gallery/')


def p_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    body = page_hero(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="sec-tight"><div class="wrap">{nums(r['stats'])}</div></section>
<section class="sec-tight">
  <div class="wrap"><div class="sec-head split"><h2 class="d2" data-split>{esc(bk['reviews']['h2'])}</h2><p class="lead" data-reveal>{esc(bk['reviews']['p'])}</p></div></div>
  <div data-reveal>{quotes(ctx, bk['reviews'])}</div>
</section>
<section class="sec">
  <div class="wrap"><h2 class="d2" data-split>{esc(r['h2'])}</h2>
    <div class="panel" style="margin-top:clamp(28px,4vw,60px);overflow:hidden;min-height:200px;display:grid;place-items:center{'' if ctx.standalone else ';background:#fff'}" data-reveal>{frame(ctx, r['iframe'], 'Customer Reviews', '1000')}</div>
  </div>
</section>
<section class="closing"><div class="wrap"><h2 class="d2" data-split>{esc(r['rate']['text'][0])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(r['rate']['text'][1])}</p>
<div class="closing-row" data-reveal><a class="btn big" href="{esc(r['rate']['href'])}" target="_blank" rel="noopener">Rate us on Google{ARROW}</a>{book(ctx, 'Book Now', 'btn big ghost')}</div></div></section>'''
    return layout(ctx, r['meta'], body, 'reviews', '/reviews/')


def p_booking(ctx, d):
    b = d['booking']
    extra = f'''<div class="actions"><button class="btn big" type="button" data-demo-book>{esc(b['btn'])}{ARROW}</button>{call()}<a class="link" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp</a></div>
<p class="dim" style="max-width:40em">{esc(b['note'])}</p>'''
    assure = ''.join('<li><i></i>%s</li>' % esc(x) for x in b['assurances'])
    hero = f'''<section class="ph long">
  <div class="wrap"><div class="ph-text">
    {crumbs(ctx, [('', 'Book Online')])}
    <p class="tag">★★★★★ {esc(b['rating'])}</p>
    <h1 class="d2" data-split>{esc(b['h1'])}</h1>
    <p class="lead">{esc(b['promise'])}</p>
    {extra}
  </div></div>
  <div class="wrap" style="margin-top:clamp(30px,4vw,60px)"><ul class="readouts" style="grid-template-columns:repeat(auto-fit,minmax(240px,1fr))">{assure}</ul></div>
</section>'''
    body = hero + f'''
<section class="sec">
  <div class="wrap two sticky"><div><h2 class="d2" data-split>{esc(b['steps']['h2'])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(b['steps']['p'])}</p></div>{steps(b['steps']['items'])}</div>
</section>
{ba_block(ctx, d)}
<section class="sec">
  <div class="wrap two sticky"><div><h2 class="d2" data-split>{esc(b['included']['h2'])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(b['included']['p'])}</p></div>
  <div>{checks(ctx, b['included']['items'])}<p class="dim" style="margin-top:22px;max-width:46ch" data-reveal>{esc(b['included']['note'])}</p></div></div>
</section>
<section class="sec-tight">
  <div class="wrap"><div class="sec-head split"><h2 class="d2" data-split>{esc(b['reviews']['h2'])}</h2><p class="lead" data-reveal>{esc(b['reviews']['score'])} {esc(b['reviews']['count'])}. <a class="link" href="{ctx.page('/reviews/')}">Read all reviews</a></p></div></div>
  <div data-reveal>{quotes(ctx, b['reviews'])}</div>
</section>
{marquee([(x, None) for x in re.findall(r'<strong>(.*?)</strong>', b['band'])] * 2)}
<section class="sec">
  <div class="wrap two sticky"><div><h2 class="d2" data-split>{esc(b['faq']['h2'])}</h2></div>{faq_block(ctx, b['faq']['items'], 'booking-faq')}</div>
</section>
{closing(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body, 'booking', '/booking/')


def p_contact(ctx, d):
    c = d['contact']
    ways = ''.join(f'''<div class="way"><p class="tag">{esc(w['label'])}</p><a class="big" href="{esc(w['href'])}"{' target="_blank" rel="noopener"' if w['href'].startswith('http') else ''}>{esc(w['big'])}</a><p>{esc(w['desc'])}</p></div>''' for w in c['ways'])
    body = page_hero(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="sec-tight">
  <div class="wrap two">
    <div class="panel" style="padding:clamp(22px,3vw,48px)">
      <h2 class="d3">{esc(c['form_h2'])}</h2><p class="dim" style="margin:10px 0 28px">{esc(c['form_note'])}</p>
      <form class="form" id="contact-form" novalidate>
        <div class="grid">
          <div class="field"><label for="name">Full Name *</label><input id="name" name="name" type="text" autocomplete="name" required></div>
          <div class="field"><label for="email">Email *</label><input id="email" name="email" type="email" autocomplete="email" required></div>
          <div class="field"><label for="phone">Phone *</label><input id="phone" name="phone" type="tel" autocomplete="tel" required></div>
          <div class="field"><label for="phone2">Confirm Phone *</label><input id="phone2" name="phone2" type="tel" required></div>
          <div class="field"><label for="zip">ZIP code *</label><input id="zip" name="zip" type="text" inputmode="numeric" autocomplete="postal-code" required></div>
        </div>
        <fieldset><legend>Which service do you need? (select at least one) *</legend>
          <div class="picks">
            <label><input type="checkbox" id="svc-cleaning" name="service" value="cleaning"><span>Dryer Vent Cleaning</span></label>
            <label><input type="checkbox" id="svc-repair" name="service" value="repair"><span>Repair</span></label>
            <label><input type="checkbox" id="svc-install" name="service" value="install"><span>New Installation</span></label>
          </div></fieldset>
        <div class="field"><label for="message">How can we help? (optional)</label><textarea id="message" name="message"></textarea></div>
        <div><button class="btn big" type="submit">{esc(c['submit'])}{ARROW}</button></div>
      </form>
    </div>
    <div><h2 class="d3">Other Ways to Reach Us</h2><div class="ways" style="margin-top:24px">{ways}</div></div>
  </div>
</section>
{closing(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, 'contact', '/contact/')


def p_thanks(ctx, d):
    t = d['thanks']
    body = page_hero(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
<section class="sec"><div class="wrap two sticky"><div><h2 class="d2" data-split>{esc(t['next']['h2'])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(t['next']['p'])}</p></div>{steps(t['next']['steps'])}</div></section>
<section class="sec solid"><div class="wrap two sticky"><div><h2 class="d2" data-split>{esc(t['tips']['h2'])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(t['tips']['p'])}</p></div>{checks(ctx, t['tips']['items'])}</div></section>
<section class="closing"><div class="wrap"><h2 class="d2" data-split>{esc(t['help']['h'])}</h2><p class="lead" style="margin-top:24px" data-reveal>{esc(t['help']['p'])}</p><div class="closing-row" data-reveal><a class="btn big" href="{TEL}">Call {PHONE}{ARROW}</a></div></div></section>'''
    return layout(ctx, t['meta'], body, 'thanks')


def p_404(ctx, d):
    n = d['notfound']
    links = ''.join('<a href="%s"><span>%s</span></a>' % (ctx.page(l['href']), esc(l['title'])) for l in n['popular']['links'])
    body = f'''<section class="ph"><div class="wrap ph-text">
  <p class="big-code hollow" aria-hidden="true">404</p>
  <h1 class="d2" data-split>{esc(n['h1'])}</h1><p class="lead">{esc(n['sub'])}</p>
  <div class="actions"><a class="btn big" href="{ctx.page('/')}">Back to Home{ARROW}</a><a class="link" href="{ctx.page('/services/')}">View Services</a></div>
</div></section>
<section class="sec solid"><div class="wrap"><div class="sec-head split"><h2 class="d2" data-split>{esc(n['popular']['h2'])}</h2><p class="lead" data-reveal>{esc(n['popular']['p'])}</p></div><div class="hl" data-reveal>{links}</div></div></section>
{closing(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body, 'notfound')


# ---------------------------------------------------------------- build
def pages(d):
    out = [('', p_home, None), ('services/', p_services, None), ('areas/', p_areas, None), ('articles/', p_articles, None),
           ('about/', p_about, None), ('faq/', p_faq, None), ('gallery/', p_gallery, None), ('reviews/', p_reviews, None),
           ('booking/', p_booking, None), ('contact/', p_contact, None), ('thanks/', p_thanks, None)]
    out += [('services/%s/' % s['slug'], p_service, s) for s in d['services']]
    out += [('areas/%s/' % a['slug'], p_area, a) for a in d['areas']]
    out += [('articles/%s/' % a['slug'], p_article, a) for a in d['articles']]
    return out


def main():
    standalone = None
    if '--standalone' in sys.argv:
        standalone = os.path.abspath(sys.argv[sys.argv.index('--standalone') + 1])
    out_dir = standalone or HERE
    d = extract.everything()
    used = set()
    count = 0
    for path, fn, arg in pages(d):
        ctx = Ctx(path, bool(standalone), used)
        text = fn(ctx, d, arg) if arg is not None else fn(ctx, d)
        target = os.path.join(out_dir, path, 'index.html')
        os.makedirs(os.path.dirname(target), exist_ok=True)
        with open(target, 'w', encoding='utf-8') as fh:
            fh.write(text)
        count += 1
    ctx = Ctx('', bool(standalone), used)
    with open(os.path.join(out_dir, '404.html'), 'w', encoding='utf-8') as fh:
        fh.write(p_404(ctx, d))
    count += 1
    if standalone:
        for name in OWN:
            os.makedirs(os.path.dirname(os.path.join(out_dir, name)), exist_ok=True)
            shutil.copyfile(os.path.join(HERE, name), os.path.join(out_dir, name))
        for b in d['ba']:
            used.add(b.lstrip('/') + '-before.webp')
            used.add(b.lstrip('/') + '-after.webp')
        for rel in sorted(used):
            src = os.path.join(ROOT, rel)
            if os.path.exists(src):
                os.makedirs(os.path.dirname(os.path.join(out_dir, rel)), exist_ok=True)
                shutil.copyfile(src, os.path.join(out_dir, rel))
            else:
                print('missing asset:', rel)
    print('built %d pages in %s' % (count, out_dir))


if __name__ == '__main__':
    main()
