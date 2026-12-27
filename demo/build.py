#!/usr/bin/env python3
"""
Builds the redesign demo: a copy of every page of the site under /demo/, with
one shared design layer on top. The live pages are only read, never written.

    python3 demo/build.py                 # writes demo/**/index.html (served at /demo/)
    python3 demo/build.py --standalone D  # writes a self-contained copy to folder D,
                                          # with relative links and its own assets

What each page gets:
  - redesign.css (type, colour, header, heroes, cards, closing sections, footer)
  - a drawn airflow background in its opening (hero-flow.js)
  - "rd-" marker classes, so one stylesheet can restyle pages that were each
    built with their own class names
  - links that stay inside the demo
  - analytics and the online booking widget removed, forms not sent (demo-guard.js)
The homepage also gets the 3D "How a cleaning works" section and a closing step.
"""
import os
import re
import shutil
import sys

DEMO = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(DEMO)
OWN = ['redesign.css', 'demo.css', 'hero-flow.js', 'vent-story.js', 'demo-guard.js',
       'vendor/gsap.min.js', 'vendor/ScrollTrigger.min.js', 'vendor/three.module.min.js']
ASSET_EXT = ('.webp', '.jpg', '.jpeg', '.png', '.svg', '.ico', '.css', '.js', '.gif', '.mp4', '.webm', '.woff2')
ASSET_DIRS = ('images', 'assets')
FONTS = ('<link href="https://fonts.googleapis.com/css2?family=Instrument+Sans:wght@400;500;600;700'
         '&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">')

# class name patterns -> marker class the stylesheet can rely on
MARKERS = [
    (re.compile(r'^(page-hero|articles-hero|booking-hero|hero-modern|faq-page-wrap)$'), 'rd-hero'),
    (re.compile(r'eyebrow|^section-label$'), 'rd-eyebrow'),
    (re.compile(r'^(svc-cta|closing-strip|articles-final|about-cta|faq-dark-strip|skip-strip|booking-strip)$'), 'rd-closing'),
    (re.compile(r'call-link|^svc-cta-call$|^faq-strip-call$|^btn--ghost-call$|^bs-phone$|^phone-big$'), 'rd-call'),
    (re.compile(r'^(btn-pill|bs-btn|hcp-button|btn-submit|footer-book-btn|btn-orange)$'), 'rd-btn'),
    (re.compile(r'^(card|area-card|process-card|step-card|review-card|about-details-card|tip|step|help-card|'
                r'review-rate-card|cta-box|included-wrap|reviews-widget-frame)$'), 'rd-card'),
]


def pages():
    out = []
    for dirpath, dirnames, filenames in os.walk(ROOT):
        dirnames[:] = sorted(d for d in dirnames if d not in ('.git', '.github', 'demo', 'node_modules'))
        for name in sorted(filenames):
            if not name.endswith('.html'):
                continue
            rel = os.path.relpath(os.path.join(dirpath, name), ROOT).replace(os.sep, '/')
            if os.path.getsize(os.path.join(dirpath, name)) < 1000:   # redirect stubs (about.html -> /about/)
                continue
            out.append(rel)
    return out


def add_markers(html):
    def fix(m):
        tokens = m.group(2).split()
        extra = []
        for t in tokens:
            for pat, mark in MARKERS:
                if pat.search(t) and mark not in tokens and mark not in extra:
                    extra.append(mark)
        return m.group(1) + ' '.join(tokens + extra) + '"'
    html = re.sub(r'(<(?!body)[a-zA-Z][^<>]*?\sclass=")([^"]*)"', fix, html)
    # 404 and thanks use a bare <section class="hero">
    html = re.sub(r'<section class="hero"', '<section class="hero rd-hero"', html)
    return html


def strip_tracking(html):
    html = re.sub(r'\s*<script[^>]*googletagmanager\.com[^>]*>\s*</script>', '', html)
    html = re.sub(r'\s*<script>(?:(?!</script>).){0,400}?gtag\(\s*[\'"]config[\'"](?:(?!</script>).){0,200}?</script>', '', html, flags=re.S)
    html = html.replace('https://online-booking.housecallpro.com/script.js', 'about:blank#demo-booking-off')
    html = html.replace('https://www.googletagmanager.com/gtag/js?id=G-X77CVTW1CD', 'about:blank#demo-analytics-off')
    return html


def head_and_tail(html, is_home):
    html = re.sub(r'<title>(.*?)</title>', lambda m: '<title>Demo: ' + m.group(1) + '</title>', html, count=1, flags=re.S)
    html = re.sub(r'<meta name="robots"[^>]*>', '', html)
    html = html.replace('<head>', '<head>\n  <meta name="robots" content="noindex, nofollow">', 1)
    html = re.sub(r'\s*<link rel="canonical"[^>]*>', '', html)
    html = re.sub(r'\s*<meta (property="og:|name="twitter:)[^>]*>', '', html)
    html = re.sub(r'\s*<link rel="preload" as="image"[^>]*>', '', html)
    html = re.sub(r'\s*<script type="application/ld\+json">.*?</script>', '', html, flags=re.S)
    css = '  ' + FONTS + '\n  <link rel="stylesheet" href="/demo/redesign.css">\n'
    if is_home:
        css += '  <link rel="stylesheet" href="/demo/demo.css">\n'
    html = html.replace('</head>', css + '</head>', 1)
    # body marker classes
    def body(m):
        tag = m.group(0)
        if 'class="' in tag:
            return tag.replace('class="', 'class="rd ', 1)
        return tag.replace('<body', '<body class="rd"', 1)
    html = re.sub(r'<body[^>]*>', body, html, count=1)
    tail = '<p class="demo-flag">Demo, not the live site</p>\n<script src="/demo/demo-guard.js"></script>\n'
    tail += '<script src="/demo/hero-flow.js" defer></script>\n'
    if is_home:
        tail += ('<script src="/demo/vendor/gsap.min.js" defer></script>\n'
                 '<script src="/demo/vendor/ScrollTrigger.min.js" defer></script>\n'
                 '<script type="module" src="/demo/vent-story.js"></script>\n')
    return html.replace('</body>', tail + '</body>', 1)


def hero_canvas(html):
    """Put the airflow canvas first inside the page's opening section."""
    m = re.search(r'<(section|div)\b[^>]*class="[^"]*\brd-hero\b[^"]*"[^>]*>', html)
    if not m:
        return html
    return html[:m.end()] + '\n    <canvas class="demo-hero-art" id="hero-art" aria-hidden="true"></canvas>' + html[m.end():]


# ---------------------------------------------------------------- homepage extras
STORY = '''<section class="demo-story" id="how-it-works" aria-labelledby="demo-story-title">
    <div class="demo-story-stage">
      <div class="demo-story-visual">
        <canvas id="vent-scene" aria-hidden="true"></canvas>
        <p class="demo-story-note">3D illustration of a vent line</p>
      </div>
      <div class="demo-story-copy">
        <h2 id="demo-story-title">How a cleaning works</h2>
        <ol class="demo-steps">
          <li class="demo-step is-active">
            <h3>Assessment &amp; Testing</h3>
            <p>We measure current airflow levels and inspect the entire vent line to identify hidden clogs, disconnected joints, or damaged hoses before we begin.</p>
          </li>
          <li class="demo-step">
            <h3>Deep Brushing &amp; Vacuuming</h3>
            <p>Using specialized rotary brushes and high-powered vacuums, we scrub the interior of the duct from the dryer all the way to the exterior exhaust.</p>
          </li>
          <li class="demo-step">
            <h3>Final Verification</h3>
            <p>We clean the area around the machine, reconnect it using safe protocols, and measure the restored airflow to guarantee maximum efficiency.</p>
          </li>
        </ol>
        <div class="demo-progress" aria-hidden="true"><span></span></div>
      </div>
    </div>
  </section>

  '''

CLOSING = '''<section class="demo-next rd-closing" aria-labelledby="demo-next-title">
    <div class="container">
      <h2 id="demo-next-title">Ready for faster drying times?</h2>
      <div class="hero-actions">
        <a href="/booking/" class="btn btn--primary">Book Now</a>
        <a href="tel:+13472449382" class="rd-call" aria-label="Call us at 3 4 7. 2 4 4. 9 3 8 2.">Call 347-244-9382</a>
      </div>
    </div>
  </section>

'''

LAZY_REVIEWS = '''<script>
    /* Demo: analytics and the booking widget are left out. Only the reviews frame loads, when it comes near. */
    (function () {
      var f = document.getElementById('hcp-reviews-iframe');
      if (!f || !('IntersectionObserver' in window)) return;
      new IntersectionObserver(function (e, o) {
        if (e[0].isIntersecting) { f.src = f.getAttribute('data-src'); o.disconnect(); }
      }, { rootMargin: '600px' }).observe(f);
    })();
  </script>'''


def home_extras(html):
    html = html.replace('class="btn btn-outline" aria-label="Call us at 3 4 7. 2 4 4. 9 3 8 2.">Call 347-244-9382</a>',
                        'class="rd-call" aria-label="Call us at 3 4 7. 2 4 4. 9 3 8 2.">Call 347-244-9382</a>', 1)
    k = html.index('<section class="section ba-section')
    html = html[:k] + STORY + html[k:]
    html = html.replace('</main>', CLOSING + '</main>', 1)
    a = html.index('<script>\n    (function() {\n      var loaded = false;')
    b = html.index('</script>', a) + 9
    return html[:a] + LAZY_REVIEWS + html[b:]


# ---------------------------------------------------------------- links
def is_asset(path):
    clean = path.split('?')[0].split('#')[0]
    first = clean.strip('/').split('/')[0]
    return clean.lower().endswith(ASSET_EXT) or first in ASSET_DIRS


def links_in_demo(html):
    """Served from the repository: page links stay inside /demo/, site assets load from the root."""
    def fix(m):
        url = m.group(2)
        if url.startswith('/demo/') or is_asset(url):
            return m.group(0)
        return m.group(1) + '/demo' + url + '"'
    return re.sub(r'(\bhref=")(/[^"/][^"]*|/)"', fix, html)


def links_standalone(html, page_rel, used):
    """Self-contained copy: every root-absolute URL becomes relative to the page."""
    depth = page_rel.count('/')
    up = '../' * depth

    def fix(m):
        lead, url = m.group(1), m.group(2)
        path = url.split('?')[0].split('#')[0]
        frag = url[len(path):]
        if path.startswith('/demo/'):
            used.add(('own', path[len('/demo/'):]))
            return lead + up + path[len('/demo/'):] + frag
        if is_asset(path):
            used.add(('site', path.lstrip('/')))
            return lead + up + path.lstrip('/') + frag
        target = path.strip('/')
        if target.endswith('.html'):
            return lead + up + target + frag
        return lead + up + (target + '/' if target else '') + 'index.html' + frag

    html = re.sub(r'''((?:\b(?:href|src|poster|data-src|content)=|url\(|[,\s(=])["']?)(/(?!/)[A-Za-z0-9_\-./%]*(?:\?[^"' )]*)?(?:#[^"' )]*)?)(?=["' )>,])''',
                  lambda m: fix(m) if (m.group(1).rstrip('"\'').endswith(('href=', 'src=', 'poster=', 'data-src=')) or is_asset(m.group(2))) else m.group(0),
                  html)
    return html


def build_page(rel):
    with open(os.path.join(ROOT, rel), encoding='utf-8') as fh:
        html = fh.read()
    is_home = rel == 'index.html'
    html = strip_tracking(html)
    if is_home:
        html = home_extras(html)
    html = add_markers(html)
    html = hero_canvas(html)
    html = head_and_tail(html, is_home)
    return html


def main():
    standalone = None
    if '--standalone' in sys.argv:
        standalone = os.path.abspath(sys.argv[sys.argv.index('--standalone') + 1])
    rels = pages()
    used = set()
    for rel in rels:
        html = build_page(rel)
        if standalone:
            html = links_standalone(html, rel, used)
            html = html.replace('<body', '<script>window.__demoRoot="' + '../' * rel.count('/') + '";</script>\n<body', 1)
            out = os.path.join(standalone, rel)
        else:
            html = links_in_demo(html)
            out = os.path.join(DEMO, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        with open(out, 'w', encoding='utf-8') as fh:
            fh.write(html)

    if standalone:
        for name in OWN:
            used.add(('own', name))
        for name in ('styles.css', 'script.js', 'area-pages.css', 'article-pages.css', 'service-pages.css'):
            used.add(('site', name))
        # folders that scripts build paths from
        for folder in ('assets/img/before-after',):
            for name in sorted(os.listdir(os.path.join(ROOT, folder))):
                if name.endswith('.webp'):
                    used.add(('site', folder + '/' + name))
        copied = 0
        for kind, path in sorted(used):
            src = os.path.join(DEMO if kind == 'own' else ROOT, path)
            if not os.path.isfile(src):
                continue
            dst = os.path.join(standalone, path)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            if path == 'script.js':
                with open(src, encoding='utf-8') as fh:
                    js = fh.read()
                js = js.replace("'/assets/img/before-after/'", "(window.__demoRoot||'/')+'assets/img/before-after/'")
                with open(dst, 'w', encoding='utf-8') as fh:
                    fh.write(js)
            else:
                shutil.copyfile(src, dst)
            copied += 1
        print('standalone:', len(rels), 'pages,', copied, 'files ->', standalone)
    else:
        print('demo:', len(rels), 'pages written under', DEMO)


if __name__ == '__main__':
    main()
