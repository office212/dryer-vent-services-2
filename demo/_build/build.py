#!/usr/bin/env python3
"""
Design demo generator, v2: "Clean the run" (interactive).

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
exec(open(os.path.join(HERE, "ui.py"), encoding="utf-8").read())
exec(open(os.path.join(HERE, "pages.py"), encoding="utf-8").read())
