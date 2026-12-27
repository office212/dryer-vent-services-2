#!/usr/bin/env python3
"""Homepage-only redesign demo. Reads the live homepage (never writes to it) and writes demo-home/index.html.

    python3 demo-home/build.py                  -> demo-home/index.html (links point at the real site paths)
    python3 demo-home/build.py --standalone D   -> self-contained copy in D (relative files, absolute links to the live site)
"""
import html, os, re, shutil, sys
from bs4 import BeautifulSoup
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
SITE = 'https://www.dryer-ventservices.com'
BOOK = SITE + '/booking/'
PHONE, TEL, WA, MAIL = '347-244-9382', 'tel:+13472449382', 'https://wa.me/13472449382', 'office@dryer-ventservices.com'
FONTS = 'https://fonts.googleapis.com/css2?family=Big+Shoulders+Display:wght@800&family=Hanken+Grotesk:wght@400;600&family=JetBrains+Mono:wght@500&display=swap'
ARROW = '<svg class="arr" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12h16M13 5l7 7-7 7"/></svg>'
MARK = ('<svg class="brand-mark" viewBox="0 0 40 40" fill="none" aria-hidden="true"><circle cx="20" cy="20" r="18.5" stroke="currentColor" stroke-width="2"/>'
        '<path d="M8 15c6-3 10 3 16 0s6-2 8-1M8 21c6-3 10 3 16 0s6-2 8-1M8 27c6-3 10 3 16 0s6-2 8-1" stroke="#ff5b1f" stroke-width="2.2" stroke-linecap="round"/></svg>')


def esc(s):
    return html.escape(s or '', quote=True)


def txt(el):
    return re.sub(r'\s+', ' ', el.get_text(' ', strip=True)).strip() if el else ''


def soup(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as fh:
        return BeautifulSoup(fh.read(), 'html.parser')


def shrink(src, name, width, quality=72):
    """A smaller copy of a real site photo, written under demo-home/img/. The original is not changed."""
    out = os.path.join(HERE, 'img', name)
    im = Image.open(os.path.join(ROOT, src.lstrip('/'))).convert('RGB')
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    im.save(out, 'WEBP', quality=quality, method=6)
    orig = os.path.join(ROOT, src.lstrip('/'))
    if src.endswith('.webp') and os.path.getsize(orig) <= os.path.getsize(out):  # the original is already lighter: use it as is
        shutil.copyfile(orig, out)
        im = Image.open(orig)
    return 'img/' + name, im.width, im.height


def read_live():
    d = soup('index.html')
    head, m = d.head, d.main
    seo = [str(head.title)]
    for t in head.find_all(['meta', 'link']):
        s = str(t)
        if t.name == 'meta' and (t.get('name') in ('description',) or (t.get('property') or '').startswith('og:') or (t.get('name') or '').startswith('twitter:')):
            seo.append(s)
        if t.name == 'link' and t.get('rel') and t['rel'][0] == 'canonical':
            seo.append(s)
    ld = [str(s) for s in head.find_all('script', type='application/ld+json')]
    nav = [(a['href'], txt(a)) for a in d.select('header nav a')] or [(a['href'], txt(a)) for a in d.select('header a')[1:]]
    svc = m.select_one('.home-services-section')
    services = [{'href': a['href'], 'title': txt(a.select_one('.service-card-title')), 'desc': txt(a.select_one('.service-card-desc')),
                 'src': a.img['src'], 'alt': a.img.get('alt', '')} for a in svc.select('a.service-card')]
    faq = [{'q': txt(i.select_one('.faq-q span') or i.select_one('.faq-q')), 'a': txt(i.select_one('.faq-body'))} for i in m.select('.home-faq .faq-item')]
    foot = d.select_one('footer')
    cols = [{'h': txt(n.h3), 'links': [(a['href'], txt(a)) for a in n.select('a')]} for n in foot.select('nav')]
    bk = soup('booking/index.html')
    quotes = [{'text': txt(c.blockquote).strip('“”" '), 'when': txt(c.select_one('.reviewer small')),
               'name': txt(c.select_one('.reviewer')).replace(txt(c.select_one('.reviewer small')), '').strip()} for c in bk.select('.review-card')]
    rv = soup('reviews/index.html')
    stats = [[txt(x) for x in s.find_all(recursive=False)] for s in rv.select_one('.rating-strip-inner').find_all(recursive=False)]
    ai = soup('areas/index.html')
    areas = [(a['href'], txt(a.select_one('.area-card-title'))) for a in ai.select('a.area-card')]
    ba = sorted({n[:4] for n in os.listdir(os.path.join(ROOT, 'assets/img/before-after')) if n.endswith('-before.webp')})
    return {
        'seo': seo, 'ld': ld, 'nav': nav, 'services': services, 'faq': faq, 'cols': cols, 'quotes': quotes, 'stats': stats, 'areas': areas, 'ba': ba,
        'h1': txt(m.select_one('.hero-title')), 'sub': txt(m.select_one('.hero-sub')), 'trust': [txt(x) for x in m.select('.trust-item span')],
        'svc_h2': txt(svc.h2), 'svc_p': txt(svc.select_one('p.muted')),
        'ba_h2': txt(m.select_one('.home-ba h2')), 'ba_p': txt(m.select_one('.home-ba p.muted')),
        'ba_alt': (m.select_one('#ba-before-img').get('alt'), m.select_one('#ba-after-img').get('alt')),
        'faq_h2': txt(m.select_one('.home-faq h2')), 'faq_p': txt(m.select_one('.home-faq p.muted')),
        'rev_h2': txt(m.select_one('.home-reviews h2')), 'rev_p': txt(m.select_one('.home-reviews p.muted')),
        'areas_h1': txt(ai.select_one('.page-hero h1')),
        'foot_place': 'Staten Island, New York',
    }


def build(standalone=None):
    d = read_live()
    out_dir = standalone or HERE
    own = (lambda n: n) if standalone else (lambda n: '/demo-home/' + n)
    link = (lambda h: SITE + h if h.startswith('/') else h) if standalone else (lambda h: h)

    def go(h):  # every booking link goes to the live booking page
        return BOOK if h.rstrip('/') == '/booking' else link(h)

    port = shrink('/assets/img/before-after/%s-before.webp' % d['ba'][0], 'hero-vent.webp', 520, 68)
    cards = ''
    for i, s in enumerate(d['services']):
        p, w, h = shrink(s['src'], 'service-%d.webp' % (i + 1), 560, 70)
        cards += f'''<a class="svc" href="{go(s['href'])}"><img src="{own(p)}" alt="{esc(s['alt'])}" width="{w}" height="{h}" loading="lazy" decoding="async">
<span class="svc-in"><span class="d3">{esc(s['title'])}</span><span class="svc-p">{esc(s['desc'])}</span><span class="more">View Details {ARROW}</span></span></a>'''
    pairs = []
    for b in d['ba']:
        pb = shrink('/assets/img/before-after/%s-before.webp' % b, b + '-before.webp', 640, 50)
        shrink('/assets/img/before-after/%s-after.webp' % b, b + '-after.webp', 640, 50)
        pairs.append(own('img/' + b))
    Image.open(os.path.join(ROOT, 'logo.webp')).resize((300, 176), Image.LANCZOS).save(os.path.join(HERE, 'img', 'logo.webp'), 'WEBP', quality=82, method=6)

    nav = ''.join('<li><a href="%s"%s>%s</a></li>' % (go(h), ' aria-current="page"' if h == '/' else '', esc(n)) for h, n in d['nav'])
    readouts = ''.join('<li>%s</li>' % esc(t) for t in d['trust'])
    areas = ''.join('<li><a href="%s">%s</a></li>' % (go(h), esc(n)) for h, n in d['areas'])
    faq = ''.join('<details name="faq"%s><summary>%s</summary><p>%s</p></details>' % (' open' if i == 0 else '', esc(f['q']), esc(f['a'])) for i, f in enumerate(d['faq']))
    stats = ''
    for value, label in d['stats'][:2]:  # the other two figures already stand in the hero strip
        if value.lower().startswith('since '):
            value, label = value[6:], label + ' since'
        stats += '<div class="num"><b>%s</b><span>%s</span></div>' % (esc(value), esc(label))
    quotes = ''.join('<figure class="quote"><div class="stars" aria-label="5 out of 5 stars">★★★★★</div><blockquote>%s</blockquote><figcaption><b>%s</b> · %s · Google</figcaption></figure>' % (
        esc(q['text']), esc(q['name']), esc(q['when'])) for q in sorted(d['quotes'], key=lambda q: len(q['text']))[:3])
    cols = ''.join('<nav aria-label="%s"><h3>%s</h3><ul>%s</ul></nav>' % (esc(c['h']), esc(c['h']), ''.join('<li><a href="%s">%s</a></li>' % (go(h), esc(n)) for h, n in c['links'])) for c in d['cols'])
    seo = '\n'.join(d['seo'])
    search = '\n<meta name="claude:search" content="Homepage-only redesign demo for a dryer vent cleaning company: dark design with a live airflow background, real job photos, before and after slider, three services, service areas, FAQ and Google reviews. Light and fast on phones.">' if standalone else ''
    seo = seo.replace('</title>', '</title>' + search, 1)

    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{seo}
<meta name="robots" content="noindex, nofollow"><!-- demo copy only: the live page keeps "index, follow" -->
<meta name="theme-color" content="#07090d">
<link rel="icon" href="{link('/favicon.ico')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{own('home.css')}">
<link rel="preload" as="image" href="{own(port[0])}" fetchpriority="high">
{''.join(d['ld'])}
</head>
<body>
<a class="sr" href="#main">Skip to content</a>
<canvas class="air" id="air" aria-hidden="true"></canvas>
<header class="top">
  <a class="brand" href="{link('/')}" aria-label="Dryer Vent Services, home">{MARK}<span class="brand-name">Dryer Vent<br><span>Services</span></span></a>
  <a class="call" href="{TEL}">{PHONE}</a>
  <a class="btn small" href="{BOOK}">Book{ARROW}</a>
  <button class="menu-btn" type="button" aria-expanded="false" aria-controls="menu"><span class="bars" aria-hidden="true"></span><span class="menu-btn-label">Menu</span></button>
</header>
<nav class="menu" id="menu" aria-label="Main"><ul>{nav}</ul>
  <p class="menu-side"><a class="call big" href="{TEL}">{PHONE}</a><a href="mailto:{MAIL}">{MAIL}</a></p></nav>
<main id="main">
<section class="hero">
  <div class="port"><img src="{own(port[0])}" alt="{esc(d['ba_alt'][0])}" width="{port[1]}" height="{port[2]}" fetchpriority="high"></div>
  <div class="wrap hero-main">
    <h1 class="d1">{esc(d['h1'])}</h1>
    <div class="hero-row"><p class="lead">{esc(d['sub'])}</p>
      <div class="actions"><a class="btn big" href="{BOOK}">Book Now{ARROW}</a><a class="call link" href="{TEL}">Call {PHONE}</a></div></div>
  </div>
  <div class="wrap"><ul class="readouts">{readouts}</ul></div>
</section>

<section class="sec" id="services"><div class="wrap">
  <div class="head"><h2 class="d2">{esc(d['svc_h2'])}</h2><p class="lead">{esc(d['svc_p'])}</p></div>
  <div class="svcs" data-reveal>{cards}</div>
  <p class="after"><a class="link" href="{link('/services/')}">View All Services {ARROW}</a></p>
</div></section>

<section class="sec solid" id="before-after"><div class="wrap ba">
  <div class="ba-view" data-reveal data-pairs="{esc(','.join(pairs))}">
    <img class="ba-before" src="{pairs[0]}-before.webp" alt="{esc(d['ba_alt'][0])}" width="640" height="960" loading="lazy" decoding="async">
    <img class="ba-after" src="{pairs[0]}-after.webp" alt="{esc(d['ba_alt'][1])}" width="640" height="960" loading="lazy" decoding="async">
    <span class="ba-lab b">Before</span><span class="ba-lab a">After</span>
    <input type="range" min="0" max="100" value="50" step="0.1" aria-label="Slide between the before and after photo" id="ba-range">
    <div class="ba-handle" aria-hidden="true"></div>
  </div>
  <div class="ba-side">
    <h2 class="d2">{esc(d['ba_h2'])}</h2><p class="lead">{esc(d['ba_p'])}</p>
    <div class="ba-nav"><button type="button" id="ba-prev" aria-label="Previous job">←</button><span id="ba-count" aria-live="polite">1 / {len(pairs)}</span><button type="button" id="ba-next" aria-label="Next job">→</button></div>
    <p><a class="link" href="{link('/gallery/')}">See more photos {ARROW}</a></p>
  </div>
</div></section>

<section class="sec" id="areas"><div class="wrap">
  <div class="head"><h2 class="d2">{esc(d['areas_h1'])}</h2></div>
  <ul class="areas" data-reveal>{areas}</ul>
</div></section>

<section class="sec solid" id="faq"><div class="wrap two">
  <div><h2 class="d2">{esc(d['faq_h2'])}</h2><p class="lead" style="margin-top:18px">{esc(d['faq_p'])}</p><p class="after"><a class="link" href="{link('/faq/')}">View All FAQs {ARROW}</a></p></div>
  <div class="faq" data-reveal>{faq}</div>
</div></section>

<section class="sec" id="reviews"><div class="wrap">
  <div class="head"><h2 class="d2">{esc(d['rev_h2'])}</h2><p class="lead">{esc(d['rev_p'])}</p></div>
  <div class="nums" data-reveal>{stats}</div>
  <div class="quotes" data-reveal>{quotes}</div>
  <p class="after"><a class="link" href="{link('/reviews/')}">Read All Reviews {ARROW}</a></p>
</div></section>
</main>
<footer class="foot"><div class="wrap">
  <a class="foot-call" href="{TEL}" aria-label="Call {PHONE}">{PHONE}</a>
  <div class="actions" style="margin-top:24px"><a class="btn big" href="{BOOK}">Book Online Now{ARROW}</a><a class="link" href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></div>
  <div class="foot-grid">
    <div><span class="foot-logo"><img src="{own('img/logo.webp')}" alt="Dryer Vent Services logo" width="150" height="88" loading="lazy"></span><p>{d['foot_place']}<br>Serving homes across the area</p></div>
    {cols}
    <div><h3>Get in Touch</h3><ul><li><a href="{TEL}">{PHONE}</a></li><li><a href="mailto:{MAIL}">{MAIL}</a></li><li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
  </div>
  <div class="foot-base"><span>© <span data-year>2026</span> Dryer Vent Services. All rights reserved.</span><span>Cleaning - Repairs - Installations</span><a href="https://pro.housecallpro.com/DryerVentServices/556059/terms" target="_blank" rel="noopener">Terms and conditions</a></div>
</div></footer>
<nav class="dock" aria-label="Quick actions"><a href="{BOOK}">Book Now</a><a href="{TEL}">Call</a><a href="{WA}" target="_blank" rel="noopener">WhatsApp</a></nav>
<div class="demo-flag">Demo</div>
<script src="{own('air.js')}" defer></script>
<script src="{own('home.js')}" defer></script>
</body>
</html>
'''
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, 'index.html'), 'w', encoding='utf-8') as fh:
        fh.write(page)
    if standalone:
        for n in ['home.css', 'home.js', 'air.js']:
            shutil.copyfile(os.path.join(HERE, n), os.path.join(out_dir, n))
        shutil.copytree(os.path.join(HERE, 'img'), os.path.join(out_dir, 'img'), dirs_exist_ok=True)
    print('built', os.path.join(out_dir, 'index.html'))


if __name__ == '__main__':
    build(os.path.abspath(sys.argv[sys.argv.index('--standalone') + 1]) if '--standalone' in sys.argv else None)
