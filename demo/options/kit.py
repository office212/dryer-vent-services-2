"""Helpers shared by every design option. A theme starts with:  from kit import *

Nothing here writes anywhere. build.py does the writing, and only inside demo/options/dist/.
"""
import html
import re

SITE = 'https://www.dryer-ventservices.com'
PHONE = '347-244-9382'
TEL = 'tel:+13472449382'
WA = 'https://wa.me/13472449382'
MAIL = 'office@dryer-ventservices.com'
TERMS = 'https://pro.housecallpro.com/DryerVentServices/556059/terms'

# The site's real navigation, as live paths. Turn a live path into a demo link with ctx.url(path).
NAV = [('/services/', 'Services'), ('/areas/', 'Service Areas'), ('/gallery/', 'Gallery'), ('/reviews/', 'Reviews'),
       ('/articles/', 'Articles'), ('/about/', 'About'), ('/faq/', 'FAQ'), ('/contact/', 'Contact')]
FOOT_EXPLORE = [('/', 'Home'), ('/about/', 'About'), ('/gallery/', 'Gallery'), ('/reviews/', 'Reviews'), ('/faq/', 'FAQ'), ('/articles/', 'Articles')]
FOOT_SERVICES = [('/services/cleaning/', 'Dryer Vent Cleaning'), ('/services/repairs/', 'Vent Repair'), ('/services/installations/', 'Vent Installation'),
                 ('/areas/', 'Service Areas'), ('/booking/', 'Book Online')]

__all__ = ['SITE', 'PHONE', 'TEL', 'WA', 'MAIL', 'TERMS', 'NAV', 'FOOT_EXPLORE', 'FOOT_SERVICES', 'esc', 'plain', 'head', 'reviewer']


def esc(s):
    """Escape plain text for HTML."""
    return html.escape(s or '', quote=True)


def plain(s):
    """Strip tags from a rich string."""
    return re.sub(r'<[^>]+>', '', s or '')


def reviewer(r):
    """A review's name without the '5 months ago' tail that the live widget glues on."""
    return r['name'].replace(r.get('when', ''), '').strip()


def head(ctx, meta, fonts='', theme_color='', extra=''):
    """The required <head> content. Every page must have exactly this title, description and robots line."""
    f = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n'
         '<link rel="stylesheet" href="%s">\n' % esc(fonts)) if fonts else ''
    tc = '<meta name="theme-color" content="%s">\n' % esc(theme_color) if theme_color else ''
    return f'''<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(meta['title'])}</title>
<meta name="description" content="{esc(meta['description'])}">
<meta name="robots" content="noindex, nofollow">
{tc}<link rel="icon" type="image/png" href="{ctx.pic('favicon.png')}">
{f}<link rel="stylesheet" href="{ctx.asset('style.css')}">
{extra}'''


class Ctx:
    """Knows where the current page lives, so links, files and photos resolve from any depth.

    ctx.path   '' for the homepage, 'services/cleaning/' for a service page, and so on
    ctx.kind   home, services, service, areas, area, articles, article, about, faq, gallery, reviews, booking, contact, thanks, notfound
    """

    known = set()   # every page path of the site, filled in by build.py
    sizes = {}      # photo name -> (width, height), filled in by build.py

    def __init__(self, path, kind):
        self.path = path
        self.kind = kind
        self.rel = '../' * path.count('/')

    def url(self, href):
        """Live path ('/services/cleaning/', '/', '/faq/#x') -> link to that page of this demo. Anything else comes back unchanged."""
        if not href or not href.startswith('/'):
            return href
        p, sep, frag = href.partition('#')
        inner = p.strip('/')
        if (inner + '/' if inner else '') not in self.known:
            return SITE + href
        return self.rel + (inner + '/' if inner else '') + 'index.html' + (sep + frag)

    def asset(self, name):
        """A file of this theme: style.css, script.js, or anything else you put in the theme folder."""
        return self.rel + name

    def shared(self, name):
        """A file from demo/options/shared/: guard.js, vendor/gsap.min.js, ..."""
        return self.rel + '../shared/' + name

    def pic(self, name=''):
        """A photo by its name in the photo list (IMAGES.md). ctx.pic('') is the photo folder itself, for scripts."""
        return self.rel + '../img/' + name

    def img(self, im, cls='', lazy=True, attrs=''):
        """An <img> for a photo record from the content ({'src','alt','w','h'}) or for a photo name. Width and height are always set."""
        if not im:
            return ''
        if isinstance(im, str):
            im = {'src': im, 'alt': ''}
        if not im.get('src'):
            return ''
        w, h = self.sizes.get(im['src'], (im.get('w'), im.get('h')))
        wh = ' width="%s" height="%s"' % (w, h) if w and h else ''
        return '<img src="%s" alt="%s"%s%s%s decoding="async"%s>' % (
            self.pic(im['src']), esc(im.get('alt', '')), wh, ' class="%s"' % cls if cls else '',
            ' loading="lazy"' if lazy else ' fetchpriority="high"', ' ' + attrs if attrs else '')

    def rich(self, s):
        """Inline HTML taken from the live page (<strong>, <a href="/...">): its internal links point at this demo."""
        return re.sub(r'href="(/[^"]*)"', lambda m: 'href="%s"' % self.url(m.group(1)), s or '')

    def embed(self, src, title):
        """Stand-in for a frame from another site (the live Google reviews widget, a Google map). Style .embed-note."""
        return ('<div class="embed-note" data-embed-src="%s"><p><strong>%s</strong></p>'
                '<p>On the real site a live frame from another service loads here. It is left out of this demo.</p></div>') % (esc(src), esc(title))
