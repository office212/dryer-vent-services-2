"""Reads the live pages and returns their content as plain data. Nothing is written to the live site."""
import os
import re
from bs4 import BeautifulSoup

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def soup(path):
    with open(os.path.join(ROOT, path), encoding='utf-8') as fh:
        return BeautifulSoup(fh.read(), 'html.parser')


def text(el):
    return re.sub(r'\s+', ' ', el.get_text(' ', strip=True)).strip() if el else ''


def inner(el):
    """Inner HTML with only simple inline tags kept."""
    if not el:
        return ''
    out = []
    for node in el.children:
        if getattr(node, 'name', None) is None:
            out.append(str(node).replace('<', '&lt;'))
        elif node.name in ('strong', 'b', 'em', 'i'):
            tag = 'strong' if node.name in ('strong', 'b') else 'em'
            out.append('<%s>%s</%s>' % (tag, inner(node), tag))
        elif node.name == 'a' and node.get('href'):
            out.append('<a href="%s">%s</a>' % (node['href'], inner(node)))
        elif node.name == 'br':
            out.append('<br>')
        else:
            out.append(inner(node))
    return re.sub(r'\s+', ' ', ''.join(out)).strip()


def img(el):
    if not el:
        return None
    return {'src': el.get('src'), 'alt': el.get('alt', ''), 'w': el.get('width'), 'h': el.get('height')}


def meta(doc):
    d = doc.find('meta', attrs={'name': 'description'})
    return {'title': text(doc.title), 'description': d.get('content', '') if d else ''}


def checklist(el):
    return [inner(li) for li in el.select('li')] if el else []


def faq_items(scope):
    items = []
    for it in scope.select('.faq-item'):
        q = it.select_one('.faq-q')
        qt = q.select_one('.t') or q.find('span') or q
        body = it.select_one('.faq-body')
        paras = [inner(p) for p in body.find_all(['p', 'li'])] or [inner(body)]
        items.append({'q': text(qt), 'a': paras})
    return items


# ------------------------------------------------------------------ pages
def home():
    d = soup('index.html'); m = d.main
    return {
        'meta': meta(d),
        'h1': inner(m.select_one('.hero-title')).replace('<br>', ' '),
        'sub': text(m.select_one('.hero-sub')),
        'trust': [text(x) for x in m.select('.trust-item span')],
        'faq': faq_items(m.select_one('.home-faq')),
        'reviews_iframe': m.select_one('#hcp-reviews-iframe').get('data-src'),
        'ba_first': {'before': m.select_one('#ba-before-img').get('alt'), 'after': m.select_one('#ba-after-img').get('alt')},
    }


def services_index():
    d = soup('services/index.html'); m = d.main
    rows = [{'href': a['href'], 'title': text(a.select_one('.svc-title')), 'desc': text(a.select_one('.svc-desc')),
             'img': img(a.select_one('img'))} for a in m.select('a.svc-row')]
    return {'meta': meta(d), 'h1': text(m.h1), 'sub': text(m.select_one('.page-hero p:not([class*=eyebrow])')), 'rows': rows}


def service(slug):
    d = soup('services/%s/index.html' % slug); m = d.main
    hero = m.select_one('.page-hero')
    two = m.select_one('.two-col')
    left = two.find('h2').parent
    proc = m.select_one('.svc-process')
    cta = m.select_one('.svc-cta')
    return {
        'slug': slug, 'meta': meta(d), 'h1': text(hero.h1),
        'sub': text(hero.select_one('p:not([class*=eyebrow])')),
        'why': {'h2': text(two.h2), 'p': [inner(p) for p in left.find_all('p', recursive=False)],
                'list': checklist(two.select_one('.checklist')), 'img': img(two.find('img'))},
        'process': {'h2': text(proc.h2), 'p': text(proc.select_one('.container > p, .center > p')),
                    'steps': [{'h': re.sub(r'^\d+\.\s*', '', text(c.find(['h3', 'h4']))), 'p': text(c.p)} for c in proc.select('.process-card')]},
        'cta': {'h2': text(cta.h2), 'btn': text(cta.select_one('a.btn'))},
    }


def areas_index():
    d = soup('areas/index.html'); m = d.main
    groups = []
    for wrap in m.select('.section-title-wrap'):
        grid = wrap.find_next_sibling(class_='areas-grid')
        groups.append({'h2': text(wrap.h2), 'p': text(wrap.select_one('p.muted')),
                       'cards': [{'href': a['href'], 'title': text(a.select_one('.area-card-title')),
                                  'desc': text(a.select_one('.area-card-desc')), 'img': img(a.img)} for a in grid.select('a.area-card')]})
    hero = m.select_one('.page-hero')
    return {'meta': meta(d), 'h1': text(hero.h1), 'sub': text(hero.select_one('p:not([class*=eyebrow])')), 'groups': groups}


def area(slug):
    d = soup('areas/%s/index.html' % slug); m = d.main
    hero = m.select_one('.hero-modern')
    bg = re.search(r"url\('([^']+)'\)", hero.get('style', ''))
    two = m.select_one('.two-col')
    card = m.select_one('.card.media')
    mapsec = m.find('iframe').find_parent('section')
    return {
        'slug': slug, 'meta': meta(d), 'h1': text(hero.h1), 'label': text(hero.select_one('.section-label')).title(),
        'sub': text(hero.select_one('.hero-sub')), 'btn': text(hero.select_one('a.btn')),
        'photo': re.sub(r'\.jpe?g$', '.webp', bg.group(1)) if bg else None,
        'serve': {'h2': text(two.h2), 'p': text(two.select_one('p.muted')),
                  'zones': [{'name': text(x.summary), 'places': [text(s) for s in x.select('.nb-content span')]} for x in two.find_all('details')]},
        'why': {'h3': text(card.find(['h3', 'h4'])), 'list': checklist(card.select_one('.checklist')), 'btn': text(card.select_one('a.btn'))},
        'map': {'h2': text(mapsec.h2), 'p': text(mapsec.select_one('p.muted')), 'src': m.find('iframe').get('src') or m.find('iframe').get('data-src')},
    }


def articles_index():
    d = soup('articles/index.html'); m = d.main
    hero = m.select_one('.articles-hero')
    cards = []
    for c in m.select('.card.media'):
        a = c.find('a', href=True)
        cards.append({'href': a['href'], 'title': text(c.h2), 'desc': text(c.select_one('p.muted')), 'img': img(c.img)})
    return {'meta': meta(d), 'h1': text(hero.h1), 'sub': text(hero.select_one('p:not([class*=eyebrow])')), 'cards': cards}


def article(slug):
    d = soup('articles/%s/index.html' % slug); m = d.main
    hero = m.select_one('.articles-hero')
    post = m.select_one('.blog-post')
    blocks = []
    for c in post.find_all(recursive=False):
        cls = c.get('class') or []
        if 'related-articles' in cls or 'cta-box' in cls:
            continue
        if c.name == 'img':
            blocks.append({'t': 'img', 'img': img(c)})
        elif c.name in ('picture', 'figure'):
            blocks.append({'t': 'img', 'img': img(c.find('img')), 'cap': text(c.find('figcaption'))})
        elif c.name in ('h2', 'h3'):
            blocks.append({'t': c.name, 'html': inner(c)})
        elif c.name == 'p':
            if c.find('img'):
                blocks.append({'t': 'img', 'img': img(c.find('img'))})
            elif text(c):
                blocks.append({'t': 'p', 'html': inner(c)})
        elif c.name in ('ul', 'ol'):
            blocks.append({'t': c.name, 'items': [inner(li) for li in c.find_all('li', recursive=False)]})
        elif c.name == 'blockquote':
            blocks.append({'t': 'quote', 'html': inner(c)})
        elif text(c):
            blocks.append({'t': 'p', 'html': inner(c)})
    rel = post.select_one('.related-articles')
    box = post.select_one('.cta-box')
    fin = m.select_one('.final-cta')
    return {
        'slug': slug, 'meta': meta(d), 'h1': text(hero.h1),
        'lead': text(hero.select_one('p:not([class*=eyebrow])')),
        'blocks': blocks,
        'related': [{'href': a['href'], 'title': text(a)} for a in rel.select('a')] if rel else [],
        'box': {'h3': text(box.find(['h3', 'h4'])), 'p': inner(box.p), 'btn': text(box.select_one('a.btn'))} if box else None,
        'final': {'h2': text(fin.h2), 'p': text(fin.select_one('p.muted'))} if fin else None,
    }


def about():
    d = soup('about/index.html'); m = d.main
    hero = m.select_one('.page-hero')
    story = m.select_one('.about-story')
    textcol = story.find('h2').parent if story.find('h2') else story
    det = m.select_one('.about-details-card')
    cta = m.select_one('.about-cta')
    return {
        'meta': meta(d), 'h1': text(hero.h1), 'sub': text(hero.select_one('.about-subtitle')),
        'numbers': [{'value': text(n.select_one('.about-number-value')), 'label': text(n.select_one('.about-number-label'))} for n in m.select('.about-number')],
        'card': {'h3': text(m.select_one('.about-story .card.media h3')), 'p': text(m.select_one('.about-story .card.media .inner p'))},
        'story': [inner(p) for p in story.find_all('p') if 'about-eyebrow' not in (p.get('class') or []) and text(p)],
        'way': {'h2': text(story.select_one('.about-section-title')), 'list': checklist(story.select_one('.checklist'))},
        'img': img(story.find('img')), 'img_cap': text(story.select_one('.card.media .inner')),
        'details': {'h2': text(det.h2), 'rows': [[text(c) for c in r.find_all(recursive=False)] for r in det.select('.about-detail')]},
        'cta': {'h2': text(cta.h2)},
    }


def faq():
    d = soup('faq/index.html'); m = d.main
    strip = d.select_one('.faq-dark-strip')
    return {'meta': meta(d), 'h1': text(m.h1), 'sub': text(m.select_one('.faq-page-intro')),
            'items': faq_items(m.select_one('.faq-page-list')),
            'cta': {'h2': text(strip.h2), 'p': text(strip.select_one('p:not([class])'))}}


def gallery():
    d = soup('gallery/index.html'); m = d.main
    hero = m.select_one('.page-hero')
    figs = [{'img': img(f.img), 'cap': text(f.figcaption)} for f in m.select('.gallery-grid figure')]
    raw = open(os.path.join(ROOT, 'gallery/index.html'), encoding='utf-8').read()
    for mm in re.finditer(r"\{\s*name\s*:\s*['\"]([^'\"]+)['\"]\s*,\s*w\s*:\s*(\d+)\s*,\s*h\s*:\s*(\d+)\s*,\s*alt\s*:\s*(['\"])(.*?)\4\s*\}", raw):
        src = '/images/gallery/%s.webp' % mm.group(1)
        if os.path.exists(os.path.join(ROOT, src.lstrip('/'))) and not any(f['img']['src'] == src for f in figs):
            figs.append({'img': {'src': src, 'alt': mm.group(5), 'w': mm.group(2), 'h': mm.group(3)}, 'cap': mm.group(5)})
    return {'meta': meta(d), 'h1': text(hero.h1), 'sub': text(hero.select_one('p:not([class*=eyebrow])')), 'figs': figs}


def reviews():
    d = soup('reviews/index.html'); m = d.main
    hero = m.select_one('.page-hero')
    strip = m.select_one('.rating-strip-inner')
    rate = m.select_one('.review-rate-card')
    fr = m.find('iframe')
    return {'meta': meta(d), 'h1': text(hero.h1), 'sub': text(hero.select_one('p:not([class*=eyebrow])')),
            'stats': [[text(c) for c in s.find_all(recursive=False)] for s in strip.find_all(recursive=False)],
            'h2': text(m.select_one('h2.center')), 'iframe': fr.get('src') or fr.get('data-src'),
            'rate': {'text': [text(p) for p in rate.find_all(['p', 'h3'])], 'href': rate.a['href'], 'btn': text(rate.a)}}


def booking():
    d = soup('booking/index.html'); m = d.main
    hero = m.select_one('.booking-hero')
    secs = m.find_all('section', recursive=False)
    def head(sec):
        return {'h2': text(sec.h2), 'p': text(sec.select_one('.center p.muted'))}
    steps_sec = m.select_one('.steps-grid').find_parent('section')
    inc_sec = m.select_one('.included-wrap').find_parent('section')
    rev_sec = m.select_one('.reviews-carousel').find_parent('section')
    faq_sec = m.select_one('.faq-grid').find_parent('section')
    fin = m.select_one('.final-cta')
    return {
        'meta': meta(d), 'h1': text(hero.h1), 'promise': text(hero.select_one('.promise')),
        'rating': text(hero.select_one('.rating-line')).replace('★', '').strip(), 'btn': text(hero.select_one('button.btn--primary')),
        'note': text(hero.select_one('.hero-note')), 'assurances': [text(c).lstrip('✓ ').strip() for c in hero.select('.assurances > span')],
        'wa': hero.select_one('.btn--ghost-wa').get('href'),
        'steps': dict(head(steps_sec), items=[{'h': text(c.find(['h3', 'h4'])), 'p': text(c.p)} for c in steps_sec.select('.step-card')]),
        'included': dict(head(inc_sec), items=checklist(inc_sec.select_one('.included-list')), note=text(inc_sec.select_one('.included-note'))),
        'reviews': dict(head(rev_sec), score=text(rev_sec.select_one('.reviews-score .big')), count=text(rev_sec.select_one('.reviews-score .count')),
                        items=[{'text': text(c.find(['p', 'blockquote'])), 'name': text(c.select_one('.reviewer').find(['strong', 'b', 'span', 'div']) or c.select_one('.reviewer')),
                                'when': text(c.select_one('.reviewer').find_all(['span', 'div', 'small'])[-1]) if c.select_one('.reviewer').find_all(['span', 'div', 'small']) else ''}
                               for c in rev_sec.select('.review-card')]),
        'band': inner(m.select_one('.area-band .container')),
        'faq': dict(head(faq_sec), items=faq_items(faq_sec)),
        'final': {'h2': text(fin.h2), 'p': text(fin.select_one('p.muted'))},
    }


def contact():
    d = soup('contact/index.html'); m = d.main
    form = m.select_one('#contactForm')
    fields = []
    for lab in form.find_all('label'):
        fields.append(text(lab))
    ways = [{'label': text(w.select_one('.method-label')), 'big': text(w.select_one('.method-big')), 'href': w.select_one('.method-big').get('href'),
             'desc': text(w.select_one('.method-desc')), 'link': text(w.select_one('.method-link'))} for w in m.select('.method')]
    strip = m.select_one('.skip-strip')
    return {'meta': meta(d), 'h1': text(m.h1), 'form_h2': text(form.find_previous('h2')), 'form_note': text(m.select_one('.hero-note')),
            'labels': fields, 'submit': text(form.select_one('.btn-submit')), 'ways': ways,
            'skip': text(strip.select_one('.skip-text')), 'skip_btn': text(strip.select_one('.hcp-button'))}


def thanks():
    d = soup('thanks/index.html'); m = d.main
    hero = m.select_one('.hero')
    secs = m.select('section.section')
    return {'meta': meta(d), 'h1': text(hero.h1), 'sub': text(hero.find('p')),
            'next': {'h2': text(secs[0].h2), 'p': text(secs[0].select_one('.lead')), 'steps': [{'h': text(s.find(['h3', 'h4'])), 'p': text(s.p)} for s in secs[0].select('.step')]},
            'tips': {'h2': text(secs[1].h2), 'p': text(secs[1].select_one('.lead')), 'items': [inner(x.p) for x in secs[1].select('.tip')]},
            'help': {'h': text(m.select_one('.help-card').find(['h3', 'h4'])), 'p': text(m.select_one('.help-card p'))}}


def notfound():
    d = soup('404.html'); m = d.main
    hero = m.select_one('.hero')
    sec = m.select_one('section.section')
    strip = m.select_one('.booking-strip')
    return {'meta': meta(d), 'h1': text(hero.h1), 'sub': text(hero.find('p')),
            'popular': {'h2': text(sec.h2), 'p': text(sec.select_one('.lead')), 'links': [{'href': a['href'], 'title': text(a)} for a in sec.select('.link-grid a')]},
            'strip': {'h2': text(strip.h2), 'p': text(strip.find('p'))}}


def ba_pairs():
    folder = os.path.join(ROOT, 'assets/img/before-after')
    ids = sorted({n[:4] for n in os.listdir(folder) if n.endswith('-before.webp')})
    return ['/assets/img/before-after/' + i for i in ids]


def everything():
    svc = [r['href'].strip('/').split('/')[-1] for r in services_index()['rows']]
    area_slugs = sorted(n for n in os.listdir(os.path.join(ROOT, 'areas')) if os.path.isfile(os.path.join(ROOT, 'areas', n, 'index.html')))
    art_slugs = sorted(n for n in os.listdir(os.path.join(ROOT, 'articles')) if os.path.isfile(os.path.join(ROOT, 'articles', n, 'index.html')))
    return {
        'home': home(), 'services_index': services_index(), 'services': [service(s) for s in svc],
        'areas_index': areas_index(), 'areas': [area(s) for s in area_slugs],
        'articles_index': articles_index(), 'articles': [article(s) for s in art_slugs],
        'about': about(), 'faq': faq(), 'gallery': gallery(), 'reviews': reviews(), 'booking': booking(),
        'contact': contact(), 'thanks': thanks(), 'notfound': notfound(), 'ba': ba_pairs(),
    }


if __name__ == '__main__':
    import json
    import sys
    data = everything()
    json.dump(data, sys.stdout, indent=1)
