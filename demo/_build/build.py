#!/usr/bin/env python3
"""
Design demo generator: "From dryer to daylight".

Reads the content of every live page in the repository and renders it
into a new design under /demo/. Nothing outside /demo/ is changed.

Run from anywhere:  python3 demo/_build/build.py
Needs: beautifulsoup4
"""
import glob
import html
import json
import math
import os
import re
from bs4 import BeautifulSoup, NavigableString

HERE = os.path.dirname(os.path.abspath(__file__))
DEMO = os.path.dirname(HERE)
REPO = os.path.dirname(DEMO)

PHONE = "347-244-9382"
TEL = "tel:+13472449382"
WA = "https://wa.me/13472449382"
EMAIL = "office@dryer-ventservices.com"
HCP_SRC = ("https://online-booking.housecallpro.com/script.js"
           "?token=d4344d0d864946b783322ca9c3694d2c&orgName=Dryer-Vent-Services")


def read(path):
    with open(os.path.join(REPO, path), encoding="utf-8") as f:
        return f.read()


def soup(path):
    return BeautifulSoup(read(path), "html.parser")


def esc(s):
    return html.escape(s or "", quote=True)


def text(el):
    return re.sub(r"\s+", " ", el.get_text(" ", strip=True)).strip() if el else ""


def tidy(s):
    s = re.sub(r"\s+", " ", s).strip()
    s = re.sub(r"\s+([,.;:!?])", r"\1", s)
    return s


# --------------------------------------------------------------------------
# Paths. Every link in the demo is relative, so it works from a file, from
# /demo/ on any host, or from a preview server.
# --------------------------------------------------------------------------
class Ctx:
    def __init__(self, route):
        # route: "" (home), "services/", "services/cleaning/", "404", "pages"
        self.route = route
        if route.endswith("/") or route == "":
            self.depth = route.count("/")
        else:
            self.depth = 0
        self.up = "../" * self.depth          # to /demo/
        self.root = self.up + "../"           # to repository root

    def link(self, href):
        """Map a site path (/services/) to the demo page."""
        if not href:
            return href
        if href.startswith(("http", "tel:", "mailto:", "#")):
            return href
        if not href.startswith("/"):
            return href
        path, _, frag = href.partition("#")
        frag = ("#" + frag) if frag else ""
        path = path.lstrip("/")
        if path == "":
            return self.up + "index.html" + frag
        if path.endswith(".html"):
            # old redirect addresses
            path = path[:-5] + "/"
        if not path.endswith("/"):
            # a file (image, pdf) in the repository
            return self.root + path + frag
        return self.up + path + "index.html" + frag

    def asset(self, path):
        return self.root + path.lstrip("/")

    def own(self, path):
        return self.up + path


def fix_fragment(el, ctx):
    """Clean an extracted fragment: relative links, no inline styles."""
    for t in el.find_all(True):
        for a in ("style", "onerror", "onclick", "data-token", "data-orgname", "width", "height"):
            if a in t.attrs and not (t.name == "img" and a in ("width", "height")):
                del t[a]
        if t.name == "a" and t.get("href"):
            t["href"] = ctx.link(t["href"])
        if t.name == "img" and t.get("src"):
            t["src"] = ctx.asset(t["src"]) if t["src"].startswith("/") else t["src"]
            t["loading"] = "lazy"
            t["decoding"] = "async"
    return el


def inner(el):
    return "".join(str(c) for c in el.contents) if el else ""


# --------------------------------------------------------------------------
# Icons (drawn for this design, 1.6 stroke, square caps)
# --------------------------------------------------------------------------
ICON = {
    "arrow": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10h13M11 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/></svg>',
    "arrow-l": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M17 10H4M9 5l-5 5 5 5" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square"/></svg>',
    "phone": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M5.5 2.5h3l1.2 4-2 1.3a9 9 0 0 0 4.5 4.5l1.3-2 4 1.2v3a2 2 0 0 1-2 2A14.5 14.5 0 0 1 3.5 4.5a2 2 0 0 1 2-2z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    "wa": '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.18.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.41-.08-.13-.27-.2-.57-.35M12.05 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88a9.83 9.83 0 0 1 9.88 9.89c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.69 1.45c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.16-3.48-8.41"/></svg>',
    "mail": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M2.5 4.5h15v11h-15zM2.5 5l7.5 6 7.5-6" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    "pin": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 18s-6-5.3-6-10a6 6 0 0 1 12 0c0 4.7-6 10-6 10z" fill="none" stroke="currentColor" stroke-width="1.5"/><circle cx="10" cy="8" r="2" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>',
    "check": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="square"/></svg>',
    "plus": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 4v12M4 10h12" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
}

# The mark: an exterior vent hood seen face-on, three louvres.
MARK = ('<svg class="mark" viewBox="0 0 40 40" aria-hidden="true">'
        '<circle cx="20" cy="20" r="18" fill="none" stroke="currentColor" stroke-width="2.4"/>'
        '<path d="M9 14h22M7.5 20h25M9 26h22" stroke="currentColor" stroke-width="2.4"/>'
        '<circle cx="20" cy="20" r="4.2" fill="var(--signal)"/></svg>')

NAV = [
    ("services", "/services/", "Services"),
    ("gallery", "/gallery/", "Gallery"),
    ("reviews", "/reviews/", "Reviews"),
    ("faq", "/faq/", "FAQ"),
    ("articles", "/articles/", "Articles"),
    ("areas", "/areas/", "Service areas"),
    ("about", "/about/", "About"),
    ("contact", "/contact/", "Contact"),
]

# --------------------------------------------------------------------------
# Shared pieces
# --------------------------------------------------------------------------

FONTS = ("https://fonts.googleapis.com/css2?"
         "family=Archivo:wdth,wght@62..125,300..900"
         "&family=IBM+Plex+Mono:wght@400;500"
         "&family=Source+Serif+4:ital,opsz,wght@0,8..60,400;0,8..60,600;1,8..60,400"
         "&display=swap")


def head(ctx, title, desc, body_class=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#111821">
<link rel="icon" href="{ctx.asset('favicon.ico')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{ctx.own('assets/site.css')}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
"""


def header(ctx, active=""):
    links = []
    for i, (key, href, label) in enumerate(NAV, 1):
        cur = ' aria-current="page"' if key == active else ""
        links.append(f'<li><a href="{ctx.link(href)}"{cur}><span class="n">{i:02d}</span>{label}</a></li>')
    links = "\n".join(links)
    return f"""<div class="util">
  <div class="wrap util-in">
    <p><span class="dot" aria-hidden="true"></span>Dryer vent specialists. Staten Island, serving NY &amp; NJ</p>
    <p class="util-r"><span class="hide-s">Sun–Thu open 24 hours</span><a href="{TEL}">{PHONE}</a></p>
  </div>
</div>
<header class="hdr" id="top">
  <div class="wrap hdr-in">
    <a class="brand" href="{ctx.link('/')}" aria-label="Dryer Vent Services, home">
      {MARK}
      <span class="brand-t"><b>Dryer Vent Services</b><small>Cleaning / Repairs / Installations</small></span>
    </a>
    <nav class="nav" id="nav" aria-label="Main">
      <ul>
{links}
      </ul>
      <div class="nav-foot">
        <a class="btn btn-signal" href="{ctx.link('/booking/')}">Book a visit {ICON['arrow']}</a>
        <a class="nav-call" href="{TEL}">{ICON['phone']} {PHONE}</a>
      </div>
    </nav>
    <a class="btn btn-signal hdr-book" href="{ctx.link('/booking/')}">Book a visit</a>
    <button class="burger" id="burger" type="button" aria-controls="nav" aria-expanded="false"><span class="sr">Menu</span><i></i><i></i></button>
  </div>
</header>
<main id="main">
"""


def footer(ctx, mobile_bar=True):
    bar = ""
    if mobile_bar:
        bar = f"""<div class="mbar" aria-label="Quick actions">
  <a class="mbar-book" href="{ctx.link('/booking/')}">Book a visit</a>
  <a href="{TEL}">{ICON['phone']}<span>Call</span></a>
  <a href="{WA}" target="_blank" rel="noopener">{ICON['wa']}<span>WhatsApp</span></a>
</div>"""
    return f"""</main>
<footer class="ftr">
  <div class="wrap">
    <div class="ftr-top">
      <p class="ftr-say">From the back of the dryer<br>to <em>daylight.</em></p>
      <div class="ftr-act">
        <a class="btn btn-ink" href="{ctx.link('/booking/')}">Book a visit {ICON['arrow']}</a>
        <a class="ftr-phone" href="{TEL}">{PHONE}</a>
      </div>
    </div>
    <div class="ftr-grid">
      <div>
        <h2 class="ftr-h">Services</h2>
        <ul>
          <li><a href="{ctx.link('/services/cleaning/')}">Vent cleaning</a></li>
          <li><a href="{ctx.link('/services/repairs/')}">Repairs &amp; rerouting</a></li>
          <li><a href="{ctx.link('/services/installations/')}">New installations</a></li>
          <li><a href="{ctx.link('/services/inspection/')}">Airflow inspection</a></li>
          <li><a href="{ctx.link('/services/bird-nest/')}">Bird nest removal</a></li>
          <li><a href="{ctx.link('/services/bird-guard/')}">Bird &amp; pest guards</a></li>
        </ul>
      </div>
      <div>
        <h2 class="ftr-h">The company</h2>
        <ul>
          <li><a href="{ctx.link('/about/')}">About</a></li>
          <li><a href="{ctx.link('/gallery/')}">Gallery</a></li>
          <li><a href="{ctx.link('/reviews/')}">Reviews</a></li>
          <li><a href="{ctx.link('/faq/')}">FAQ</a></li>
          <li><a href="{ctx.link('/articles/')}">Articles</a></li>
          <li><a href="{ctx.link('/areas/')}">Service areas</a></li>
        </ul>
      </div>
      <div>
        <h2 class="ftr-h">Hours</h2>
        <table class="hours">
          <tr><th>Sun–Thu</th><td>Open 24 hours</td></tr>
          <tr><th>Fri</th><td>12:00 AM – 3:00 PM</td></tr>
          <tr><th>Sat</th><td>9:30 PM – 12:00 AM</td></tr>
        </table>
      </div>
      <div>
        <h2 class="ftr-h">Reach us</h2>
        <ul class="ftr-contact">
          <li><a href="{TEL}">{ICON['phone']}{PHONE}</a></li>
          <li><a href="mailto:{EMAIL}">{ICON['mail']}{EMAIL}</a></li>
          <li><a href="{WA}" target="_blank" rel="noopener">{ICON['wa']}WhatsApp Business</a></li>
          <li><span>{ICON['pin']}Staten Island, New York</span></li>
        </ul>
      </div>
    </div>
    <div class="ftr-base">
      <span>&copy; 2026 Dryer Vent Services</span>
      <span>5.0 on Google, 101 reviews</span>
      <a href="https://pro.housecallpro.com/DryerVentServices/556059/terms" target="_blank" rel="noopener">Terms and conditions</a>
      <a href="{ctx.own('pages.html')}">Demo: all pages</a>
    </div>
  </div>
  <div class="ftr-word" aria-hidden="true">Dryer Vent Services</div>
</footer>
{bar}
<script src="{ctx.own('assets/site.js')}" defer></script>
</body>
</html>
"""


def crumbs(ctx, items):
    """items: list of (label, href or None)"""
    out = [f'<a href="{ctx.link("/")}">Home</a>']
    for label, href in items:
        if href:
            out.append(f'<a href="{ctx.link(href)}">{esc(label)}</a>')
        else:
            out.append(f'<span aria-current="page">{esc(label)}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<i>/</i>'.join(out) + "</nav>"


def em_title(h1_el):
    """Keep the <em> accent word of a title; drop other markup."""
    if h1_el is None:
        return ""
    parts = []
    for c in h1_el.descendants:
        if isinstance(c, NavigableString):
            if c.parent.name in ("em",) or (c.parent.name == "span" and "gradient-text" in (c.parent.get("class") or [])):
                parts.append(("em", str(c)))
            else:
                parts.append(("t", str(c)))
        elif c.name == "br":
            parts.append(("t", " "))
    out = ""
    for kind, s in parts:
        s = esc(re.sub(r"\s+", " ", s))
        out += f"<em>{s.strip()}</em>" if kind == "em" else s
    out = re.sub(r"\s+", " ", out).strip()
    out = out.replace("</em><em>", " ")
    out = re.sub(r"(\w)<em>", r"\1 <em>", out)
    return out


def btn_row(ctx, book_label="Book a visit", dark=True, wa=False):
    cls = "btn-signal"
    call_cls = "link-call on-dark" if dark else "link-call"
    w = f'<a class="{call_cls}" href="{WA}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp</a>' if wa else ""
    return (f'<div class="acts"><a class="btn {cls}" href="{ctx.link("/booking/")}">{esc(book_label)} {ICON["arrow"]}</a>'
            f'<a class="{call_cls}" href="{TEL}">{ICON["phone"]} {PHONE}</a>{w}</div>')


def sec_head(num, kicker, title, intro="", cls=""):
    intro = f'<p class="sh-intro">{intro}</p>' if intro else ""
    return (f'<header class="sh {cls}"><p class="sh-k"><span class="sh-n">{num}</span>{kicker}</p>'
            f'<h2>{title}</h2>{intro}</header>')


def closing(ctx, kicker, title, text_, label="Book a visit"):
    return f"""
<section class="close">
  <div class="wrap close-in">
    <div class="ticket">
      <div class="ticket-l">
        <p class="kick">{kicker}</p>
        <h2>{title}</h2>
        <p>{text_}</p>
      </div>
      <div class="ticket-r">
        <a class="btn btn-signal btn-lg" href="{ctx.link('/booking/')}">{esc(label)} {ICON['arrow']}</a>
        <a class="link-call" href="{TEL}">{ICON['phone']} or call {PHONE}</a>
        <p class="ticket-fine">No payment now. Flat-rate pricing, confirmed before the visit.</p>
      </div>
    </div>
  </div>
</section>
"""


def compare(ctx, shape="rect", label=True):
    """Before/after viewer. shape: 'port' (round) or 'rect'."""
    b = ctx.asset("assets/img/before-after/ba18-before.webp")
    a = ctx.asset("assets/img/before-after/ba18-after.webp")
    return f"""<figure class="cmp cmp-{shape}" data-base="{ctx.asset('assets/img/before-after/')}">
  <div class="cmp-stage" style="--split:50%">
    <img class="cmp-a" src="{a}" alt="The same dryer vent after cleaning, clear to the outside" width="800" height="1200">
    <div class="cmp-b"><img src="{b}" alt="A dryer vent packed with lint before cleaning" width="800" height="1200"></div>
    <span class="cmp-tag cmp-tag-b">Before</span><span class="cmp-tag cmp-tag-a">After</span>
    <input class="cmp-range" type="range" min="0" max="100" value="50" aria-label="Slide to compare before and after">
    <span class="cmp-line" aria-hidden="true"></span>
  </div>
  <figcaption class="cmp-bar">
    <button type="button" class="cmp-prev" aria-label="Previous job">{ICON['arrow-l']}</button>
    <span class="cmp-count"><b>01</b> / 18 jobs</span>
    <button type="button" class="cmp-next" aria-label="Next job">{ICON['arrow']}</button>
  </figcaption>
</figure>"""


def write(route, content):
    if route.endswith("/") or route == "":
        out = os.path.join(DEMO, route, "index.html")
    else:
        out = os.path.join(DEMO, route + ".html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(content)
    BUILT.append(route)


BUILT = []

# --------------------------------------------------------------------------
# Content extracted from the live pages
# --------------------------------------------------------------------------


def meta_of(path):
    s = soup(path)
    t = s.title.get_text(strip=True) if s.title else ""
    d = s.find("meta", attrs={"name": "description"})
    return t, (d.get("content") if d else "")


def load_services():
    s = soup("services/index.html")
    out = []
    for li in s.select(".svc-index li"):
        a = li.find("a")
        out.append({
            "href": a["href"],
            "slug": a["href"].strip("/").split("/")[-1],
            "title": text(li.select_one(".svc-title")),
            "desc": text(li.select_one(".svc-desc")),
            "img": li.find("img")["src"],
            "alt": li.find("img").get("alt", ""),
        })
    return out


def load_reviews():
    s = soup("booking/index.html")
    out = []
    for c in s.select(".review-card"):
        q = text(c.find("blockquote")).strip("“”\"")
        who = c.select_one(".reviewer")
        when = text(who.find("small")) if who else ""
        name = text(who).replace(when, "").strip() if who else ""
        out.append({"q": q, "name": name, "when": when})
    return out


def load_faq():
    s = soup("faq/index.html")
    out = []
    for it in s.select(".faq-page-list .faq-item"):
        q = text(it.select_one(".faq-q span"))
        body = it.select_one(".faq-body")
        out.append({"q": q, "body": body})
    return out


AREA_META = {
    # slug: (code, state, county line)
    "staten-island": ("SI", "NY", "Richmond County"),
    "brooklyn": ("BK", "NY", "Kings County"),
    "queens": ("QN", "NY", "Queens County"),
    "five-towns": ("5T", "NY", "Nassau County"),
    "monsey": ("MO", "NY", "Rockland County"),
    "upstate-ny": ("UP", "NY", "Sullivan County, summer"),
    "lakewood": ("LW", "NJ", "Ocean County"),
    "linden": ("LI", "NJ", "Union County"),
    "clifton": ("CL", "NJ", "Passaic County"),
    "edison": ("ED", "NJ", "Middlesex County"),
    "teaneck": ("TN", "NJ", "Bergen County"),
    "fair-lawn": ("FL", "NJ", "Bergen County"),
}


def load_areas():
    s = soup("areas/index.html")
    out = []
    for a in s.select(".area-card"):
        slug = a["href"].strip("/").split("/")[-1]
        code, st, county = AREA_META[slug]
        out.append({
            "href": a["href"], "slug": slug, "code": code, "state": st, "county": county,
            "title": text(a.select_one(".area-card-title")),
            "desc": text(a.select_one(".area-card-desc")),
            "img": a.find("img")["src"],
        })
    return out


def load_articles():
    s = soup("articles/index.html")
    out = []
    for c in s.main.select(".card.media"):
        a = c.find("a", href=lambda h: h and h.startswith("/articles/"))
        if not a:
            continue
        img = c.find("img")
        slug = a["href"].strip("/").split("/")[-1]
        src = read(f"articles/{slug}/index.html")
        dm = re.search(r'"datePublished":\s*"([\d-]+)"', src)
        out.append({
            "href": a["href"], "slug": slug,
            "title": text(c.find("h2")),
            "desc": text(c.find("p")),
            "img": img["src"] if img else "", "alt": img.get("alt", "") if img else "",
            "date": dm.group(1) if dm else "",
        })
    return out


def fmt_date(d):
    if not d:
        return ""
    y, m, dd = d.split("-")
    months = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
    return f"{months[int(m)-1]} {int(dd)}, {y}"


SERVICES = load_services()
REVIEWS = load_reviews()
FAQ = load_faq()
AREAS = load_areas()
ARTICLES = load_articles()
SLIDES = 18

exec(open(os.path.join(HERE, "pages.py"), encoding="utf-8").read())
