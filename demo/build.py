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
FONTS = ('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:opsz,wght@12..96,400..800'
         '&family=Instrument+Sans:wght@400..700&family=Instrument+Serif:ital@1&display=swap')
OWN = ['site.css', 'site.js']
ARROW = '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="square" aria-hidden="true"><path d="M4 12h15M13 6l6 6-6 6"/></svg>'
NAV = [('/services/', 'Services'), ('/areas/', 'Service Areas'), ('/gallery/', 'Gallery'), ('/reviews/', 'Reviews'),
       ('/articles/', 'Articles'), ('/about/', 'About'), ('/faq/', 'FAQ'), ('/contact/', 'Contact')]


def esc(s):
    return html.escape(s or '', quote=True)


def accent(s):
    """Heading text with its last word set in the italic accent face."""
    words = (s or '').split()
    if len(words) < 3:
        return esc(s)
    return '%s <em>%s</em>' % (esc(' '.join(words[:-1])), esc(words[-1]))


def plain(s):
    return re.sub(r'<[^>]+>', '', s or '')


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

    def img(self, im, cls='', lazy=True):
        if not im or not im.get('src'):
            return ''
        wh = ' width="%s" height="%s"' % (im['w'], im['h']) if im.get('w') and im.get('h') else ''
        return '<img src="%s" alt="%s"%s%s%s decoding="async">' % (
            self.asset(im['src']), esc(im.get('alt', '')), wh, ' class="%s"' % cls if cls else '', ' loading="lazy"' if lazy else '')


# ---------------------------------------------------------------- shared parts
def book(ctx, label='Book Now', cls='btn'):
    return '<a class="%s" href="%s">%s%s</a>' % (cls, ctx.page('/booking/'), esc(label), ARROW)


def call(label='Call ' + PHONE):
    return '<a class="tel" href="%s">%s</a>' % (TEL, esc(label))


def more(ctx, href, label):
    return '<a class="more" href="%s">%s%s</a>' % (ctx.page(href), esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.page('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.page(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % '<i aria-hidden="true">/</i>'.join(parts)


def page_hero(ctx, trail, h1, sub='', photo=None, photo_src=None, extra='', actions=True, btn='Book Now'):
    pic = ''
    if photo:
        pic = '<figure class="ph-photo">%s</figure>' % ctx.img(photo, lazy=False)
    elif photo_src:
        pic = '<figure class="ph-photo"><img src="%s" alt="" decoding="async"></figure>' % ctx.asset(photo_src)
    act = '<div class="actions">%s%s</div>' % (book(ctx, btn), call()) if actions else ''
    return f'''<section class="ph dark{' has-photo' if pic else ''}">
  <div class="wrap">
    {crumbs(ctx, trail)}
    <div class="ph-grid">
      <div class="ph-text">
        <h1 class="h1">{accent(h1)}</h1>
        {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
        {extra}{act}
      </div>
      {pic}
    </div>
  </div>
</section>'''


def section(head, body, cls='', lead='', side=''):
    """A ruled section: heading on the left, content on the right."""
    return f'''<section class="sec {cls}"><div class="wrap">
  <div class="cols">
    <div class="cols-head"><h2 class="h2">{accent(head)}</h2>{'<p class="lead">%s</p>' % lead if lead else ''}{side}</div>
    <div class="cols-body" data-reveal>{body}</div>
  </div>
</div></section>'''


def block(head, body, cls='', lead='', side=''):
    """A ruled section: heading row on top, full-width content below."""
    return f'''<section class="sec {cls}"><div class="wrap">
  <div class="head"><h2 class="h2">{accent(head)}</h2>{'<p class="lead">%s</p>' % lead if lead else ''}{side}</div>
  <div data-reveal>{body}</div>
</div></section>'''


def closing(ctx, h2, p='', btn='Book Now', demo_book=False, first=None):
    b = ('<button class="btn ink" type="button" data-demo-book>%s%s</button>' % (esc(btn), ARROW)) if demo_book else book(ctx, btn, 'btn ink')
    return f'''<section class="closing">
  <canvas class="flow" data-flow aria-hidden="true"></canvas>
  <div class="wrap closing-in">
    <div><h2 class="h1">{accent(h2)}</h2>{'<p class="lead">%s</p>' % esc(p) if p else ''}</div>
    <div class="closing-act">{first or b}<a class="tel" href="{TEL}">Call {PHONE}</a><a class="tel" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></div>
  </div>
</section>'''


def faq_block(ctx, items, name):
    out = ['<div class="faq">']
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary>%s</summary><div class="ans">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    out.append('</div>')
    return ''.join(out)


def ba(ctx, d, lazy=True, hero=False):
    """Before/after slider over the real job photos. One pair is loaded at a time."""
    pairs = [ctx.asset(b + '-after.webp')[:-len('-after.webp')] for b in d['ba']]
    for b in d['ba']:
        ctx.asset(b + '-before.webp')
    alt = d['home']['ba_first']
    lz = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    ring = ('<svg class="ba-ring" viewBox="0 0 400 400" aria-hidden="true"><defs><path id="ring" d="M200,200 m-186,0 a186,186 0 1,1 372,0 a186,186 0 1,1 -372,0"/></defs>'
            '<text><textPath href="#ring" textLength="1160">Before and after  ·  Drag the slider  ·  18 real jobs  ·  Before and after  ·  Drag the slider  ·  18 real jobs  ·</textPath></text></svg>') if hero else ''
    strip = '' if hero else '<div class="flowbar"><span>Airflow</span><canvas class="flow" data-flow="ba" aria-hidden="true"></canvas></div>'
    return f'''<figure class="ba{' round' if hero else ''}" data-pairs="{esc(','.join(pairs))}">
  {ring}<div class="ba-view">
    <img class="ba-before" src="{pairs[0]}-before.webp" alt="{esc(alt['before'])}" width="800" height="1200"{lz} decoding="async">
    <img class="ba-after" src="{pairs[0]}-after.webp" alt="{esc(alt['after'])}" width="800" height="1200"{lz} decoding="async">
    <span class="ba-lab b">Before</span><span class="ba-lab a">After</span>
    <input type="range" min="0" max="100" value="50" step="0.1" aria-label="Slide between the before and after photo">
    <div class="ba-handle" aria-hidden="true"></div>
  </div>
  <figcaption class="ba-bar"><span class="ba-count" aria-live="polite">Job 1 of {len(pairs)}</span>
    <span class="ba-nav"><button type="button" class="ba-prev" aria-label="Previous job">←</button><button type="button" class="ba-next" aria-label="Next job">→</button></span></figcaption>
  {strip}
</figure>'''


def ba_section(ctx, d, h2='Before and After', p='Drag the slider to see the difference.'):
    return section(h2, ba(ctx, d), 'ba-sec', esc(p), '<p>%s</p>' % more(ctx, '/gallery/', 'See more photos'))


def quotes(rev, limit=None):
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="quotes rail" tabindex="0" role="region" aria-label="Customer reviews, scroll sideways">%s</div>' % ''.join(
        '<figure class="quote"><blockquote>%s</blockquote><figcaption><b>%s</b><span>%s · Google · <span class="stars" aria-label="5 out of 5 stars">★★★★★</span></span></figcaption></figure>' % (
            esc(r['text']), esc(r['name'].replace(r['when'], '').strip()), esc(r['when'])) for r in items)


def nums(stats):
    out = []
    for value, label in stats:
        if value.lower().startswith('since '):
            value, label = value[6:], label + ' since'
        out.append('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)))
    return '<dl class="nums">%s</dl>' % ''.join(out)


def checks(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def steps(items, row=False):
    return '<ol class="steps%s">%s</ol>' % (' row' if row else '', ''.join(
        '<li><h3 class="h3">%s</h3><p>%s</p></li>' % (esc(s['h']), esc(s['p'])) for s in items))


def index_rows(ctx, rows):
    """Services as a numbered index: name, one line, a real photo."""
    return '<div class="index">%s</div>' % ''.join(
        f'''<a class="index-row" href="{ctx.page(r['href'])}"><span class="index-n">{i + 1:02d}</span><span class="index-t h3">{esc(r['title'])}</span>
<span class="index-d">{esc(r['desc'])}</span><span class="index-img">{ctx.img(r['img'])}</span>{ARROW}</a>''' for i, r in enumerate(rows))


def cards(ctx, items, cls='', eager=0):
    return '<div class="cards %s">%s</div>' % (cls, ''.join(
        f'''<a class="card" href="{ctx.page(c['href'])}"><span class="card-img">{ctx.img(c['img'], lazy=i >= eager)}</span><span class="card-t h3">{esc(c['title'])}</span><span class="card-d">{esc(c['desc'])}</span></a>'''
        for i, c in enumerate(items)))


def dir_pic(ctx, groups):
    first = groups[0]['cards'][0]['img']
    return '<figure class="dir-pic" aria-hidden="true"><img src="%s" alt="" loading="lazy" decoding="async"></figure>' % ctx.asset(first['src'])


def directory(ctx, groups, skip=''):
    out = ''
    for g in groups:
        links = ''.join('<li><a href="%s" data-img="%s">%s%s</a></li>' % (ctx.page(c['href']), ctx.asset(c['img']['src']), esc(c['title']), ARROW) for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div><h3 class="label">%s</h3><ul>%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), links)
    return '<div class="dir">%s</div>' % out


def marquee(items):
    """A moving band of links. The row is written twice so the loop has no seam."""
    def row(hidden):
        return '<div%s>%s</div>' % (' aria-hidden="true"' if hidden else '', ''.join(
            '<a href="%s"%s>%s</a><i></i>' % (href, ' tabindex="-1"' if hidden else '', esc(label)) for label, href in items))
    return '<div class="mq"><div class="mq-track">%s%s</div></div>' % (row(False), row(True))


def frame(ctx, src, title, height):
    if ctx.standalone:
        return '<p class="note">This spot shows a live frame from another site (%s). It is left out of this preview copy and appears in the version that runs from the repository.</p>' % esc(title)
    return '<iframe data-src="%s" title="%s" height="%s" loading="lazy"></iframe>' % (esc(src), esc(title), height)


def layout(ctx, meta, body, kind, current=''):
    def cur(href):
        return ' aria-current="page"' if href == current else ''
    nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.page(h), cur(h), n) for h, n in NAV)
    svc = ''.join('<li><a href="%s">%s</a></li>' % (ctx.page(h), n) for h, n in [
        ('/services/cleaning/', 'Dryer Vent Cleaning'), ('/services/repairs/', 'Vent Repair'), ('/services/installations/', 'Vent Installation'),
        ('/areas/', 'Service Areas'), ('/booking/', 'Book Online')])
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.page(h), n) for h, n in [
        ('/', 'Home'), ('/about/', 'About'), ('/gallery/', 'Gallery'), ('/reviews/', 'Reviews'), ('/faq/', 'FAQ'), ('/articles/', 'Articles')])
    search = ('\n<meta name="claude:search" content="Demo of a full redesign of a dryer vent cleaning company website, 58 pages. Deep navy, cream and orange colour blocks with large rounded job photos; '
              'the homepage opens on a round before and after slider over airflow lines that bend around the pointer. Browse services, service areas, articles, gallery, reviews, booking and contact from the top menu.">'
              if ctx.standalone and ctx.path == '' and kind == 'home' else '')
    logo = ctx.asset('/logo.webp')
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Demo: {esc(meta['title'])}</title>{search}
<meta name="description" content="{esc(meta['description'])}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#0e1f3d">
<link rel="icon" href="{ctx.asset('/favicon.ico')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{ctx.own('site.css')}">
</head>
<body class="pg-{kind}">
<a class="sr" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap top-in">
    <a class="brand" href="{ctx.page('/')}" aria-label="Dryer Vent Services, home"><img src="{logo}" alt="Dryer Vent Services" width="600" height="351"></a>
    <nav class="top-nav" id="nav" aria-label="Main">{nav}</nav>
    <a class="top-tel" href="{TEL}">{PHONE}</a>
    {book(ctx, 'Book', 'btn small')}
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="nav">Menu</button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="foot">
  <div class="wrap">
    <div class="foot-grid">
      <div><span class="foot-logo"><img src="{logo}" alt="Dryer Vent Services logo" width="600" height="351" loading="lazy"></span>
        <p>Staten Island, New York<br>Serving homes across the area</p></div>
      <nav aria-label="Explore"><h3 class="label">Explore</h3><ul>{explore}</ul></nav>
      <nav aria-label="Services"><h3 class="label">Services</h3><ul>{svc}</ul></nav>
      <div><h3 class="label">Get in touch</h3><ul><li><a href="{TEL}">{PHONE}</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li><li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
    </div>
    <div class="foot-base"><span>© <span data-year>2026</span> Dryer Vent Services. All rights reserved.</span><span>Cleaning - Repairs - Installations</span><a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></div>
  </div>
</footer>
<nav class="dock" aria-label="Quick actions"><a href="{ctx.page('/booking/')}">Book Now</a><a href="{TEL}">Call</a><a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></nav>
<div class="demo-flag">Demo</div>
<div class="toast" role="status" aria-live="polite"></div>
<script src="{ctx.own('site.js')}" defer></script>
</body>
</html>
'''


# ---------------------------------------------------------------- pages
def p_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    facts = ''.join('<li>%s</li>' % esc(t) for t in h['trust'])
    areas = [(c['title'], ctx.page(c['href'])) for g in ai['groups'] for c in g['cards']]
    badge = ab['numbers'][1]
    body = f'''<section class="hero dark">
  <canvas class="flow" data-flow="hero" aria-hidden="true"></canvas>
  <div class="wrap hero-grid">
    <div class="hero-text">
      <p class="kicker"><span class="stars" aria-hidden="true">★★★★★</span> {esc(h['trust'][2])}</p>
      <h1 class="h1">{accent(h['h1'])}</h1>
      <p class="lead">{esc(h['sub'])}</p>
      <div class="actions">{book(ctx, 'Book Now', 'btn big')}{call()}</div>
    </div>
    {ba(ctx, d, lazy=False, hero=True)}
  </div>
  <div class="wrap"><ul class="facts">{facts}</ul></div>
</section>
{marquee(areas)}
{block('What We Do', index_rows(ctx, si['rows']), 'first', esc(si['sub']))}
{block(cl['process']['h2'], '<div data-proc><div class="proc-flow"><span class="label">Airflow</span><canvas class="flow" data-flow="proc" aria-hidden="true"></canvas><b data-proc-word aria-hidden="true"></b></div>%s</div>' % steps(cl['process']['steps'], row=True), 'dark', esc(cl['process']['p']))}
<section class="sec"><div class="wrap"><div class="about-row">
  <figure data-reveal>{ctx.img(ab['img'])}<figcaption class="badge"><b>{esc(badge['value'])}</b><span>{esc(badge['label'])}</span></figcaption></figure>
  <div><p class="statement">{ctx.rich(ab['story'][1])}</p><p>{more(ctx, '/about/', ab['h1'])}</p></div>
</div></div></section>
{block('Customer Reviews', nums(rv['stats'][:2]) + quotes(bk['reviews'], 3) + '<p class="after">%s</p>' % more(ctx, '/reviews/', 'Read All Reviews'), 'sand', esc(bk['reviews']['p']))}
{section(ai['h1'], directory(ctx, ai['groups']), '', esc(ai['sub']), dir_pic(ctx, ai['groups']))}
{section('Frequently Asked Questions', faq_block(ctx, h['faq'], 'home-faq'), '', '', '<p>%s</p>' % more(ctx, '/faq/', 'View All FAQs'))}
{closing(ctx, ab['cta']['h2'])}'''
    return layout(ctx, h['meta'], body, 'home', '/')


def p_services(ctx, d):
    si = d['services_index']
    body = page_hero(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="sec first"><div class="wrap" data-reveal>{index_rows(ctx, si['rows'])}</div></section>
{ba_section(ctx, d)}
{closing(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, 'services', '/services/')


def p_service(ctx, d, s):
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']) + checks(ctx, s['why']['list'])
    body = page_hero(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], '<div class="prose">%s</div>' % why, 'first')}
{section(s['process']['h2'], steps(s['process']['steps']), 'dark', esc(s['process']['p']))}
{block(d['services_index']['h1'], index_rows(ctx, others[:3]), '', '', '<p>%s</p>' % more(ctx, '/services/', 'View All Services'))}
{closing(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, 'service', '/services/')


def p_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(block(g['h2'], cards(ctx, g['cards'], eager=3 if i == 0 else 0), 'first' if i == 0 else '', esc(g['p'])) for i, g in enumerate(ai['groups']))
    body = page_hero(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + closing(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, 'areas', '/areas/')


def p_area(ctx, d, a):
    zones = '<dl class="zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    extra = '<p class="label">%s</p>' % esc(a['label']) if a['label'] else ''
    body = page_hero(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo_src=a['photo'], extra=extra, btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, 'first', esc(a['serve']['p']))}
{section(a['why']['h3'], checks(ctx, a['why']['list']), 'dark', '', '<div class="actions">%s</div>' % book(ctx, a['why']['btn'] or 'Book Now'))}
{block(a['map']['h2'], '<div class="map">%s</div>' % frame(ctx, a['map']['src'], 'Map of the coverage area', '100%'), '', esc(a['map']['p']))}
{section(d['areas_index']['h1'], directory(ctx, d['areas_index']['groups'], skip=a['slug']), '', '', dir_pic(ctx, d['areas_index']['groups']))}
{closing(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, 'area', '/areas/')


def p_articles(ctx, d):
    ax = d['articles_index']
    body = page_hero(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
<section class="sec first"><div class="wrap">{cards(ctx, ax['cards'], 'lead-first', eager=3)}</div></section>
{closing(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, ax['meta'], body, 'articles', '/articles/')


def p_article(ctx, d, a):
    parts = []
    first_img = True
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
    related = ''.join('<li><a href="%s">%s</a></li>' % (ctx.page(r['href']), esc(r['title'])) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = '<div class="progress" aria-hidden="true"></div>' + page_hero(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False) + f'''
<section class="sec first" data-progress-for>
  <div class="wrap article">
    <article class="prose">{''.join(parts)}</article>
    <aside class="aside">
      <div class="aside-card"><p class="h3">{esc(box['h3'])}</p><p>{ctx.rich(box['p'])}</p>{book(ctx, box['btn'] or 'Book Now')}<a class="tel" href="{TEL}">Call {PHONE}</a></div>
      {'<div><h3 class="label">Keep Reading</h3><ul class="aside-list">%s</ul></div>' % related if related else ''}
    </aside>
  </div>
</section>
{closing(ctx, fin['h2'], fin['p'])}'''
    return layout(ctx, a['meta'], body, 'article', '/articles/')


def p_about(ctx, d):
    ab = d['about']

    def cell(v):
        if '@' in v:
            return '<a href="mailto:%s">%s</a>' % (esc(v), esc(v))
        if v.startswith('347'):
            return '<a href="%s">%s</a>' % (TEL, esc(v))
        return esc(v)
    rows = '<dl class="rows">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = '<p class="statement">%s</p><div class="prose">%s</div><div class="callout"><p class="h3">%s</p><p>%s</p></div>' % (
        ctx.rich(ab['story'][1]), ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:1] + ab['story'][2:]), esc(ab['card']['h3']), esc(ab['card']['p']))
    body = page_hero(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="sec first"><div class="wrap" data-reveal>{nums([(n['value'], n['label']) for n in ab['numbers']])}</div></section>
<section class="sec"><div class="wrap"><div class="story" data-reveal>{story}</div></div></section>
{section(ab['way']['h2'], checks(ctx, ab['way']['list']), 'dark', '', '<div class="actions">%s</div>' % book(ctx))}
{section(ab['details']['h2'], rows)}
{closing(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, 'about', '/about/')


def p_faq(ctx, d):
    f = d['faq']
    body = page_hero(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="sec first"><div class="wrap narrow" data-reveal>{faq_block(ctx, f['items'], 'faq')}</div></section>
{closing(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="btn ink" href="%s">Contact Us%s</a>' % (ctx.page('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, 'faq', '/faq/')


def p_gallery(ctx, d):
    g = d['gallery']
    figs = ''.join('<button type="button" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_hero(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="sec first"><div class="wrap"><div class="masonry">{figs}</div></div></section>
{ba_section(ctx, d).replace(more(ctx, '/gallery/', 'See more photos'), '')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.asset(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="btn small light">Close</button></form></dialog>
{closing(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, 'gallery', '/gallery/')


def p_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="btn ink" href="%s" target="_blank" rel="noopener">Rate us on Google%s</a>' % (esc(r['rate']['href']), ARROW)
    body = page_hero(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="sec first"><div class="wrap" data-reveal>{nums(r['stats'])}</div></section>
{block(bk['reviews']['h2'], quotes(bk['reviews']), 'sand', esc(bk['reviews']['p']))}
{block(r['h2'], '<div class="embed">%s</div>' % frame(ctx, r['iframe'], 'Customer Reviews', '1000'))}
{closing(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, 'reviews', '/reviews/')


def p_booking(ctx, d):
    b = d['booking']
    assure = ''.join('<li>%s</li>' % esc(x) for x in b['assurances'])
    hero = f'''<section class="ph dark"><div class="wrap">
  {crumbs(ctx, [('', 'Book Online')])}
  <div class="ph-grid"><div class="ph-text">
    <h1 class="h1">{accent(b['h1'])}</h1>
    <p class="lead">{esc(b['promise'])}</p>
    <div class="actions"><button class="btn big" type="button" data-demo-book>{esc(b['btn'])}{ARROW}</button>{call()}<a class="tel" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp</a></div>
    <p class="fine">{esc(b['note'])}</p>
    <p class="fine"><span class="stars" aria-hidden="true">★★★★★</span> {esc(b['rating'])}</p>
  </div></div>
  <ul class="facts wide">{assure}</ul>
</div></section>'''
    band = '<ul class="facts wide">%s</ul>' % ''.join('<li>%s</li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = hero + f'''
{section(b['steps']['h2'], steps(b['steps']['items']), 'first', esc(b['steps']['p']))}
{ba_section(ctx, d)}
{section(b['included']['h2'], checks(ctx, b['included']['items']) + '<p class="fine">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']))}
{block(b['reviews']['h2'], quotes(b['reviews']) + band, 'sand', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more(ctx, '/reviews/', 'Read all reviews')))}
{section(b['faq']['h2'], faq_block(ctx, b['faq']['items'], 'booking-faq'))}
{closing(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body, 'booking', '/booking/')


def p_contact(ctx, d):
    c = d['contact']
    ways = ''.join(f'''<div><dt>{esc(w['label'])}</dt><dd><a href="{esc(w['href'])}"{' target="_blank" rel="noopener"' if w['href'].startswith('http') else ''}>{esc(w['big'])}</a><span>{esc(w['desc'])}</span></dd></div>''' for w in c['ways'])
    body = page_hero(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="sec first"><div class="wrap contact">
  <div>
    <h2 class="h2">{esc(c['form_h2'])}</h2><p class="lead">{esc(c['form_note'])}</p>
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
  <div><h2 class="h3">Other Ways to Reach Us</h2><dl class="ways">{ways}</dl></div>
</div></section>
{closing(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, 'contact', '/contact/')


def p_thanks(ctx, d):
    t = d['thanks']
    body = page_hero(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], steps(t['next']['steps']), 'first', esc(t['next']['p']))}
{section(t['tips']['h2'], checks(ctx, t['tips']['items']), 'dark', esc(t['tips']['p']))}
{closing(ctx, t['help']['h'], t['help']['p'], first='<a class="btn ink" href="%s">Call %s%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, t['meta'], body, 'thanks')


def p_404(ctx, d):
    n = d['notfound']
    links = '<div class="dir one"><div><ul>%s</ul></div></div>' % ''.join('<li><a href="%s">%s%s</a></li>' % (ctx.page(l['href']), esc(l['title']), ARROW) for l in n['popular']['links'])
    body = f'''<section class="ph dark"><div class="wrap"><div class="ph-grid"><div class="ph-text">
  <p class="kicker">Error 404</p>
  <h1 class="h1">{accent(n['h1'])}</h1><p class="lead">{esc(n['sub'])}</p>
  <div class="actions"><a class="btn big" href="{ctx.page('/')}">Back to Home{ARROW}</a>{more(ctx, '/services/', 'View Services')}</div>
</div></div></div></section>
{section(n['popular']['h2'], links, 'first', esc(n['popular']['p']))}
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
