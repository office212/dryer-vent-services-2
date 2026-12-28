"""GAZETTE: the site as a newspaper. See DESIGN.md for the system. Shared pieces first, then one function per page type."""
from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Gloock&family=Libre+Franklin:wght@600..800&family=Newsreader:ital,opsz,wght@0,6..72,400..600;1,6..72,400..600&display=swap'
THEME_COLOR = '#c8281e'
ARROW = ''   # buttons and links carry no arrow in this design
SCISSORS = ('<svg class="scissors" viewBox="0 0 48 32" width="42" height="28" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">'
            '<circle cx="8" cy="7.5" r="5"/><circle cx="8" cy="24.5" r="5"/><path d="M12.4 10 45 25.5M12.4 22 45 6.500"/><circle cx="24.500" cy="16" r="1" fill="currentColor"/></svg>')
INK_JS = "document.documentElement.className+=' js'"


# ------------------------------------------------------------------ pieces used on many pages
def layout(ctx, meta, body, current=''):
    """The whole document: head, edition band, nameplate (home), sticky bar with the navigation, main, footer, scripts."""
    home = ctx.kind == 'home'
    nav = ''.join('<a href="%s"%s>%s</a>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    logo = {'src': 'logo.webp', 'alt': 'Dryer Vent Services'}
    nameplate = f"""<div class="nameplate wrap">
  <a class="ear ear-logo" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img(logo, lazy=False)}</a>
  <a class="name" href="{ctx.url('/')}">Dryer Vent Services</a>
  <a class="ear ear-box" href="{ctx.url('/reviews/')}"><span aria-hidden="true" class="stars">★★★★★</span> Rated 5.0 on Google <span>103 reviews</span></a>
</div>""" if home else ''
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, '<script>' + INK_JS + '</script>')}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<div class="edition"><p class="wrap"><span>Staten Island, New York</span><span class="ed-mid">Serving NY &amp; NJ Since 2020</span><a href="{TEL}">{PHONE}</a></p></div>
<header class="site-header">
{nameplate}
<div class="bar"><div class="bar-in wrap">
  <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img(logo, lazy=False)}</a>
  <p class="bar-tag">Cleaning - Repairs - Installations</p>
  <nav class="site-nav" id="site-nav" aria-label="Main">
    <div class="nav-links">{nav}</div>
    <div class="nav-foot"><a class="nav-tel" href="{TEL}">{PHONE}</a>{book_link(ctx, 'Book Online Now')}</div>
  </nav>
  {book_link(ctx, 'Book Now', 'button small bar-book')}
  <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="mb-lines" aria-hidden="true"></span><span class="mb-text">Menu</span></button>
</div></div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer"><div class="wrap">
  <p class="foot-name" aria-hidden="true">Dryer Vent Services</p>
  <div class="footer-grid">
    <div class="foot-id"><a class="plaque" href="{ctx.url('/')}" aria-label="Home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a><p>Staten Island, New York<br>Serving homes across the area</p></div>
    <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
    <div class="foot-touch"><h2>Get in touch</h2><ul>
      <li><a class="foot-tel" href="{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
  </div>
  <p class="footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
</div></footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
"""


def book_link(ctx, label='Book Now', cls='button'):
    return '<a class="%s" href="%s">%s</a>' % (cls, ctx.url('/booking/'), esc(label))


def call_link(label='Call ' + PHONE, cls='button line'):
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s">%s</a>' % (ctx.url(href), esc(label))


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span aria-hidden="true">/</span> '.join(parts)


def plate(ctx, photo, cls='', cap='', lazy=True, spot='', button=False, pos=''):
    """A photo printed in halftone that develops into colour (script.js). Without the script it is a plain colour photo.
    spot='x,y,r' (fractions of the width/height, radius as a fraction of the width) leaves one area in colour from the start.
    button=True for a photo that stands alone; leave it off inside links."""
    if isinstance(photo, str):
        photo = {'src': photo, 'alt': ''}
    style = ' style="object-position:%s"' % pos if pos else ''
    btn = '<button type="button" class="develop" aria-pressed="false">Show in color</button>' if button else ''
    foot = '<figcaption>%s%s</figcaption>' % ('<span class="cap">%s</span>' % esc(cap) if cap else '', btn) if (cap or btn) else ''
    tag = 'figure' if foot else 'div'
    return '<%s class="plate %s" data-plate%s><div class="plate-frame">%s</div>%s</%s>' % (
        tag, cls, ' data-spot="%s"' % spot if spot else '', ctx.img(photo, lazy=lazy, attrs=style.strip()), foot, tag)


def flag(title, lead='', cls=''):
    """Opening of a section: double rule, large title, italic standfirst."""
    return '<header class="flag %s"><h2>%s</h2>%s</header>' % (cls, esc(title), '<p class="standfirst">%s</p>' % lead if lead else '')


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra=''):
    """Top of every inner page: breadcrumb, headline, deck, and a halftone photo where the live page has one."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    alt = photo.get('alt', '') if isinstance(photo, dict) else ''
    return f"""<section class="page-header wrap{' with-photo' if photo else ''}">
  {crumbs(ctx, trail)}
  <h1>{esc(h1)}</h1>
  <div class="ph-text">{extra}{'<p class="deck">%s</p>' % esc(sub) if sub else ''}{act}</div>
  {plate(ctx, photo, 'page-photo', alt, lazy=False, button=True) if photo else ''}
</section>"""


def section(title, body, sid='', lead='', cls=''):
    return f"""<section class="section wrap {cls}"{' id="%s"' % sid if sid else ''}>
  {flag(title, lead)}
  {body}
</section>"""


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing coupon. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="button big" type="button" data-demo-book>%s</button>' % esc(btn)) if demo_book else book_link(ctx, btn, 'button big')
    return f"""<section class="cta wrap"{' id="%s"' % sid if sid else ''}><div class="coupon">
  {SCISSORS}
  <div class="coupon-text"><h2>{esc(h2)}</h2>{'<p>%s</p>' % esc(p) if p else ''}</div>
  <div class="coupon-act"><a class="coupon-tel" href="{TEL}"><span>Call</span> {PHONE}</a>
    <p class="actions">{first or b} <a class="button line" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp</a></p></div>
</div></section>"""


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary>%s</summary><div class="answer">%s</div></details>' % (name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


BA_THUMBS = ['ba01', 'ba07', 'ba13', 'ba15', 'ba16', 'ba18']


def before_after(ctx, d, lazy=True, thumbs=True, start='ba01'):
    """Before/after comparison over the 18 real jobs. The range input moves the divider; script.js changes the job."""
    alt, n = d['ba_alt'], d['ba'].index(start)
    picks = ''.join('<button type="button" class="ba-pick" data-job="%d" aria-label="Show job %d"%s>%s</button>' % (
        d['ba'].index(b), d['ba'].index(b) + 1, ' aria-current="true"' if b == start else '', ctx.img({'src': b + '-before.webp', 'alt': ''})) for b in BA_THUMBS) if thumbs else ''
    return f"""<figure class="ba" data-pairs="{','.join(d['ba'])}" data-start="{n}">
  <div class="ba-view">
    {ctx.img({'src': start + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}
    {ctx.img({'src': start + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}
    <span class="ba-label before">Before</span><span class="ba-label after">After</span>
    <span class="ba-handle" aria-hidden="true"><svg viewBox="0 0 28 16" width="28" height="16" fill="none" stroke="currentColor" stroke-width="2.2"><path d="M8 1 2 8l6 7M20 1l6 7-6 7"/></svg></span>
    <input type="range" min="0" max="100" value="50" step="1" aria-label="Slide between the before and after photo">
  </div>
  <figcaption><span class="ba-count" aria-live="polite">Job {n + 1} of {len(d['ba'])}</span>
    <button type="button" class="ba-prev">Previous</button><button type="button" class="ba-next">Next job</button></figcaption>
  {'<div class="ba-picks">%s</div>' % picks if picks else ''}
</figure>"""


def letter(r, cls=''):
    return ('<figure class="review %s"><blockquote>%s</blockquote><figcaption><b>%s</b> <span>%s, Google</span> '
            '<span class="stars" role="img" aria-label="5 out of 5 stars">★★★★★</span></figcaption></figure>') % (cls, esc(r['text']), esc(reviewer(r)), esc(r['when']))


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page), set as letters."""
    return '<div class="reviews">%s</div>' % ''.join(letter(r) for r in (rev['items'][:limit] if limit else rev['items']))


def stat_list(stats):
    """stats: (value, label) pairs. All are real figures from the live site."""
    return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li><span>%s</span></li>' % ctx.rich(i) for i in items)


def step_list(items):
    return '<ol class="steps">%s</ol>' % ''.join('<li><h3>%s</h3><p>%s</p></li>' % (esc(s['h']), esc(s['p'])) for s in items)


def story(ctx, c, cls='', photo=True, lazy=True, pos='', level='h3'):
    """A linked story: halftone photo, headline, text. Hovering or focusing it develops its photo."""
    return '<a class="story %s" href="%s">%s<div class="story-text"><%s><span>%s</span></%s><p>%s</p></div></a>' % (
        cls, ctx.url(c['href']), plate(ctx, c['img'], lazy=lazy, pos=pos) if photo else '', level, esc(c['title']), level, esc(c['desc']))


def card_grid(ctx, items, eager=0):
    """Stories in a ruled grid: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(story(ctx, c, lazy=i >= eager) for i, c in enumerate(items))


def area_groups(ctx, groups, skip='', desc=False):
    """The twelve service areas in their two groups, as small classified boxes."""
    out = ''
    for g in groups:
        links = ''.join('<li%s><a class="notice" href="%s"><strong>%s</strong>%s</a></li>' % (
            ' class="home-base"' if c['href'].endswith('/staten-island/') else '', ctx.url(c['href']), esc(c['title']), '<span>%s</span>' % esc(c['desc']) if desc else '')
            for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        out += '<div class="col"><h3>%s</h3><ul>%s</ul></div>' % (esc(g['h2'].replace(' Service Zones', '')), links)
    return '<div class="area-groups">%s</div>' % out


# ------------------------------------------------------------------ pages
def ticker(ctx, items):
    run = ''.join('<li>%s</li>' % esc(t) for t in items)
    return f"""<div class="ticker" role="region" aria-label="At a glance"><div class="ticker-window"><ul class="ticker-run">{run}</ul><ul class="ticker-run" aria-hidden="true">{run}</ul><ul class="ticker-run" aria-hidden="true">{run}</ul></div>
  <button type="button" class="ticker-pause" aria-pressed="false" aria-label="Pause the ticker"><span aria-hidden="true"></span></button></div>"""


def page_home(ctx, d):
    h, si, ai, cl, ab, bk = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking']
    rows = {r['href'].strip('/').split('/')[-1]: r for r in si['rows']}
    edition = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(r['href']), esc(r['title'])) for r in si['rows'])
    rev = {reviewer(r): r for r in bk['reviews']['items']}
    facts = [(n['value'], n['label']) for n in ab['numbers']] + [('103', 'Google reviews')]
    assert h['h1'] == 'Expert Dryer Vent Cleaning & Repair'
    body = f"""{ticker(ctx, h['trust'])}
<section class="front wrap">
  <h1><span>Expert Dryer Vent</span> <span>Cleaning &amp; Repair</span></h1>
  <div class="front-grid">
    <div class="col front-deck"><p class="deck">{esc(h['sub'])}</p><p class="actions">{book_link(ctx, 'Book Now', 'button big')} {call_link()}</p></div>
    <div class="col front-photo">{plate(ctx, ab['img'], 'lead-plate', ab['card']['p'], lazy=False, spot='.60,.47,.155', button=True, pos='50% 50%')}</div>
    <nav class="col front-index" aria-label="In this edition"><h2>In this edition</h2><ul>{edition}</ul></nav>
  </div>
</section>
<section class="section wrap" id="services">
  {flag(si['h1'], esc(si['sub']))}
  <div class="features">
    <div class="col f-lead">{story(ctx, rows['cleaning'], 'story-lead', pos='50% 30%')}</div>
    <div class="col f-mid">{story(ctx, rows['bird-nest'], pos='50% 22%')}{story(ctx, rows['repairs'], pos='30% 45%')}</div>
    <div class="col f-side">{story(ctx, rows['installations'], pos='50% 46%')}{story(ctx, rows['inspection'], 'no-photo', photo=False)}{story(ctx, rows['bird-guard'], pos='50% 60%')}</div>
  </div>
</section>
<section class="section wrap spread" id="work">
  <div class="col essay">
    {flag('Before and After', 'Real jobs, in full color. Drag the divider.')}
    {before_after(ctx, d, start='ba16')}
    <p class="after-link">{more_link(ctx, '/gallery/', 'See more photos')}</p>
  </div>
  <div class="col method" id="process">
    {flag('The Method', esc(cl['process']['p']))}
    {step_list(cl['process']['steps'])}
  </div>
</section>
<section class="section wrap who" id="about">
  {flag(ab['h1'], esc(ab['sub']))}
  <div class="who-grid">
    <div class="col who-photo">{plate(ctx, rows['inspection']['img'], '', rows['inspection']['img']['alt'], button=True, pos='50% 30%')}</div>
    <div class="col who-text"><p class="dropcap">{ctx.rich(ab['story'][1])}</p>
      <h3>{esc(ab['way']['h2'])}</h3>{check_list(ctx, ab['way']['list'])}<p class="after-link">{more_link(ctx, '/about/', 'About us')}</p></div>
    <div class="col who-facts">{stat_list(facts)}</div>
  </div>
</section>
<section class="section wrap letters" id="reviews">
  {flag('Letters', 'Rated %s %s.' % (esc(bk['reviews']['score']), esc(bk['reviews']['count'])))}
  <div class="letters-grid">
    <div class="col l-lead">{letter(rev['Jacob Friedman'], 'review-lead')}</div>
    <div class="l-more" role="region" aria-label="More letters" tabindex="0">
    <div class="col">{letter(rev['Regina Iannizzotto'])}{letter(rev['Hindy Garfinkel'])}</div>
    <div class="col">{letter(rev['Chana Mirsky'])}{letter(rev['jacob kasirer'])}</div>
    </div>
  </div>
  <p class="after-link">{more_link(ctx, '/reviews/', 'Read All Reviews')}</p>
</section>
<section class="section wrap" id="areas">
  {flag('Notices', esc(ai['sub']))}
  {area_groups(ctx, ai['groups'], desc=True)}
</section>
<section class="section wrap qa" id="faq">
  {flag('Questions & Answers')}
  <div class="qa-grid">{''.join('<div class="col"><h3>%s</h3>%s</div>' % (esc(f['q']), ''.join('<p>%s</p>' % ctx.rich(a) for a in f['a'])) for f in h['faq'])}</div>
  <p class="after-link">{more_link(ctx, '/faq/', 'View All FAQs')}</p>
</section>
{cta(ctx, ab['cta']['h2'], bk['promise'], btn='Book Online Now', sid='book')}"""
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
<section class="section wrap">{card_grid(ctx, si['rows'], eager=3)}</section>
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
<section class="section wrap">{card_grid(ctx, ax['cards'], eager=3)}</section>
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
<div class="article-layout wrap">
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
<section class="section wrap">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</section>
<section class="section wrap bio">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx))}
{section(ab['details']['h2'], rows)}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
<section class="section wrap">{faq_list(ctx, f['items'], 'faq')}</section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="button" href="%s">Contact Us%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
<section class="section wrap"><div class="gallery">{figs}</div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.')}
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="button small">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="button" href="%s" target="_blank" rel="noopener">%s%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
<section class="section wrap">{stat_list(r['stats'])}</section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header wrap">
  {crumbs(ctx, [('', 'Book Online')])}
  <h1>{esc(b['h1'])}</h1>
  <p class="deck">{esc(b['promise'])}</p>
  <p class="actions"><button class="button" type="button" data-demo-book>{esc(b['btn'])}</button> {call_link()} <a class="button line" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp</a></p>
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
<section class="section wrap contact">
  <div>
    <h2>{esc(c['form_h2'])}</h2><p class="deck">{esc(c['form_note'])}</p>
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
      <button class="button" type="submit">{esc(c['submit'])}</button>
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
    body = f'''<section class="page-header wrap">
  <p class="label">Error 404</p>
  <h1>{esc(n['h1'])}</h1>
  <p class="deck">{esc(n['sub'])}</p>
  <p class="actions"><a class="button" href="{ctx.url('/')}">Back to Home</a> {more_link(ctx, '/services/', 'View Services')}</p>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
