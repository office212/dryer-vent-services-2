#!/usr/bin/env python3
"""Builds the design options. Every option is a whole copy of the site (57 pages and a 404 page) in its own design.

    python3 demo/options/build.py 07-kinetic      build one option into demo/options/dist/07-kinetic/
    python3 demo/options/build.py --all           build every option in themes/ and the chooser page
    python3 demo/options/build.py --assets        (re)build the shared photo folder dist/img/ and dist/shared/
    python3 demo/options/build.py --chooser       (re)build the chooser page dist/index.html
    python3 demo/options/build.py --fresh ...     read the live pages again instead of using the cached content

The live site is only ever READ (through demo/src/extract.py). Everything is written inside demo/options/dist/,
which is not committed: it can be rebuilt from themes/ at any time.
"""
import importlib.util
import json
import os
import re
import shutil
import sys
import time
import traceback

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
THEMES = os.path.join(HERE, 'themes')
DIST = os.path.join(HERE, 'dist')
CACHE = os.path.join(HERE, '.cache')
IMG = os.path.join(DIST, 'img')
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(os.path.dirname(HERE), 'src'))
import kit  # noqa: E402

IMG_EXT = ('.webp', '.jpg', '.jpeg', '.png')


def flat(src):
    """Live photo path -> its short name in dist/img/."""
    b = os.path.basename(src)
    stem = os.path.splitext(b)[0]
    if '/before-after/' in src:
        return stem + '.webp'
    if src.startswith('/services/images/'):
        return 'svc-' + stem.replace('service-', '') + '.webp'
    if src.startswith('/areas/images/'):
        return 'area-' + stem.replace('-dryer-vent-cleaning', '') + '.webp'
    m = re.match(r'Gallery-(\d+)$', stem)
    if m:
        return 'g-%02d.webp' % int(m.group(1))
    if stem == 'work-car':
        return 'van.webp'
    if src.startswith('/images/gallery/'):
        return 'art-' + stem + '.webp'
    return stem + '.webp'


def write_atomic(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = '%s.%d.tmp' % (path, os.getpid())
    with open(tmp, 'w', encoding='utf-8') as fh:
        fh.write(text)
    os.replace(tmp, path)


def raw_content(fresh=False):
    """The content of the live site, read-only. Cached, because the live pages do not change while we work."""
    path = os.path.join(CACHE, 'raw.json')
    if not fresh and os.path.exists(path):
        with open(path, encoding='utf-8') as fh:
            return json.load(fh)
    import extract
    d = extract.everything()
    write_atomic(path, json.dumps(d, ensure_ascii=False))
    return d


def live_images(d):
    found = set()

    def walk(v):
        if isinstance(v, dict):
            for x in v.values():
                walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str) and v.startswith('/') and v.lower().endswith(IMG_EXT):
            found.add(v)
    walk(d)
    for b in d['ba']:
        found.add(b + '-before.webp')
        found.add(b + '-after.webp')
    return sorted(found)


def build_assets(d, force=False):
    """Copies the real photos into dist/img/ under short names, lighter where that costs nothing visible."""
    from PIL import Image
    os.makedirs(IMG, exist_ok=True)
    sizes = {}

    def put(src_path, name, maxw, q=72):
        dst = os.path.join(IMG, name)
        if force or not os.path.exists(dst):
            im = Image.open(src_path)
            w, h = im.size
            small = os.path.getsize(src_path) < 115 * 1024
            if w <= maxw and small:
                shutil.copyfile(src_path, dst)
            else:
                if w > maxw:
                    im = im.resize((maxw, round(h * maxw / w)), Image.LANCZOS)
                tmp = dst + '.tmp'
                im.save(tmp, 'WEBP', quality=q, method=6)
                if w <= maxw and os.path.getsize(tmp) >= os.path.getsize(src_path):
                    os.remove(tmp)
                    shutil.copyfile(src_path, dst)
                else:
                    os.replace(tmp, dst)
        with Image.open(dst) as im2:
            sizes[name] = [im2.size[0], im2.size[1], round(os.path.getsize(dst) / 1024)]

    for src in live_images(d):
        p = os.path.join(ROOT, src.lstrip('/'))
        name = flat(src)
        if name == 'van.webp':
            put(p, 'van.webp', 1620, 76)
            put(p, 'van-900.webp', 900, 72)
        elif name.startswith('ba') or name.startswith('g-') or name.startswith('svc-'):
            put(p, name, 800, 70)
        else:
            put(p, name, 1200, 70)
    logo = os.path.join(ROOT, 'logo.webp')
    if force or not os.path.exists(os.path.join(IMG, 'logo.webp')):
        shutil.copyfile(logo, os.path.join(IMG, 'logo.webp'))
        lg = Image.open(logo).convert('RGBA')
        mark = lg.crop((8, 0, 300, 305))
        mark = mark.crop(mark.getbbox())
        mark.save(os.path.join(IMG, 'logo-mark.webp'), 'WEBP', quality=92, method=6)
        shutil.copyfile(os.path.join(ROOT, 'favicon.ico'), os.path.join(IMG, 'favicon.ico'))
    if force or not os.path.exists(os.path.join(IMG, 'favicon.png')):
        Image.open(os.path.join(ROOT, 'favicon.ico')).convert('RGBA').resize((64, 64), Image.LANCZOS).save(os.path.join(IMG, 'favicon.png'), 'PNG', optimize=True)
    for n in ('logo.webp', 'logo-mark.webp'):
        with Image.open(os.path.join(IMG, n)) as im2:
            sizes[n] = [im2.size[0], im2.size[1], round(os.path.getsize(os.path.join(IMG, n)) / 1024)]
    write_atomic(os.path.join(IMG, '_sizes.json'), json.dumps(sizes, indent=0, sort_keys=True))
    copy_shared()
    return sizes


def copy_shared():
    src, dst = os.path.join(HERE, 'shared'), os.path.join(DIST, 'shared')
    for base, _dirs, files in os.walk(src):
        for f in files:
            s = os.path.join(base, f)
            t = os.path.join(dst, os.path.relpath(s, src))
            os.makedirs(os.path.dirname(t), exist_ok=True)
            if not os.path.exists(t) or os.path.getmtime(t) < os.path.getmtime(s) or os.path.getsize(t) != os.path.getsize(s):
                shutil.copyfile(s, t)


def content(fresh=False, force_assets=False):
    """Content with every photo reference turned into its short name, and real widths and heights filled in."""
    d = raw_content(fresh)
    sz = os.path.join(IMG, '_sizes.json')
    if force_assets or not os.path.exists(sz):
        build_assets(d, force_assets)
    with open(sz, encoding='utf-8') as fh:
        sizes = json.load(fh)

    def walk(v):
        if isinstance(v, dict):
            for k in list(v.keys()):
                x = v[k]
                if isinstance(x, str) and x.startswith('/') and x.lower().endswith(IMG_EXT):
                    v[k] = flat(x)
                else:
                    walk(x)
            if 'src' in v and v['src'] in sizes:
                v['w'], v['h'] = sizes[v['src']][0], sizes[v['src']][1]
        elif isinstance(v, list):
            for x in v:
                walk(x)
    walk(d)
    d['ba'] = [os.path.basename(b) for b in d['ba']]          # ['ba01', ... 'ba18']: add '-before.webp' / '-after.webp'
    d['ba_alt'] = d['home']['ba_first']
    kit.Ctx.sizes = {k: (v[0], v[1]) for k, v in sizes.items()}
    return d


def page_list(d):
    """(path, kind, function name, item, meta, h1) for every page of the site."""
    out = [('', 'home', 'page_home', None, d['home']),
           ('services/', 'services', 'page_services', None, d['services_index']),
           ('areas/', 'areas', 'page_areas', None, d['areas_index']),
           ('articles/', 'articles', 'page_articles', None, d['articles_index']),
           ('about/', 'about', 'page_about', None, d['about']),
           ('faq/', 'faq', 'page_faq', None, d['faq']),
           ('gallery/', 'gallery', 'page_gallery', None, d['gallery']),
           ('reviews/', 'reviews', 'page_reviews', None, d['reviews']),
           ('booking/', 'booking', 'page_booking', None, d['booking']),
           ('contact/', 'contact', 'page_contact', None, d['contact']),
           ('thanks/', 'thanks', 'page_thanks', None, d['thanks'])]
    out += [('services/%s/' % s['slug'], 'service', 'page_service', s, s) for s in d['services']]
    out += [('areas/%s/' % a['slug'], 'area', 'page_area', a, a) for a in d['areas']]
    out += [('articles/%s/' % a['slug'], 'article', 'page_article', a, a) for a in d['articles']]
    return out


SKIP_KEYS = {'meta', 'src', 'href', 'img', 'iframe', 'photo', 'slug', 'wa', 'w', 'h', 'related'}


def squash(t):
    import html as _h
    return re.sub(r'\s+', '', _h.unescape(re.sub(r'<[^>]+>', '', t or ''))).lower()


def record_strings(src):
    """Every piece of prose in a page's content record."""
    out = []

    def walk(v):
        if isinstance(v, dict):
            for k, x in v.items():
                if k not in SKIP_KEYS:
                    walk(x)
        elif isinstance(v, list):
            for x in v:
                walk(x)
        elif isinstance(v, str):
            t = re.sub(r'<[^>]+>', '', v).strip()
            if len(t) >= 12 and not t.startswith(('http', '/')) and not t.lower().endswith(('.webp', '.jpg', '.png')):
                out.append(v)
    walk(src)
    return out


_base_text = {}


def base_text(d, file_rel, fn_name, path, kind, item):
    """The text of this page as the plain scaffold shows it: the yardstick for 'no content was dropped'."""
    if not _base_text.get('theme'):
        _base_text['theme'] = load_theme('_base')
    if file_rel not in _base_text:
        ctx = kit.Ctx(path, kind)
        fn = getattr(_base_text['theme'], fn_name)
        _base_text[file_rel] = squash(fn(ctx, d, item) if item is not None else fn(ctx, d))
    return _base_text[file_rel]


def load_theme(slug):
    path = os.path.join(THEMES, slug, 'theme.py')
    if not os.path.exists(path):
        sys.exit('no theme at %s' % path)
    spec = importlib.util.spec_from_file_location('theme_' + re.sub(r'\W', '_', slug), path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def check_page(file_rel, text, meta, out_dir, problems):
    """Cheap checks that need no browser. qa.js does the real ones."""
    t = re.search(r'<title>(.*?)</title>', text, re.S)
    import html as _h
    if not t or _h.unescape(t.group(1).strip()) != meta['title']:
        problems.append('%s: <title> must be exactly the live title "%s"' % (file_rel, meta['title']))
    n = len(re.findall(r'<h1[\s>]', text))
    if n != 1:
        problems.append('%s: %d <h1> elements (need exactly one)' % (file_rel, n))
    if 'noindex' not in text:
        problems.append('%s: no robots noindex meta' % file_rel)
    if 'shared/guard.js' not in text:
        problems.append('%s: ../shared/guard.js is not included' % file_rel)
    base = os.path.dirname(os.path.join(out_dir, file_rel))
    for attr, val in re.findall(r'\b(href|src)="([^"]+)"', re.sub(r'<script[\s\S]*?</script>', '', text)):
        if re.match(r'^(https?:|mailto:|tel:|#|data:|javascript:)', val):
            continue
        target = os.path.normpath(os.path.join(base, val.split('#')[0].split('?')[0]))
        if not target.startswith(DIST):
            problems.append('%s: %s="%s" points outside the demo' % (file_rel, attr, val))
        elif not os.path.isfile(target):
            problems.append('%s: broken %s="%s"' % (file_rel, attr, val))


# Pages with fields to fill in keep what a visitor typed when the hosted demo is republished while they have it open.
# This is the hosting service's own snippet, used as given; it does nothing anywhere else.
HOT = r"""<script type="module">const h=self.claude?.hot,$=i=>document.getElementById(i),v=e=>/checkbox|radio/.test(e.type)?e.checked:e.value,was={},t={},L=new Promise(r=>addEventListener('DOMContentLoaded',r)).then(()=>document.querySelectorAll('input,textarea,select').forEach(e=>{if(/^[cr]|-o/.test(e.type)||!/[^a-z](file|select-m.*|pass(wd|words?|code|phrase|port)?|pwd|[a-z]*(secret|token)|(api|private)[\W_]*keys?|cc(n.*)?|(credit|debit)?card(n.*)?|cv[vc]|security[\W_]*(code|num.*)|ssn|iban|pin(code)?|t?otp|(account|routing)[\W_]*n(um(ber)?|o)|one-time)[^a-z]/i.test(['',e.type,e.id,e.name,e.autocomplete,e.ariaLabel,e.placeholder,e.labels?.[0]?.textContent,''].join().replace(/[A-Z]+/g,c=>' '+c)))was[e.id]=v(e)}));let n=0;for(const x of['keydown','pointerdown'])addEventListener(x,e=>e.isTrusted&&(n=0),true);addEventListener('input',e=>{t[e.target.id]=1;h?.snapshot(()=>({_:Object.keys(t).filter(i=>i in was&&$(i)).map(i=>[i,was[i],v($(i))]),n:n+1}))},true);h?.ready(async d=>{await L;if((n=d.n|0)<9)d._?.forEach(([i,a,b])=>{const e=$(i),c=e&&v(e);if(e&&was[i]===a&&c!==b)if(b===!!b)e.click();else if(e.value=b,e.value!==b)e.value=c;else for(const x of['input','change'])e.dispatchEvent(new Event(x,{bubbles:true}))})})</script>"""


def keep_typed(text):
    """Add the snippet to a page that has a form with fields, once, right before </body>."""
    if '<form' not in text or 'claude?.hot' in text or '</body>' not in text:
        return text
    i = text.rindex('</body>')
    return text[:i] + HOT + '\n' + text[i:]


def build_theme(slug, d):
    t0 = time.time()
    T = load_theme(slug)
    out_dir = os.path.join(DIST, slug)
    if not os.path.realpath(out_dir).startswith(os.path.realpath(DIST) + os.sep):
        sys.exit('refusing to write outside dist/')
    plist = page_list(d)
    kit.Ctx.known = set(p[0] for p in plist)
    made, expect = [], []
    for path, kind, fn_name, item, src in plist + [('', 'notfound', 'page_404', None, d['notfound'])]:
        fn = getattr(T, fn_name, None)
        if fn is None:
            sys.exit('theme %s has no %s()' % (slug, fn_name))
        ctx = kit.Ctx(path, kind)
        try:
            text = fn(ctx, d, item) if item is not None else fn(ctx, d)
        except Exception:
            print('ERROR while building "%s" (%s) in theme %s:' % (path or ('404' if kind == 'notfound' else 'home'), fn_name, slug))
            traceback.print_exc()
            sys.exit(1)
        file_rel = '404.html' if kind == 'notfound' else path + 'index.html'
        text = keep_typed(text)
        made.append((file_rel, text, src['meta']))
        bt = base_text(d, file_rel, fn_name, path, kind, item)
        import html as _h
        must = [re.sub(r'\s+', ' ', _h.unescape(re.sub(r'<[^>]+>', '', x))).strip() for x in record_strings(src) if squash(x) in bt]
        expect.append({'file': file_rel, 'path': path, 'kind': kind, 'title': src['meta']['title'], 'description': src['meta']['description'], 'h1': src['h1'], 'must': must})
    # theme files first, so that links to them resolve
    for f in os.listdir(os.path.join(THEMES, slug)):
        s = os.path.join(THEMES, slug, f)
        if os.path.isfile(s) and not f.endswith(('.py', '.pyc', '.md', '.json')) and not f.startswith('.'):
            os.makedirs(out_dir, exist_ok=True)
            shutil.copyfile(s, os.path.join(out_dir, f))
    for file_rel, text, _m in made:
        write_atomic(os.path.join(out_dir, file_rel), text)
    write_atomic(os.path.join(out_dir, '_pages.json'), json.dumps(expect, ensure_ascii=False, indent=0))
    copy_shared()
    problems = []
    for file_rel, text, meta in made:
        check_page(file_rel, text, meta, out_dir, problems)
    size = sum(len(t.encode('utf-8')) for _f, t, _m in made)
    print('built %d pages for %s in %.1fs (%d KB of HTML) -> %s' % (len(made), slug, time.time() - t0, size // 1024, out_dir))
    if problems:
        print('BUILD PROBLEMS (%d):' % len(problems))
        for p in problems[:40]:
            print('  - ' + p)
    return not problems


def build_chooser():
    src = os.path.join(HERE, 'chooser')
    if not os.path.isdir(src):
        return
    themes = []
    for slug in sorted(os.listdir(THEMES)):
        mp = os.path.join(THEMES, slug, 'meta.json')
        if slug.startswith('_') or not os.path.exists(mp) or not os.path.exists(os.path.join(DIST, slug, 'index.html')):
            continue
        with open(mp, encoding='utf-8') as fh:
            m = json.load(fh)
        m['slug'] = slug
        themes.append(m)
    with open(os.path.join(src, 'index.html'), encoding='utf-8') as fh:
        page = fh.read()
    page = page.replace('/*__THEMES__*/[]', json.dumps(themes, ensure_ascii=False))
    write_atomic(os.path.join(DIST, 'index.html'), page)
    for f in os.listdir(src):
        if f != 'index.html' and os.path.isfile(os.path.join(src, f)):
            shutil.copyfile(os.path.join(src, f), os.path.join(DIST, f))
    print('built the chooser with %d options -> %s' % (len(themes), os.path.join(DIST, 'index.html')))


def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    flags = set(a for a in sys.argv[1:] if a.startswith('--'))
    if not args and not flags:
        print(__doc__)
        return
    d = content(fresh='--fresh' in flags, force_assets='--assets' in flags)
    if '--assets' in flags:
        print('photos in %s: %d files' % (IMG, len([f for f in os.listdir(IMG) if f.endswith('.webp')])))
    slugs = args
    if '--all' in flags:
        slugs = sorted(s for s in os.listdir(THEMES) if os.path.exists(os.path.join(THEMES, s, 'theme.py')))
    ok = True
    for slug in slugs:
        ok = build_theme(slug.strip('/').split('/')[-1], d) and ok
    if '--all' in flags or '--chooser' in flags:
        build_chooser()
    sys.exit(0 if ok else 3)


if __name__ == '__main__':
    main()
