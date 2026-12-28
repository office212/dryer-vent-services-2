"""09 · SPLIT: before | after.

The whole site has two states and the visitor holds the divider. Left of any divider is BEFORE, right of it is AFTER.
DESIGN.md describes the system; this file holds the markup. Everything a page needs more than once is a helper below:

    split_fig()     the before/after figure (a real pair, a line, a handle)       -> .split
    before_after()  the same figure over all 18 jobs, with a counter              -> .viewer
    page_header()   the split band at the top of every inner page                 -> .page-head
    section()       a section with the heading | lead head                        -> .sec, .head
    card_grid()     photo cards (services, areas, articles)                       -> .cards, .card
    service_cards() the six services, each with its own split                     -> .svc-grid, .svc
    step_list()     numbered stops on a line                                      -> .steps
    stat_list()     big figures                                                   -> .stats
    review_list()   real Google reviews                                           -> .reviews, .review
    area_groups()   New York | New Jersey                                         -> .areas
    faq_list()      questions                                                     -> .faq
    check_list()    ticked list                                                   -> .checks
    rows()          label / value rows                                            -> .rows
    cta()           the closing split: Call | Book                                -> .close
"""
import json

from kit import *

FONTS = 'https://fonts.googleapis.com/css2?family=Familjen+Grotesk:wght@400..700&family=Fragment+Mono&display=swap'
THEME_COLOR = '#ffffff'

# Runs before the first paint: marks the page as scripted and restores the BEFORE / AFTER choice of this visit.
# If script.js never arrives, the mark is taken back so that nothing stays hidden.
BOOT = ('<script>(function(){var r=document.documentElement;r.classList.add("js");'
        'try{if(sessionStorage.getItem("dvs-world")==="before")r.setAttribute("data-world","before")}catch(e){}'
        'setTimeout(function(){if(!window.__split)r.classList.remove("js")},4000)})()</script>\n')

ARROW = '<svg class="arrow" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M3 12h17M13.5 5.5 20 12l-6.5 6.5"/></svg>'
CHEVRONS = '<svg viewBox="0 0 32 32" width="32" height="32" fill="none" stroke="currentColor" stroke-width="2.6" aria-hidden="true"><path d="M12.5 9.5 6 16l6.5 6.5M19.5 9.5 26 16l-6.5 6.5"/></svg>'
STAR = '<path d="M10 1.6l2.5 5.3 5.8.8-4.2 4 1 5.7L10 14.7 4.9 17.4l1-5.7-4.2-4 5.8-.8z"/>'
STARS = ('<span class="stars" role="img" aria-label="5 out of 5 stars"><svg viewBox="0 0 108 19" width="108" height="19" aria-hidden="true">'
         + ''.join('<g transform="translate(%d 0)">%s</g>' % (i * 22, STAR) for i in range(5)) + '</svg></span>')

# What each real pair shows (from the photo list): used as alt text, never as a caption.
BA_NOTES = {
    'ba01': ('duct interior choked with grey lint', 'clean smooth metal duct'),
    'ba02': ('white louvered cover on beige siding stuffed with lint', 'the same cover clean, louvers clear'),
    'ba03': ('duct interior caked with a thick lint crust', 'clean duct down to the elbow'),
    'ba04': ('broken old vent cover on brown shingle siding', 'new white louvered cover'),
    'ba05': ('bare hole in a stucco wall', 'new white louvered cover installed'),
    'ba06': ('exterior hood packed with lint, seen from below', 'clean hood with the flap visible'),
    'ba07': ('bird nest of straw and twigs inside the duct', 'clean duct'),
    'ba08': ('old round flap cover on weathered siding', 'new white cage-style pest guard'),
    'ba09': ('duct with heavy dark lint', 'clean duct with the connector visible'),
    'ba10': ('thick lint crust around the duct opening', 'clean duct, foil liner visible'),
    'ba11': ('crusted lint in the duct', 'clean duct'),
    'ba12': ('inside of the dryer cabinet covered with lint', 'dryer interior cleaned'),
    'ba13': ('ring of lint lining a white duct', 'clean bright white duct'),
    'ba14': ('lint plug deep in a metal duct', 'clean duct'),
    'ba15': ('wall vent box with a mat of lint around the opening', 'clean opening with new foil duct'),
    'ba16': ('exterior hood on red siding packed with lint', 'clean hood with open flap'),
    'ba17': ('square wall outlet ringed with lint', 'clean outlet'),
    'ba18': ('duct interior grey with lint', 'clean shiny duct'),
}
# The pair that honestly matches each service (brief).
SERVICE_PAIR = {'cleaning': 'ba01', 'repairs': 'ba15', 'installations': 'ba05', 'inspection': 'ba13', 'bird-nest': 'ba07', 'bird-guard': 'ba08'}
# A relevant pair for the split band at the top of each inner page type.
KIND_PAIR = {'services': 'ba03', 'areas': 'ba16', 'area': 'ba02', 'articles': 'ba10', 'faq': 'ba11', 'gallery': 'ba14', 'reviews': 'ba06',
             'booking': 'ba09', 'contact': 'ba17', 'thanks': 'ba13', 'notfound': 'ba04'}
AREA_PAIRS = ['ba02', 'ba16', 'ba04', 'ba06', 'ba08', 'ba05']


def pair_alt(d, pair):
    """(before alt, after alt) for a pair. The first pair has its alt texts on the live site; the others are described plainly."""
    if d is not None and pair == d['ba'][0]:
        return d['ba_alt']['before'], d['ba_alt']['after']
    b, a = BA_NOTES.get(pair, ('before the work', 'after the work'))
    return 'Before: ' + b, 'After: ' + a


# ------------------------------------------------------------------ pieces used on many pages
def layout(ctx, meta, body, current=''):
    """The whole document: head, header with the real navigation and the BEFORE | AFTER switch, main, footer, phone dock."""
    nav = ''.join('<li><a href="%s"%s>%s</a></li>' % (ctx.url(h), ' aria-current="page"' if h == current else '', n) for h, n in NAV)
    explore = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_EXPLORE)
    services = ''.join('<li><a href="%s">%s</a></li>' % (ctx.url(h), n) for h, n in FOOT_SERVICES)
    dock = '' if ctx.kind in ('booking', 'contact', 'thanks') else f'''<div class="dock" data-dock>
  <a class="dock-call" href="{TEL}"><span>Call</span> {PHONE}</a>
  <a class="dock-book" href="{ctx.url('/booking/')}">Book Now{ARROW}</a>
</div>
'''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
{head(ctx, meta, FONTS, THEME_COLOR, BOOT)}</head>
<body class="page-{ctx.kind}{' has-dock' if dock else ''}" data-img="{ctx.pic('')}">
<a class="skip" href="#main">Skip to content</a>
<header class="site-header" data-header>
  <div class="bar">
    <a class="brand" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services'}, lazy=False)}</a>
    <button class="menu-button" type="button" aria-expanded="false" aria-controls="site-nav"><span class="menu-word">Menu</span><span class="menu-icon" aria-hidden="true"></span></button>
    <nav class="site-nav" id="site-nav" aria-label="Main"><ul>{nav}</ul></nav>
    <fieldset class="switch" data-switch>
      <legend class="sr-only">Show the whole site before or after</legend>
      <label><input type="radio" name="world" value="before" autocomplete="off"><span>Before</span></label>
      <label><input type="radio" name="world" value="after" autocomplete="off" checked><span>After</span></label>
    </fieldset>
    <a class="header-phone" href="{TEL}">{PHONE}</a>
    {book_link(ctx, 'Book Now', 'btn btn--small header-book')}
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-top">
    <a class="plate" href="{ctx.url('/')}" aria-label="Dryer Vent Services, home">{ctx.img({'src': 'logo.webp', 'alt': 'Dryer Vent Services logo'})}</a>
    <p class="footer-place">Staten Island, New York<br>Serving homes across the area</p>
    <a class="footer-phone" href="{TEL}">{PHONE}</a>
  </div>
  <div class="wrap footer-grid">
    <nav aria-label="Explore"><h2>Explore</h2><ul>{explore}</ul></nav>
    <nav aria-label="Services"><h2>Services</h2><ul>{services}</ul></nav>
    <div><h2>Get in touch</h2><ul>
      <li class="footer-dup"><a href="{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{MAIL}">{MAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul></div>
  </div>
  <p class="wrap footer-base"><span>© 2026 Dryer Vent Services. All rights reserved.</span> <span>Cleaning - Repairs - Installations</span>
    <a href="{TERMS}" target="_blank" rel="noopener">Terms and conditions</a></p>
</footer>
{dock}<div class="sweep" aria-hidden="true"><span class="sweep-knob">{CHEVRONS}</span></div>
<script src="{ctx.shared('guard.js')}" defer></script>
<script src="{ctx.asset('script.js')}" defer></script>
</body>
</html>
'''


def book_link(ctx, label='Book Now', cls='btn'):
    return '<a class="%s" href="%s">%s%s</a>' % (cls, ctx.url('/booking/'), esc(label), ARROW)


def call_link(label='Call ' + PHONE, cls='btn btn--line'):
    return '<a class="%s" href="%s">%s</a>' % (cls, TEL, esc(label))


def more_link(ctx, href, label):
    return '<a class="more" href="%s">%s%s</a>' % (ctx.url(href), esc(label), ARROW)


def crumbs(ctx, trail):
    parts = ['<a href="%s">Home</a>' % ctx.url('/')]
    for href, name in trail:
        parts.append('<a href="%s">%s</a>' % (ctx.url(href), esc(name)) if href else '<span aria-current="page">%s</span>' % esc(name))
    return '<nav class="crumbs" aria-label="Breadcrumb">%s</nav>' % ' <span class="crumbs-sep" aria-hidden="true"></span> '.join(parts)


def title_lines(text, wide=(), narrow=()):
    """A heading with two sets of line breaks: after the word counts in `wide` on wide screens, in `narrow` on narrow ones."""
    words = text.split()
    out = []
    for i, w in enumerate(words):
        out.append(esc(w))
        n = i + 1
        if n == len(words):
            break
        if n in wide and n in narrow:
            out.append(' <br>')
        elif n in wide:
            out.append(' <br class="br-l">')
        elif n in narrow:
            out.append(' <br class="br-s">')
        else:
            out.append(' ')
    return ''.join(out)


def handle(label='Before and after: move the line', now=50):
    """The round orange handle. A slider for the keyboard (arrow keys), a grip for mouse and finger."""
    return ('<span class="split-line" aria-hidden="true"></span>'
            '<div class="split-handle" data-split-handle role="slider" tabindex="0" aria-orientation="horizontal" aria-label="%s" '
            'aria-valuemin="0" aria-valuemax="100" aria-valuenow="%d">%s</div>') % (esc(label), now, CHEVRONS)


def split_fig(ctx, pair, d=None, cls='', lazy=True, home=50, tag='figure'):
    """A real before/after pair as one draggable figure. Left of the line is always BEFORE."""
    b_alt, a_alt = pair_alt(d, pair)
    return f'''<{tag} class="split {cls}" data-split data-home="{home}">
  <div class="split-view" data-split-grab>
    {ctx.img({'src': pair + '-after.webp', 'alt': a_alt}, 'split-after', lazy)}
    <span class="tag tag--a" aria-hidden="true">After</span>
    <div class="split-before">{ctx.img({'src': pair + '-before.webp', 'alt': b_alt}, '', lazy)}<span class="tag tag--b" aria-hidden="true">Before</span></div>
    {handle()}
  </div>
</{tag}>'''


def before_after(ctx, d, lazy=True, start=0):
    """The split figure over all 18 real jobs. script.js swaps the pair; the counter tells which job is shown."""
    pairs = d['ba']
    first = pairs[start % len(pairs)]
    notes = {p: list(pair_alt(d, p)) for p in pairs}
    return f'''<div class="viewer" data-viewer data-pairs="{','.join(pairs)}" data-start="{start % len(pairs)}">
  {split_fig(ctx, first, d, 'split--viewer', lazy)}
  <div class="viewer-bar">
    <p class="count" aria-live="polite">Job <b data-viewer-n>{start % len(pairs) + 1}</b> of {len(pairs)}</p>
    <button type="button" class="round" data-viewer-prev aria-label="Previous job">{ARROW}</button>
    <button type="button" class="round" data-viewer-next aria-label="Next job">{ARROW}</button>
  </div>
  <script type="application/json" data-viewer-notes>{json.dumps(notes)}</script>
</div>'''


def page_header(ctx, trail, h1, sub='', photo=None, actions=True, btn='Book Now', extra='', pair=None, d=None):
    """Top of every inner page: a split band. Text on the left; on the right a real pair you can drag
    (or the page's own photo where the live page has one and no pair is given)."""
    act = '<p class="actions">%s %s</p>' % (book_link(ctx, btn), call_link()) if actions else ''
    if pair is None and not photo:
        pair = KIND_PAIR.get(ctx.kind)
    if pair:
        media = split_fig(ctx, pair, d, 'split--band', lazy=False, home=50)
    elif photo:
        media = '<figure class="page-photo">%s</figure>' % ctx.img(photo, lazy=False)
    else:
        media = ''
    return f'''<section class="page-head{'' if media else ' page-head--plain'}">
  <div class="wrap page-head-grid">
    <div class="page-head-text">
      {crumbs(ctx, trail)}
      <h1>{esc(h1)}</h1>
      {'<p class="lead">%s</p>' % esc(sub) if sub else ''}
      {extra}{act}
    </div>
    {media}
  </div>
</section>'''


def head_block(title, lead='', more='', level=2, hid=''):
    """Section head: heading on the left, lead (already HTML) on the right, a vertical rule between them."""
    side = ('<div class="head-side">%s%s</div>' % ('<p class="lead">%s</p>' % lead if lead else '', more)) if (lead or more) else ''
    return '<header class="head%s" data-wipe><h%d%s>%s</h%d>%s</header>' % ('' if side else ' head--solo', level, ' id="%s"' % hid if hid else '', esc(title), level, side)


def section(title, body, sid='', lead='', cls='', more=''):
    return f'''<section class="sec {cls}"{' id="%s"' % sid if sid else ''}>
  <div class="wrap">
    {head_block(title, lead, more)}
    {body}
  </div>
</section>'''


def cta(ctx, h2, p='', btn='Book Now', first=None, demo_book=False, sid=''):
    """The closing split: Call | Book. The heading crosses the line and changes colour with it.
    On the booking page the button is the demo-safe one (data-demo-book)."""
    b = ('<button class="close-go" type="button" data-demo-book>%s%s</button>' % (esc(btn), ARROW)) if demo_book else \
        '<a class="close-go" href="%s">%s%s</a>' % (ctx.url('/booking/'), esc(btn), ARROW)
    lead = '<p class="close-lead">%s</p>' % esc(p) if p else ''
    return f'''<section class="close"{' id="%s"' % sid if sid else ''}>
  <div class="close-head">
    <div class="close-real"><h2 class="close-title">{esc(h2)}</h2>{lead}</div>
    <div class="close-copy" aria-hidden="true"><p class="close-title">{esc(h2)}</p>{lead}</div>
  </div>
  <div class="close-half close-call">
    <p class="close-label">Call</p>
    <a class="close-phone" href="{TEL}">{PHONE}</a>
    <a class="close-wa" href="{WA}" target="_blank" rel="noopener">Chat on WhatsApp{ARROW}</a>
  </div>
  <span class="close-or" aria-hidden="true">or</span>
  <div class="close-half close-book">
    <p class="close-label">Book</p>
    {first or b}
  </div>
</section>'''


def faq_list(ctx, items, name):
    out = []
    for i, it in enumerate(items):
        ans = ''.join('<p>%s</p>' % ctx.rich(a) for a in it['a'])
        out.append('<details name="%s"%s><summary><span>%s</span><i class="plus" aria-hidden="true"></i></summary><div class="answer">%s</div></details>' % (
            name, ' open' if i == 0 else '', esc(it['q']), ans))
    return '<div class="faq">%s</div>' % ''.join(out)


def review(r, cls=''):
    return ('<figure class="review %s">%s<blockquote>%s</blockquote><figcaption><b>%s</b> <span>%s</span> <span class="review-src">Google</span></figcaption></figure>' % (
        cls, STARS, esc(r['text']), esc(reviewer(r)), esc(r['when'])))


def review_list(rev, limit=None):
    """Real Google reviews (the ten on the live booking page)."""
    items = rev['items'][:limit] if limit else rev['items']
    return '<div class="reviews">%s</div>' % ''.join(review(r) for r in items)


def stat_list(stats):
    """stats: (value, label) pairs. All are real figures from the live site."""
    return '<dl class="stats">%s</dl>' % ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(label), esc(value)) for value, label in stats)


def check_list(ctx, items):
    return '<ul class="checks">%s</ul>' % ''.join('<li>%s</li>' % ctx.rich(i) for i in items)


def step_list(items):
    n = len(items)
    return '<ol class="steps">%s</ol>' % ''.join(
        '<li><span class="count" aria-hidden="true">%d/%d</span><h3>%s</h3><p>%s</p></li>' % (i + 1, n, esc(s['h']), esc(s['p'])) for i, s in enumerate(items))


def rows(pairs, cls=''):
    """Label / value rows. pairs: (label, value HTML)."""
    return '<dl class="rows %s">%s</dl>' % (cls, ''.join('<div><dt>%s</dt><dd>%s</dd></div>' % (esc(k), v) for k, v in pairs))


def card_grid(ctx, items, eager=0):
    """Cards with photo, title and one line: services, areas, articles."""
    return '<div class="cards">%s</div>' % ''.join(
        '<a class="card" href="%s"><span class="card-photo">%s</span><strong>%s%s</strong><span class="card-desc">%s</span></a>' % (
            ctx.url(c['href']), ctx.img(c['img'], lazy=i >= eager), esc(c['title']), ARROW, esc(c['desc']))
        for i, c in enumerate(items))


def service_cards(ctx, d, items, lazy=True):
    """The services, each with its own honest split: a real pair that matches the service."""
    out = []
    for c in items:
        slug = c['href'].strip('/').split('/')[-1]
        out.append(f'''<article class="svc">
  {split_fig(ctx, SERVICE_PAIR.get(slug, d['ba'][0]), d, 'split--card', lazy, tag='div')}
  <div class="svc-text">
    <h3><a href="{ctx.url(c['href'])}">{esc(c['title'])}{ARROW}</a></h3>
    <p>{esc(c['desc'])}</p>
  </div>
</article>''')
    return '<div class="svc-grid">%s</div>' % ''.join(out)


def area_groups(ctx, groups, skip='', full=True):
    """The twelve service areas: New York | New Jersey, one list on each side of the line."""
    cols = []
    for g in groups:
        links = ''.join('<li><a href="%s">%s%s</a></li>' % (ctx.url(c['href']), esc(c['title']), ARROW) for c in g['cards'] if not (skip and c['href'].endswith('/%s/' % skip)))
        name = g['h2'] if full else g['h2'].replace(' Service Zones', '')
        cols.append('<div class="areas-col"><h3>%s</h3>%s<ul>%s</ul></div>' % (esc(name), '<p>%s</p>' % esc(g['p']) if full and g.get('p') else '', links))
    return '<div class="areas">%s</div>' % '<span class="areas-mark" aria-hidden="true">&amp;</span>'.join(cols)


# ------------------------------------------------------------------ pages
def page_home(ctx, d):
    h, si, ai, cl, ab, bk, rv = d['home'], d['services_index'], d['areas_index'], d['services'][0], d['about'], d['booking'], d['reviews']
    pair = 'ba18'
    b_alt, a_alt = pair_alt(d, pair)
    title = title_lines(h['h1'], wide=(3,), narrow=(2, 4))
    trust = ''.join('<li>%s</li>' % esc(t) for t in h['trust'])
    sub = esc(h['sub'])

    stage = f'''<section class="stage" data-split data-home="auto" data-intro="20" data-split-grab>
  <div class="world world-after">
    <div class="stage-grid">
      <h1 class="stage-title">{title}</h1>
      <div class="stage-photo">{ctx.img({'src': pair + '-after.webp', 'alt': a_alt}, lazy=False)}<span class="tag tag--a" aria-hidden="true">After</span></div>
      <div class="stage-copy"><p class="stage-sub">{sub}</p><div class="cta-slot"></div></div>
      <ul class="stage-trust">{trust}</ul>
    </div>
  </div>
  <div class="world world-before">
    <div class="stage-grid">
      <p class="stage-title" aria-hidden="true">{title}</p>
      <div class="stage-photo">{ctx.img({'src': pair + '-before.webp', 'alt': b_alt}, lazy=False)}<span class="tag tag--b" aria-hidden="true">Before</span></div>
      <div class="stage-copy" aria-hidden="true"><p class="stage-sub">{sub}</p><div class="cta-slot"></div></div>
      <ul class="stage-trust" aria-hidden="true">{trust}</ul>
    </div>
  </div>
  <div class="stage-ui">
    <p class="stage-cta">{book_link(ctx)} {call_link()}</p>
    {handle('Before and after: move the line across the page', 56)}
  </div>
</section>'''

    services = f'''<section class="sec sec--services" id="services">
  <div class="wrap">
    {head_block('What We Do', esc(si['sub']))}
    {service_cards(ctx, d, si['rows'])}
    <p class="sec-more">{more_link(ctx, '/services/', 'View All Services')} {more_link(ctx, '/gallery/', 'See more photos')}</p>
  </div>
</section>'''

    st = cl['process']['steps']
    steps = ''.join(f'''<li class="pstep pstep--{i + 1}">
        <span class="pstep-dot" aria-hidden="true">{i + 1}</span>
        <div class="pstep-body"><span class="count" aria-hidden="true">Step {i + 1} of {len(st)}</span><h3>{esc(s['h'])}</h3><p>{esc(s['p'])}</p></div>
      </li>''' for i, s in enumerate(st))
    process = f'''<section class="process" id="process" aria-labelledby="process-h">
  <div class="wrap process-grid">
    <header class="process-head" data-wipe>
      <h2 id="process-h">{esc(cl['process']['h2'])}</h2>
      <p class="lead">{esc(cl['process']['p'])}</p>
    </header>
    <ol class="process-steps">
      {steps}
    </ol>
  </div>
</section>'''

    van = 'srcset="%s 900w, %s 1620w" sizes="(max-width: 1199px) 100vw, 57vw"' % (ctx.pic('van-900.webp'), ctx.pic('van.webp'))
    about = f'''<section class="sec sec--about" id="about">
  <div class="wrap about-grid">
    <figure class="about-photo wipe-photo" data-wipe>{ctx.img(ab['img'], attrs=van)}
      <figcaption><b>{esc(ab['card']['h3'])}</b> <span>{esc(ab['card']['p'])}</span></figcaption></figure>
    <div class="about-text">
      <h2>{esc(ab['h1'])}</h2>
      <p class="lead">{ctx.rich(ab['story'][1])}</p>
      <h3>{esc(ab['way']['h2'])}</h3>
      {check_list(ctx, ab['way']['list'])}
      <p>{more_link(ctx, '/about/', 'About')}</p>
    </div>
  </div>
  <div class="wrap">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</div>
</section>'''

    items = bk['reviews']['items']
    picks = [items[0], items[3], items[7]]
    score = f'''<div class="score">
      <p class="score-n">{esc(rv['stats'][0][0])}</p>
      {STARS}
      <p class="score-l"><span>{esc(rv['stats'][0][1])}</span> <span><b>{esc(rv['stats'][1][0])}</b> {esc(rv['stats'][1][1])}</span></p>
    </div>'''
    reviews = f'''<section class="sec sec--tint sec--reviews" id="reviews">
  <div class="wrap">
    {head_block(bk['reviews']['h2'], esc(bk['reviews']['p']), more_link(ctx, '/reviews/', 'Read All Reviews'))}
    <div class="reviews-home">
      {score}
      {review(picks[0], 'review--lead')}
      {review(picks[1])}
      {review(picks[2])}
    </div>
  </div>
</section>'''

    areas = section(ai['h1'], area_groups(ctx, ai['groups']), 'areas', esc(ai['sub']), 'sec--areas')

    faq = f'''<section class="sec sec--tint sec--faq" id="faq">
  <div class="wrap faq-grid">
    <header class="faq-head" data-wipe>
      <h2>Frequently Asked Questions</h2>
      <p class="lead">Common questions about dryer vent maintenance.</p>
      {more_link(ctx, '/faq/', 'View All FAQs')}
    </header>
    {faq_list(ctx, h['faq'], 'home-faq')}
  </div>
</section>'''

    body = '\n'.join([stage, services, process, about, reviews, areas, faq, cta(ctx, ab['cta']['h2'], sid='book')])
    return layout(ctx, h['meta'], body, '/')


def page_services(ctx, d):
    si = d['services_index']
    body = page_header(ctx, [('', 'Services')], si['h1'], si['sub'], d=d) + f'''
<section class="sec"><div class="wrap">{card_grid(ctx, si['rows'], eager=3)}</div></section>
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'sec--tint sec--viewer')}
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, si['meta'], body, '/services/')


def page_service(ctx, d, s):
    """One of the six services. s['why'] = h2, p[], list[], img.  s['process'] = h2, p, steps[].  s['cta'] = h2, btn."""
    others = [r for r in d['services_index']['rows'] if not r['href'].endswith('/%s/' % s['slug'])]
    why = '<div class="duo"><div>%s%s</div><figure class="duo-photo wipe-photo" data-wipe>%s</figure></div>' % (
        ''.join('<p>%s</p>' % ctx.rich(p) for p in s['why']['p']), check_list(ctx, s['why']['list']), ctx.img(s['why']['img']))
    body = page_header(ctx, [('/services/', 'Services'), ('', s['h1'])], s['h1'], s['sub'], pair=SERVICE_PAIR.get(s['slug']), d=d) + f'''
{section(s['why']['h2'], why)}
{section(s['process']['h2'], step_list(s['process']['steps']), '', esc(s['process']['p']), 'sec--tint')}
{section(d['services_index']['h1'], card_grid(ctx, others[:3]), '', '', '', more_link(ctx, '/services/', 'View All Services'))}
{cta(ctx, s['cta']['h2'], btn=s['cta']['btn'] or 'Book Now')}'''
    return layout(ctx, s['meta'], body, '/services/')


def page_areas(ctx, d):
    ai = d['areas_index']
    groups = ''.join(section(g['h2'], card_grid(ctx, g['cards'], eager=3 if i == 0 else 0), '', esc(g['p']), 'sec--tint' if i else '') for i, g in enumerate(ai['groups']))
    body = page_header(ctx, [('', 'Service Areas')], ai['h1'], ai['sub'], d=d) + groups + cta(ctx, d['about']['cta']['h2'])
    return layout(ctx, ai['meta'], body, '/areas/')


def page_area(ctx, d, a):
    """One of the twelve areas. a['label'], a['photo'] (photo name), a['btn'], a['serve'] = h2, p, zones[{name, places[]}],
    a['why'] = h3, list[], btn.  a['map'] = h2, p, src (a Google map on the live site)."""
    zones = rows([(z['name'], ', '.join(esc(p) for p in z['places'])) for z in a['serve']['zones']], 'rows--zones')
    extra = '<p class="label">%s</p>' % esc(a['label']) if a['label'] else ''
    n = [x['slug'] for x in d['areas']].index(a['slug'])
    serve = '<div class="duo"><div>%s</div><figure class="duo-photo wipe-photo" data-wipe>%s</figure></div>' % (zones, ctx.img({'src': a['photo'], 'alt': a['h1']}))
    body = page_header(ctx, [('/areas/', 'Service Areas'), ('', a['h1'])], a['h1'], a['sub'], extra=extra, btn=a['btn'] or 'Book Now',
                       pair=AREA_PAIRS[n % len(AREA_PAIRS)], d=d) + f'''
{section(a['serve']['h2'], serve, '', esc(a['serve']['p']))}
{section(a['why']['h3'], check_list(ctx, a['why']['list']) + '<p class="actions">%s</p>' % book_link(ctx, a['why']['btn'] or 'Book Now'), '', '', 'sec--tint')}
{section(a['map']['h2'], ctx.embed(a['map']['src'], 'Map of the coverage area'), '', esc(a['map']['p']))}
{section(d['areas_index']['h1'], area_groups(ctx, d['areas_index']['groups'], skip=a['slug'], full=False), '', '', 'sec--areas sec--tint')}
{cta(ctx, d['about']['cta']['h2'], btn=a['btn'] or 'Book Now')}'''
    return layout(ctx, a['meta'], body, '/areas/')


def page_articles(ctx, d):
    ax = d['articles_index']
    body = page_header(ctx, [('', 'Articles')], ax['h1'], ax['sub'], actions=False, d=d) + f'''
<section class="sec"><div class="wrap">{card_grid(ctx, ax['cards'], eager=3)}</div></section>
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
    related = ''.join('<li><a href="%s">%s%s</a></li>' % (ctx.url(r['href']), esc(r['title']), ARROW) for r in a['related'])
    fin = a['final'] or {'h2': d['about']['cta']['h2'], 'p': ''}
    body = f'''<section class="page-head page-head--plain page-head--article">
  <div class="wrap page-head-grid">
    <div class="page-head-text">
      {crumbs(ctx, [('/articles/', 'Articles'), ('', a['h1'])])}
      <h1>{esc(a['h1'])}</h1>
      <p class="lead">{esc(a['lead'])}</p>
    </div>
  </div>
</section>
<div class="wrap article-layout">
  <article class="prose">{''.join(parts)}</article>
  <aside class="article-aside">
    <div class="aside-box"><h2>{esc(box['h3'])}</h2><p>{ctx.rich(box['p'])}</p><p class="actions">{book_link(ctx, box['btn'] or 'Book Now')} {call_link()}</p></div>
    {'<nav class="aside-more" aria-label="Keep reading"><h2>Keep Reading</h2><ul>%s</ul></nav>' % related if related else ''}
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
    details = rows([(r[0], cell(r[1])) for r in ab['details']['rows']])
    story = ''.join('<p>%s</p>' % ctx.rich(p) for p in ab['story'][:-1])
    body = page_header(ctx, [('', 'About')], ab['h1'], ab['sub'], photo=ab['img']) + f'''
<section class="sec sec--figures"><div class="wrap">{stat_list([(n['value'], n['label']) for n in ab['numbers']])}</div></section>
<section class="sec story"><div class="wrap story-grid"><div class="prose">{story}</div><p class="callout"><strong>{esc(ab['card']['h3'])}</strong> {esc(ab['card']['p'])}</p></div></section>
{section(ab['way']['h2'], check_list(ctx, ab['way']['list']) + '<p class="actions">%s</p>' % book_link(ctx), '', '', 'sec--tint')}
{section(ab['details']['h2'], details)}
{cta(ctx, ab['cta']['h2'])}'''
    return layout(ctx, ab['meta'], body, '/about/')


def page_faq(ctx, d):
    f = d['faq']
    body = page_header(ctx, [('', 'FAQ')], f['h1'], f['sub'], actions=False, d=d) + f'''
<section class="sec"><div class="wrap wrap--narrow">{faq_list(ctx, f['items'], 'faq')}</div></section>
{cta(ctx, f['cta']['h2'], f['cta']['p'], first='<a class="close-go" href="%s">Contact Us%s</a>' % (ctx.url('/contact/'), ARROW))}'''
    return layout(ctx, f['meta'], body, '/faq/')


def page_gallery(ctx, d):
    """44 real job photos, each with a caption. script.js opens them in the <dialog>."""
    g = d['gallery']
    figs = ''.join('<button type="button" class="shot" aria-label="Open photo: %s">%s<span>%s</span></button>' % (esc(f['cap']), ctx.img(f['img'], lazy=i > 3), esc(f['cap'])) for i, f in enumerate(g['figs']))
    body = page_header(ctx, [('', 'Gallery')], g['h1'], g['sub'], actions=False, d=d) + f'''
{section('Before and After', before_after(ctx, d, start=15), '', 'Drag the slider to see the difference.', 'sec--tint sec--viewer')}
<section class="sec"><div class="wrap"><div class="gallery">{figs}</div></div></section>
<dialog class="lightbox" aria-label="Photo"><img src="{ctx.pic(g['figs'][0]['img']['src'])}" alt=""><p></p><form method="dialog"><button class="btn btn--small">Close</button></form></dialog>
{cta(ctx, d['about']['cta']['h2'])}'''
    return layout(ctx, g['meta'], body, '/gallery/')


def page_reviews(ctx, d):
    r, bk = d['reviews'], d['booking']
    rate = '<a class="close-go" href="%s" target="_blank" rel="noopener">%s%s</a>' % (esc(r['rate']['href']), esc(r['rate']['btn']), ARROW)
    body = page_header(ctx, [('', 'Reviews')], r['h1'], r['sub'], d=d) + f'''
<section class="sec sec--figures"><div class="wrap">{stat_list(r['stats'])}</div></section>
{section(bk['reviews']['h2'], review_list(bk['reviews']), '', esc(bk['reviews']['p']), 'sec--tint')}
{section(r['h2'], ctx.embed(r['iframe'], 'Live Google reviews'))}
{cta(ctx, r['rate']['text'][0], r['rate']['text'][1], first=rate)}'''
    return layout(ctx, r['meta'], body, '/reviews/')


def page_booking(ctx, d):
    """The booking page. Its main button must be <button type="button" data-demo-book>: the demo never books anything."""
    b = d['booking']
    import re as _re
    band = ''.join('<li>%s</li>' % esc(x) for x in _re.findall(r'<strong>(.*?)</strong>', b['band']))
    body = f'''<section class="page-head page-head--booking">
  <div class="wrap page-head-grid">
    <div class="page-head-text">
      {crumbs(ctx, [('', 'Book Online')])}
      <h1>{esc(b['h1'])}</h1>
      <p class="lead">{esc(b['promise'])}</p>
      <p class="actions"><button class="btn" type="button" data-demo-book>{esc(b['btn'])}{ARROW}</button> {call_link()} <a class="more" href="{esc(b['wa'])}" target="_blank" rel="noopener">Chat on WhatsApp{ARROW}</a></p>
      <p class="note">{esc(b['note'])}</p>
      <p class="note rating">{STARS} {esc(b['rating'])}</p>
      <ul class="trust">{''.join('<li>%s</li>' % esc(x) for x in b['assurances'])}</ul>
    </div>
    {split_fig(ctx, KIND_PAIR['booking'], d, 'split--band', lazy=False)}
  </div>
</section>
{section(b['steps']['h2'], step_list(b['steps']['items']), '', esc(b['steps']['p']))}
{section('Before and After', before_after(ctx, d), '', 'Drag the slider to see the difference.', 'sec--tint sec--viewer')}
{section(b['included']['h2'], check_list(ctx, b['included']['items']) + '<p class="note">%s</p>' % esc(b['included']['note']), '', esc(b['included']['p']))}
{section(b['reviews']['h2'], review_list(b['reviews']) + '<div class="serving"><p>Proudly serving</p><ul class="trust">%s</ul></div>' % band, '', '%s %s.' % (esc(b['reviews']['score']), esc(b['reviews']['count'])), 'sec--tint', more_link(ctx, '/reviews/', 'Read all reviews'))}
{section(b['faq']['h2'], faq_list(ctx, b['faq']['items'], 'booking-faq'), '', esc(b['faq']['p']))}
{cta(ctx, b['final']['h2'], b['final']['p'], btn=b['btn'], demo_book=True)}'''
    return layout(ctx, b['meta'], body)


def page_contact(ctx, d):
    """The contact form. The demo guard stops it from sending. Keep every field, its label and its id."""
    c = d['contact']
    ways = rows([(w['label'], '<a href="%s"%s>%s</a> <span>%s</span>' % (
        esc(w['href']), ' target="_blank" rel="noopener"' if w['href'].startswith('http') else '', esc(w['big']), esc(w['desc']))) for w in c['ways']], 'rows--ways')
    body = page_header(ctx, [('', 'Contact')], c['h1'], '', actions=False, d=d) + f'''
<section class="sec contact">
  <div class="wrap contact-grid">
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
      <button class="btn" type="submit">{esc(c['submit'])}{ARROW}</button>
    </form>
  </div>
  <div><h2>Other Ways to Reach Us</h2>{ways}</div>
  </div>
</section>
{cta(ctx, c['skip'], btn=c['skip_btn'])}'''
    return layout(ctx, c['meta'], body, '/contact/')


def page_thanks(ctx, d):
    t = d['thanks']
    body = page_header(ctx, [('', 'Thank You')], t['h1'], t['sub'], actions=False, d=d) + f'''
{section(t['next']['h2'], step_list(t['next']['steps']), '', esc(t['next']['p']))}
{section(t['tips']['h2'], check_list(ctx, t['tips']['items']), '', esc(t['tips']['p']), 'sec--tint')}
{cta(ctx, t['help']['h'], t['help']['p'], first='<a class="close-go" href="%s">Call %s%s</a>' % (TEL, PHONE, ARROW))}'''
    return layout(ctx, t['meta'], body)


def page_404(ctx, d):
    n = d['notfound']
    links = '<ul class="link-list">%s</ul>' % ''.join('<li><a href="%s">%s%s</a></li>' % (ctx.url(l['href']), esc(l['title']), ARROW) for l in n['popular']['links'])
    body = f'''<section class="page-head page-head--404">
  <div class="wrap page-head-grid">
    <div class="page-head-text">
      <p class="label">Error 404</p>
      <h1>{esc(n['h1'])}</h1>
      <p class="lead">{esc(n['sub'])}</p>
      <p class="actions"><a class="btn" href="{ctx.url('/')}">Back to Home{ARROW}</a> {more_link(ctx, '/services/', 'View Services')}</p>
    </div>
    {split_fig(ctx, KIND_PAIR['notfound'], d, 'split--band', lazy=False)}
  </div>
</section>
{section(n['popular']['h2'], links, '', esc(n['popular']['p']))}
{cta(ctx, n['strip']['h2'], n['strip']['p'], btn='Book Online Now')}'''
    return layout(ctx, n['meta'], body)
