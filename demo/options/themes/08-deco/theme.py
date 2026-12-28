"""08 · DECO: brass and emerald. New York lobby fittings: stepped frames, brass keylines, louvered photo windows.

Read DESIGN.md first. Every page is built from the helpers in the first half of this file; a page function only
decides order and composition. All text comes from `d` (the live site); the few words written here are interface
wording (Menu, Before, After, Job 1 of 18 ...).

    ctx.url('/services/cleaning/')  link        ctx.img(record_or_name)  <img> with size and alt
    ctx.pic('van.webp')             photo URL   ctx.rich(text)           inline HTML from the live page
"""
import math
import re

from kit import *

FONTS = ('https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@1,500;1,600'
         '&family=Josefin+Sans:wght@300..700&family=Jost:wght@400;500&display=swap')
THEME_COLOR = '#072722'

# Runs before the first paint: 'js' turns the plain nav list into the phone menu, 'anim' lets louvers start closed.
# Without it (no JavaScript, or reduce motion) everything is simply open and visible.
HEAD_EXTRA = ('<script>(function(c){c.add("js");if(!window.matchMedia||!matchMedia("(prefers-reduced-motion: reduce)").matches)c.add("anim")})'
              '(document.documentElement.classList)</script>\n')


# ------------------------------------------------------------------ drawn details (SVG)
CHEV = ('<svg class="chev" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">'
        '<path d="M2.5 3.5 7 8l-4.5 4.5M8.5 3.5 13 8l-4.5 4.5"/></svg>')
CHEV_BACK = ('<svg class="chev" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">'
             '<path d="M13.5 3.5 9 8l4.5 4.5M7.5 3.5 3 8l4.5 4.5"/></svg>')
CHEV_DOWN = ('<svg class="chev-d" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.4" aria-hidden="true">'
             '<path d="M3.5 2.5 8 7l4.5-4.5M3.5 8.5 8 13l4.5-4.5"/></svg>')
UPDOWN = ('<svg viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.5" aria-hidden="true">'
          '<path d="M4 6.5 8 2.5l4 4M4 9.5l4 4 4-4"/></svg>')
STAR = ('<svg viewBox="0 0 20 20" width="15" height="15" aria-hidden="true">'
        '<path fill="currentColor" d="M10 1.4l2.5 5.35 5.9.72-4.35 4.03 1.13 5.8L10 14.42 4.82 17.3l1.13-5.8L1.6 7.47l5.9-.72z"/></svg>')


def fan(cls=''):
    """The fan ornament that opens every section: a half fan between stepped double rules."""
    ribs = ''
    for k in range(1, 6):
        a = math.radians(30 * k)
        ribs += 'M%.2f %.2fL%.2f %.2f' % (120 + 9 * math.cos(a), 37.5 - 9 * math.sin(a), 120 + 30 * math.cos(a), 37.5 - 30 * math.sin(a))
    return ('<svg class="fan%s" viewBox="0 0 240 40" width="240" height="40" fill="none" stroke="currentColor" aria-hidden="true">'
            '<path d="M90 37.5a30 30 0 0 1 60 0M98 37.5a22 22 0 0 1 44 0M111 37.5a9 9 0 0 1 18 0%s"/>'
            '<path d="M0 37.5h82M158 37.5h82M26 32.5h56M158 32.5h56"/></svg>') % (' ' + cls if cls else '', ribs)


def sunburst(uid):
    """The Deco sunburst, drawn around its centre (0,0) at the bottom middle of the box: two sets of rays
    (script.js lets them counter-rotate a little with scroll) and the arcs of the sun itself."""
    def ray(deg, r1, r2):
        a = math.radians(deg)
        return '<line x1="%.1f" y1="%.1f" x2="%.1f" y2="%.1f" style="--k:%d"/>' % (
            r1 * math.cos(a), -r1 * math.sin(a), r2 * math.cos(a), -r2 * math.sin(a), abs(deg - 90) // 10)
    long_rays = ''.join(ray(a, 182, 1000) for a in range(-10, 191, 10))
    short_rays = ''.join(ray(a, 182, 600 if (a // 10) % 2 == 0 else 400) for a in range(-5, 190, 10))
    ticks = ''
    for deg in range(5, 180, 5):
        a = math.radians(deg)
        ticks += 'M%.1f %.1fL%.1f %.1f' % (134 * math.cos(a), -134 * math.sin(a), 160 * math.cos(a), -160 * math.sin(a))
    grad = 'sun-%s' % uid
    return f'''<svg class="sunburst" viewBox="-1000 -1000 2000 1000" fill="none" focusable="false">
<defs><radialGradient id="{grad}" gradientUnits="userSpaceOnUse" cx="0" cy="0" r="1000"><stop offset=".18" stop-color="#c8a24a" stop-opacity=".8"/><stop offset=".46" stop-color="#c8a24a" stop-opacity=".36"/><stop offset="1" stop-color="#c8a24a" stop-opacity=".08"/></radialGradient></defs>
<g class="rays rays-a" stroke="url(#{grad})">{long_rays}</g>
<g class="rays rays-b" stroke="url(#{grad})">{short_rays}</g>
<g class="sun" stroke="#c8a24a"><path d="M-172 0A172 172 0 0 1 172 0M-166 0A166 166 0 0 1 166 0M-134 0A134 134 0 0 1 134 0M-62 0A62 62 0 0 1 62 0M-56 0A56 56 0 0 1 56 0"/><path d="{ticks}"/></g>
</svg>'''


def dial(n):
    """The job indicator of the grille: an elevator dial, a fan of n ticks with a needle (script.js sets --job)."""
    span, ticks = 156.0, ''
    for k in range(n):
        a = math.radians(90 + span / 2 - k * span / (n - 1))
        r1 = 70 if k in (0, n - 1) else 80
        ticks += 'M%.1f %.1fL%.1f %.1f' % (r1 * math.cos(a), -r1 * math.sin(a), 92 * math.cos(a), -92 * math.sin(a))
    return f'''<svg class="dial" viewBox="-112 -108 224 116" width="224" height="116" fill="none" stroke="currentColor" aria-hidden="true">
<path d="M-102 0A102 102 0 0 1 102 0M-97 0A97 97 0 0 1 97 0M-110 .5h220M-28 0A28 28 0 0 1 28 0M-22 0A22 22 0 0 1 22 0"/><path d="{ticks}"/>
<g class="dial-needle"><path d="M0 -6V-66M-4.5 -60 0 -76l4.5 16z"/></g><circle r="4.5" fill="currentColor" stroke="none"/></svg>'''


def stars():
    return '<span class="stars" role="img" aria-label="5 out of 5 stars">%s</span>' % (STAR * 5)


def chevron_band():
    return '<div class="chevrons" aria-hidden="true"></div>'


# ------------------------------------------------------------------ small shared pieces
def plaque(label, href, solid=False, cls='', attrs=''):
    """The button of this design: a chamfered brass plaque. solid = the primary action."""
    return '<a class="plaque oct%s%s" href="%s"%s><span>%s</span></a>' % (
        ' plaque--solid' if solid else '', ' ' + cls if cls else '', href, ' ' + attrs if attrs else '', esc(label))


def plaque_button(label, attrs='type="button"', solid=True, cls=''):
    return '<button class="plaque oct%s%s" %s><span>%s</span></button>' % (' plaque--solid' if solid else '', ' ' + cls if cls else '', attrs, esc(label))


def book_link(ctx, label='Book Now', cls=''):
    return plaque(label, ctx.url('/booking/'), solid=True, cls=cls)


def call_link(label='Call ' + PHONE, cls=''):
    return plaque(label, TEL, cls=cls)


def more_link(ctx, href, label):
    return '<a class="more" href="%s"><span>%s</span>%s</a>' % (ctx.url(href), esc(label), CHEV)


def out_link(href, label):
    """A text link that leaves the site (the demo guard stops it)."""
    return '<a class="more" href="%s" target="_blank" rel="noopener"><span>%s</span>%s</a>' % (esc(href), esc(label), CHEV)


def slats(n):
    return '<span class="slats" aria-hidden="true">%s</span>' % ''.join('<i style="--i:%d"></i>' % i for i in range(n))


def louver(ctx, im, n=8, shape='crown', lazy=True, cap='', cls='', pos='', delay=0):
    """A real photo in a shaped opening behind brass louvers: the one photo treatment of this design.
    shape: 'crown' (a window with a three-step crown), 'oct' (octagon medallion; with cls 'louver--plate' a chamfered
    rectangle), 'zig' (stepped corners).  n = number of slats.  pos = object-position.  delay = ms before the slats turn."""
    style = '--n:%d' % n + (';--pos:%s' % pos if pos else '') + (';--d:%d' % delay if delay else '')
    return '<figure class="louver louver--%s%s" style="%s"><span class="louver-frame %s"><span class="louver-photo">%s%s</span></span>%s</figure>' % (
        shape, ' ' + cls if cls else '', style, shape, ctx.img(im, lazy=lazy), slats(n), '<figcaption>%s</figcaption>' % cap if cap else '')


def head_block(title, lead='', cls='', tag='h2'):
    """Section head: fan, heading, deck. `lead` is HTML."""
    return '<header class="head%s">%s<%s>%s</%s>%s</header>' % (
        ' ' + cls if cls else '', fan(), tag, esc(title), tag, '<p class="deck">%s</p>' % lead if lead else '')


def section(title, body, sid='', lead='', cls=''):
    """A titled section. cls: a ground ('on-deep', 'on-night', 'on-cream') and/or 'is-narrow' for a reading column."""
    return f'''<section class="section{' ' + cls if cls else ''}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    {head_block(title, lead)}
    {body}
  </div>
</section>'''


def block(body, cls='', sid=''):
    """A section without a head of its own."""
    return '<section class="section%s"%s><div class="wrap">%s</div></section>' % (' ' + cls if cls else '', ' id="%s"' % sid if sid else '', body)


def frieze(items):
    """A band of short facts between double keylines, with fluted ends."""
    return '<div class="frieze"><span class="flute" aria-hidden="true"></span><ul>%s</ul><span class="flute" aria-hidden="true"></span></div>' % ''.join(
        '<li><span>%s</span></li>' % esc(t) for t in items)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % '<i aria-hidden="true"></i>'.join(parts)


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', label=''):
    """Top of every inner page: breadcrumb, a small fan, the h1 in a stepped frame, the deck, actions,
    and the page's photo in a crowned window where the live page has one."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    win = ''
    if photo:
        rec = photo if isinstance(photo, dict) else {'src': photo, 'alt': ''}
        wide = (rec.get('w') or ctx.sizes.get(rec.get('src'), (3, 2))[0]) > (rec.get('h') or ctx.sizes.get(rec.get('src'), (3, 2))[1])
        win = louver(ctx, rec, n=7 if wide else 10, shape='crown', lazy=False, cls='page-photo' + (' page-photo--wide' if wide else ''))
    return f'''<section class="page-header{' has-photo' if photo else ''}">
  <div class="wrap">
    {crumbs(ctx, trail)}
    <div class="page-title">
      {fan('fan--sm')}
      {'<p class="label">%s</p>' % esc(label) if label else ''}
      <div class="frame zig"><h1{' class="is-long"' if len(h1) > 44 else ''}>{esc(h1)}</h1></div>
      {'<p class="deck">%s</p>' % esc(sub) if sub else ''}
      {extra}{act}
    </div>
    {win}
  </div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing band of every page. On the booking page the button is the demo-safe one (data-demo-book)."""
    b = plaque_button(btn, 'type="button" data-demo-book') if demo_book else book_link(ctx, btn)
    return f'''<section class="closing on-night"{' id="%s"' % sid if sid else ''}>
  <div class="closing-sun" aria-hidden="true">{sunburst('closing')}</div>
  <div class="wrap">
    <div class="frame zig closing-frame">
      {fan()}
      <h2>{esc(h2)}</h2>
      {'<p class="deck">%s</p>' % esc(p) if p else ''}
      <p class="closing-phone"><a href="{TEL}"><span class="label">Call</span> <span class="numeral">{PHONE}</span></a></p>
      <p class="actions">{first or b} {out_link(WA, 'Chat on WhatsApp')}</p>
    </div>
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span>%s</summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), CHEV_DOWN, ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def before_after(ctx, d, lazy=True):
    """The grille: the before/after comparison over the 18 real jobs. Without JavaScript the two photos stand side by side.
    script.js builds 12 slats (before on the front face, after on the back), the rod drives them, the dial shows the job."""
    lead = ['ba15', 'ba16', 'ba07', 'ba18', 'ba02']              # the clearest jobs come first, the rest follow in page order
    pairs = lead + [p for p in d['ba'] if p not in lead]
    first, alt, n, total = pairs[0], d['ba_alt'], 12, len(pairs)
    return f'''<figure class="grille" data-pairs="{','.join(pairs)}" data-n="{n}" style="--n:{n};--jobs:{total};--job:0">
  <div class="grille-frame crown">
    <div class="grille-view" role="group" aria-label="Before and after photos of a real job">
      <div class="grille-fallback">
        {ctx.img({'src': first + '-before.webp', 'alt': alt['before']}, 'ba-before', lazy)}
        {ctx.img({'src': first + '-after.webp', 'alt': alt['after']}, 'ba-after', lazy)}
      </div>
      <span class="grille-tag tag-after">After</span><span class="grille-tag tag-before">Before</span>
    </div>
    <div class="rod">
      <input type="range" min="0" max="{n}" step="1" value="0" aria-label="Turn the slats from the before photo to the after photo">
      <span class="rod-handle" aria-hidden="true"><span class="rod-arm"></span><span class="rod-knob oct">{UPDOWN}</span></span>
    </div>
  </div>
  <figcaption class="grille-panel">
    {dial(total)}
    <p class="ba-count" aria-live="polite">Job 1 of {total}</p>
    <p class="grille-nav"><button type="button" class="ba-prev plaque plaque--icon oct" aria-label="Previous job">{CHEV_BACK}</button><button type="button" class="ba-next plaque plaque--icon oct" aria-label="Next job">{CHEV}</button></p>
  </figcaption>
</figure>'''


def review_list(rev, limit=None, cls=''):
    """Real Google reviews (the ten on the live booking page) as guest-book cards."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="guests%s">%s</div>' % (' ' + cls if cls else '', ''.join(
        '<figure class="guest"><blockquote><p>%s</p></blockquote><figcaption><b>%s</b><span class="guest-meta"><span>%s</span><span>Google</span></span>%s</figcaption></figure>' % (
            esc(r['text']), esc(reviewer(r)), esc(r['when']), stars()) for r in items))


def stat_list(stats, cls=''):
    """stats: (value, label) pairs, all real figures from the live site, as large thin numerals."""
    return '<dl class="numerals%s" style="--count:%d">%s</dl>' % (' ' + cls if cls else '', len(stats), ''.join(
        '<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats))


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def step_list(items):
    """The steps of a process as a ziggurat: each tier wider than the one above."""
    return '<ol class="tiers" style="--count:%d">%s</ol>' % (len(items), ''.join(
        '<li class="tier" style="--i:%d"><span class="num" aria-hidden="true">%d</span><div><h3>%s</h3><p>%s</p></div></li>' % (
            i, i + 1, esc(s['h']), esc(s['p'])) for i, s in enumerate(items)))


def card_grid(ctx, items, eager=0, cls=''):
    """Cards with a crowned photo window, title and one line: services, areas, articles."""
    out = ''
    for i, c in enumerate(items):
        wide = c['img'].get('w', 3) > c['img'].get('h', 2)
        out += '<a class="card" href="%s">%s<h3>%s</h3><p>%s</p><span class="go">%s</span></a>' % (
            ctx.url(c['href']), louver(ctx, c['img'], n=6 if wide else 7, shape='crown', lazy=i >= eager, cls='card-photo' + (' card-photo--wide' if wide else ''), delay=(i % 3) * 110),
            esc(c['title']), esc(c['desc']), CHEV)
    return '<div class="cards%s">%s</div>' % (' ' + cls if cls else '', out)


SVC_POS = {'cleaning': '46% 46%', 'repairs': '44% 50%', 'installations': '48% 47%', 'inspection': '50% 36%', 'bird-nest': '52% 22%', 'bird-guard': '36% 64%'}


def service_plaques(ctx, rows):
    """The six services as one directory board: numeral, octagon medallion, title, line."""
    cells = ''
    for i, r in enumerate(rows):
        slug = r['href'].strip('/').split('/')[-1]
        cells += f'''<li><a class="plaque-card" href="{ctx.url(r['href'])}">
  <span class="num" aria-hidden="true">{i + 1}</span>
  {louver(ctx, r['img'], n=5, shape='oct', pos=SVC_POS.get(slug, ''), delay=(i % 3) * 140)}
  <h3>{esc(r['title'])}</h3>
  <p>{esc(r['desc'])}</p>
  <span class="go">{CHEV}</span>
</a></li>'''
    return '<ul class="directory directory--six frame zig">%s</ul>' % cells


def area_groups(ctx, groups, skip=''):
    """The twelve service areas as a lobby directory: two columns, a row per area."""
    cols = ''
    for g in groups:
        rows = ''.join('<li><a href="%s"><span>%s</span><i aria-hidden="true"></i>%s</a></li>' % (ctx.url(c['href']), esc(c['title']), CHEV)
                       for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        cols += '<div class="area-col">%s<h3>%s</h3><p class="area-note">%s</p><ul>%s</ul></div>' % (
            fan('fan--sm'), esc(g['h2'].replace(' Service Zones', '')), esc(g['p']), rows)
    return '<div class="directory directory--areas frame zig">%s</div>' % cols


# ------------------------------------------------------------------ the shell
def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real logo and navigation (a slat menu on phones), main, footer, scripts."""
    nav = ''.join('<li style="--i:%d"><a href="%s"%s><span>%s</span>%s</a></li>' % (
        i, ctx.url(h), ' aria-current="page"' if h == current else '', n, CHEV) for i, (h, n) in enumerate(NAV))
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    logo = {'src': 'logo.webp', 'alt': 'Dryer Vent Services'}
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, HEAD_EXTRA)}</head>
<body class="page-{ctx.kind}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header">
  <div class="bar">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img(logo, lazy=False)}</a>
    <nav class="site-nav" id="site-nav" aria-label="Main">
      <ul class="nav-list">{nav}</ul>
      <p class="nav-foot" style="--i:{len(NAV)}">{call_link()} {book_link(ctx, 'Book Online')}</p>
    </nav>
    <a class="header-phone" href="{TEL}">{PHONE}</a>
    {book_link(ctx, 'Book Online', 'plaque--sm header-book')}
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-icon" aria-hidden="true"><i></i><i></i><i></i></span><span class="menu-label">Menu</span></button>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer on-night">
  {chevron_band()}
  <div class="wrap">
    <div class="footer-crest">{fan()}</div>
    <div class="footer-grid">
      <div class="footer-brand"><a class="brand brand--foot" href="{ctx.url('/')}">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a><p>Staten Island, New York<br>Serving homes across the area</p></div>
      <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
      <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
      <div class="footer-contact"><h2>Get in touch</h2><ul>
        <li><a class="footer-tel" href="{TEL}">{PHONE}</a></li>
        <li><a href="mailto:{MAIL}">{MAIL}</a></li>
        <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
    </div>
    <p class="footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span class="footer-tag">Cleaning - Repairs - Installations</span>
      <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
  </div>
</footer>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    alt = d['ba_alt']
    w = h['h1'].split(' ')                                   # Expert | Dryer Vent | Cleaning & Repair
    line3 = ' '.join('<span class="amp">&amp;</span>' if x == '&' else esc(x) for x in w[3:])
    hero = f'''<section class="hero">
  <div class="hero-sun" aria-hidden="true">{sunburst('hero')}</div>
  <div class="hero-in">
    <div class="hero-emblem">
      {fan()}
      <div class="frame zig hero-plate">
        <h1 class="lockup"><span class="lockup-1"><i></i><span>{esc(w[0])}</span><i></i></span> <span class="lockup-2">{esc(' '.join(w[1:3]))}</span> <span class="lockup-3">{line3}</span></h1>
      </div>
      <p class="deck hero-deck">{esc(h['sub'])}</p>
      <p class="actions hero-actions">{book_link(ctx, 'Book Online')} {call_link()}</p>
    </div>
    {louver(ctx, {'src': 'ba13-before.webp', 'alt': alt['before']}, n=12, shape='crown', lazy=False, cap='Before', cls='hero-window hero-window--l', delay=250)}
    {louver(ctx, {'src': 'ba13-after.webp', 'alt': alt['after']}, n=12, shape='crown', lazy=False, cap='After', cls='hero-window hero-window--r', delay=700)}
  </div>
  {frieze(h['trust'])}
</section>'''

    work = f'''<section class="section on-night work" id="work">
  <div class="wrap work-grid">
    <div class="work-copy">
      {head_block('Before and After', 'Pull the rod down, and each slat turns from before to after.')}
      <p class="work-more">{more_link(ctx, '/gallery/', 'See more photos')}</p>
    </div>
    {before_after(ctx, d)}
  </div>
</section>'''

    services = section('What We Do', service_plaques(ctx, si['rows']) + '<p class="section-more">%s</p>' % more_link(ctx, '/services/', 'View All Services'), 'services', esc(si['sub']))

    process = section(cl['process']['h2'], step_list(cl['process']['steps']), 'process', esc(cl['process']['p']), 'on-deep')

    about = f'''<section class="section on-cream about" id="about">
  <div class="wrap">
    <div class="about-grid">
      <div class="about-photo">
        {louver(ctx, ab['img'], n=8, shape='oct', cls='louver--plate')}
        <p class="about-cap"><strong>{esc(ab['card']['h3'])}</strong><span>{esc(ab['card']['p'])}</span></p>
      </div>
      <div class="about-copy">
        {fan('fan--sm')}
        <h2>{esc(ab['h1'])}</h2>
        <p class="deck">{ctx.rich(ab['story'][1])}</p>
        <h3>{esc(ab['way']['h2'])}</h3>
        {check_list(ctx, ab['way']['list'])}
        <p class="section-more">{more_link(ctx, '/about/', 'About Dryer Vent Services')}</p>
      </div>
    </div>
    {stat_list([(n['value'], n['label']) for n in ab['numbers']])}
  </div>
</section>'''

    score = f'''<p class="score"><span class="score-num">{esc(bk['reviews']['score'])}</span><span class="score-side">{stars()}<span class="label">{esc(bk['reviews']['count'])}</span></span></p>'''
    reviews = section('Customer Reviews', score + review_list(bk['reviews'], 3, 'guests--three') + '<p class="section-more">%s</p>' % more_link(ctx, '/reviews/', 'Read All Reviews'),
                      'reviews', esc(bk['reviews']['p']))

    areas = section(ai['h1'], area_groups(ctx, ai['groups']), 'areas', esc(ai['sub']), 'on-deep')

    faq = f'''<section class="section questions" id="faq">
  <div class="wrap questions-grid">
    <div class="questions-copy">
      {head_block('Frequently Asked Questions', 'Common questions about dryer vent maintenance.', 'head--left')}
      <p class="section-more">{more_link(ctx, '/faq/', 'View All FAQs')}</p>
    </div>
    {faq_list(ctx, h['faq'], 'home-faq')}
  </div>
</section>'''

    body = '\n'.join([hero, work, services, process, about, reviews, areas, faq, cta(ctx, ab['cta']['h2'], sid='book')])
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub']) + f'''
{block(service_plaques(ctx, si['rows']))}
{section('Before and After', before_after(ctx, d), '', 'Pull the rod down, and each slat turns from before to after.', 'on-night')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = '<div class="prose-block">%s%s</div>' % (''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']), check_list(ctx, s['why']['list']))
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], photo=s['why']['img']) + f'''
{section(s['why']['h2'], why, '', '', 'on-cream is-narrow')}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), 'on-deep')}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]) + '<p class="section-more">%s</p>' % more_link(ctx, '/services/', 'View All Services'))}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p']), 'on-deep' if i else '') for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub']) + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = '<dl class="rows zones">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(z['name']), ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones'])
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], photo=a['photo'], label=a['label'], btn=a['btn'] or 'Book Now') + f'''
{section(a['serve']['h2'], zones, '', esc(a['serve']['p']), 'is-narrow')}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', 'on-cream is-narrow')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']), 'on-deep is-narrow')}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug']))}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False) + f'''
{block(card_grid(ctx, ax['cards'], eager=3, cls='cards--articles'))}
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
    related = ''.join('<li><a href="%s"><span>%s</span>%s</a></li>' % (ctx.url(r['href']), esc(r['title']), CHEV) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = page_header(ctx, [('/articles/', 'Articles'), ('', a['h1'])], a['h1'], a['lead'], actions=False) + f'''
<section class="section on-cream article-section">
  <div class="wrap article-layout">
    <article class="prose">{''.join(parts)}</article>
    <aside class="article-aside">
      <div class="aside-box frame zig"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
      {'<nav class="keep-reading" aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
    </aside>
  </div>
</section>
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
    rows = '<dl class="rows details">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(r[0]), cell(r[1])) for r in ab['details']['rows'])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
{block(stat_list([(n['value'], n['label']) for n in ab['numbers']]), 'on-deep section--tight')}
<section class="section on-cream is-narrow story"><div class="wrap"><div class="prose-block">{story}<p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', 'is-narrow')}
{section(ab['details']['h2'], rows, '', '', 'on-deep is-narrow')}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False) + f'''
{block(faq_list(ctx, f['items'], 'faq'), 'is-narrow')}
{cta(ctx, f['cta']['h2'], f['cta']['p'], first=plaque('Contact Us', ctx.url('/contact/'), solid=True))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (
        esc(f['cap']), louver(ctx, f['img'], n=8, shape='crown', lazy=i > 3, delay=(i % 4) * 90), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False) + f'''
{block('<div class="gallery">%s</div>' % figs)}
{section('Before and After', before_after(ctx, d), '', 'Pull the rod down, and each slat turns from before to after.', 'on-night')}
<dialog class="lightbox" aria-label="Photo"><div class="lightbox-frame"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="plaque oct plaque--solid plaque--sm"><span>Close</span></button></form></div></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="plaque oct plaque--solid" href="%s" target="_blank" rel="noopener"><span>%s</span></a>' % (esc(r['rate']['href']), esc(r['rate']['btn']))
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub']) + f'''
{block(stat_list(r['stats']), 'on-deep section--tight')}
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']))}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'), '', '', 'on-deep is-narrow')}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    band = ''.join('<li><span>%s</span></li>' % esc(x) for x in re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-header page-header--booking">
  <div class="wrap">
    {crumbs(ctx, [('', 'Book Online')])}
    <div class="page-title">
      {fan('fan--sm')}
      <div class="frame zig"><h1>{esc(b['h1'])}</h1></div>
      <p class="deck">{esc(b['promise'])}</p>
      <p class="actions">{plaque_button(b['btn'], 'type="button" data-demo-book')} {call_link()} {out_link(b['wa'], 'Chat on WhatsApp')}</p>
      <p class="note">{esc(b['note'])}</p>
      <p class="note rating">{stars()} <span>{esc(b['rating'])}</span></p>
      <ul class="trust">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
    </div>
  </div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']), 'on-deep')}
{section('Before and After', before_after(ctx, d), '', 'Pull the rod down, and each slat turns from before to after.', 'on-night')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']), 'on-cream is-narrow')}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="serving"><p class="label">Proudly serving</p><ul class="trust">%s</ul></div>' % band, '', '%s %s. %s' % (esc(b['reviews']['score']), esc(b['reviews']['count']), more_link(ctx, '/reviews/', 'Read all reviews')))}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']), 'on-deep is-narrow')}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = ''.join('<div><dt>%s</dt><dd><a href="%s"%s>%s</a> <span>%s</span></dd></div>' % (
        esc(w['label']), esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc'])) for w in c['ways'])
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False) + f'''
<section class="section on-cream">
  <div class="wrap contact">
    <div class="contact-form">
      <h2>{esc(c['form_h2'])}</h2><p class="note">{esc(c['form_note'])}</p>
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
        <button class="plaque oct plaque--solid" type="submit"><span>{esc(c['submit'])}</span></button>
      </form>
    </div>
    <div class="contact-ways"><h2>Other Ways to Reach Us</h2><dl class="rows ways">{ways}</dl></div>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']), 'on-deep')}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), 'on-cream is-narrow')}
{cta(ctx, t['help']['h'], t['help']['p'], first=plaque('Call ' + PHONE, TEL, solid=True))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a href="%s"><span>%s</span><i aria-hidden="true"></i>%s</a></li>' % (ctx.url(l['href']), esc(l['title']), CHEV) for l in n['popular']['links'])
    body = f'''<section class="page-header page-header--404">
  <div class="wrap">
    <div class="page-title">
      {fan('fan--sm')}
      <p class="label">Error 404</p>
      <div class="frame zig"><h1>{esc(n['h1'])}</h1></div>
      <p class="deck">{esc(n['sub'])}</p>
      <p class="actions">{plaque('Back to Home', ctx.url('/'), solid=True)} {more_link(ctx, '/services/', 'View Services')}</p>
    </div>
  </div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']), 'on-deep is-narrow')}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
