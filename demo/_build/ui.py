# Shared layout and interactive components, v2 "Clean the run".
# Executed by build.py (shares its globals).

ICON = {
    "arrow": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 10h13M11 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "arrow-l": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M17 10H4M9 5l-5 5 5 5" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "phone": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M5.5 2.5h3l1.2 4-2 1.3a9 9 0 0 0 4.5 4.5l1.3-2 4 1.2v3a2 2 0 0 1-2 2A14.5 14.5 0 0 1 3.5 4.5a2 2 0 0 1 2-2z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
    "wa": '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="M17.47 14.38c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.16-.17.2-.35.22-.64.07-.3-.15-1.26-.46-2.39-1.47-.88-.79-1.48-1.76-1.65-2.06-.17-.3-.02-.46.13-.6.13-.14.3-.35.45-.52.15-.18.2-.3.3-.5.1-.2.05-.37-.03-.52-.07-.15-.67-1.61-.92-2.2-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.07-.79.37-.27.3-1.04 1.02-1.04 2.48s1.07 2.88 1.21 3.07c.15.2 2.1 3.2 5.08 4.49.71.31 1.26.49 1.7.63.71.22 1.36.19 1.87.12.57-.09 1.76-.72 2-1.41.25-.7.25-1.29.18-1.41-.08-.13-.27-.2-.57-.35M12.05 21.8h-.01a9.87 9.87 0 0 1-5.03-1.38l-.36-.21-3.74.98 1-3.65-.24-.37a9.86 9.86 0 0 1-1.51-5.26c0-5.45 4.44-9.88 9.89-9.88a9.83 9.83 0 0 1 9.88 9.89c0 5.45-4.44 9.88-9.88 9.88m8.41-18.3A11.82 11.82 0 0 0 12.05 0C5.5 0 .16 5.34.16 11.89c0 2.1.55 4.14 1.59 5.95L.06 24l6.3-1.65a11.88 11.88 0 0 0 5.69 1.45c6.55 0 11.89-5.34 11.89-11.89 0-3.18-1.24-6.16-3.48-8.41"/></svg>',
    "mail": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M2.5 4.5h15v11h-15zM2.5 5l7.5 6 7.5-6" fill="none" stroke="currentColor" stroke-width="1.6"/></svg>',
    "check": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M4 10.5l4 4 8-9" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    "plus": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><path d="M10 4v12M4 10h12" fill="none" stroke="currentColor" stroke-width="1.8"/></svg>',
    "search": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.7"/><path d="M13 13l4.5 4.5" stroke="currentColor" stroke-width="1.7"/></svg>',
    "brush": '<svg class="i" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="7" fill="none" stroke="currentColor" stroke-width="1.6" stroke-dasharray="2 2.4"/><circle cx="10" cy="10" r="2.2" fill="currentColor"/></svg>',
}

MARK = ('<svg class="mark" viewBox="0 0 40 40" aria-hidden="true">'
        '<circle cx="20" cy="20" r="17" fill="none" stroke="currentColor" stroke-width="3"/>'
        '<circle cx="20" cy="20" r="10.5" fill="none" stroke="currentColor" stroke-width="2" opacity=".45"/>'
        '<circle cx="20" cy="20" r="5" fill="var(--hot)"/></svg>')

NAV = [
    ("services", "/services/", "Services"),
    ("gallery", "/gallery/", "Gallery"),
    ("reviews", "/reviews/", "Reviews"),
    ("faq", "/faq/", "FAQ"),
    ("articles", "/articles/", "Articles"),
    ("areas", "/areas/", "Areas"),
    ("about", "/about/", "About"),
    ("contact", "/contact/", "Contact"),
]

FONTS = ("https://fonts.googleapis.com/css2?"
         "family=Anybody:wdth,wght@50..150,300..900"
         "&family=Geist:wght@400;500;600;700"
         "&family=Geist+Mono:wght@400;500"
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
<meta name="theme-color" content="#0e1012">
<link rel="icon" href="{ctx.asset('favicon.ico')}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="{FONTS}">
<link rel="stylesheet" href="{ctx.own('assets/site.css')}">
<script>document.documentElement.classList.add('js')</script>
</head>
<body class="{body_class}" data-root="{ctx.up}" data-repo="{ctx.root}">
<a class="skip" href="#main">Skip to content</a>
"""


def header(ctx, active="", dark=True):
    links = "\n".join(
        f'<li><a href="{ctx.link(h)}"{" aria-current=\"page\"" if k == active else ""}>{l}</a></li>'
        for k, h, l in NAV)
    return f"""<header class="hdr{' hdr-dark' if dark else ''}" id="top">
  <div class="hdr-in">
    <a class="brand" href="{ctx.link('/')}" aria-label="Dryer Vent Services, home">{MARK}<span>Dryer Vent<br>Services</span></a>
    <nav class="nav" id="nav" aria-label="Main">
      <ul>
{links}
      </ul>
      <div class="nav-x">
        <a class="pill pill-hot" href="{ctx.link('/booking/')}">Book a visit {ICON['arrow']}</a>
        <a class="nav-tel" href="{TEL}">{ICON['phone']} {PHONE}</a>
        <p class="nav-hours">Sun–Thu open 24 hours · Fri until 3 PM · Sat from 9:30 PM</p>
      </div>
    </nav>
    <a class="hdr-tel" href="{TEL}" aria-label="Call {PHONE}">{ICON['phone']}<span>{PHONE}</span></a>
    <a class="pill pill-hot hdr-book" href="{ctx.link('/booking/')}">Book</a>
    <button class="burger" id="burger" type="button" aria-controls="nav" aria-expanded="false"><span class="sr">Menu</span><i></i><i></i></button>
  </div>
  <div class="flow" aria-hidden="true"><i></i></div>
</header>
<main id="main">
"""


def footer(ctx, mobile_bar=True):
    bar = ""
    if mobile_bar:
        bar = f"""<nav class="mbar" aria-label="Quick actions">
  <a class="mbar-book" href="{ctx.link('/booking/')}">Book a visit</a>
  <a href="{TEL}" aria-label="Call">{ICON['phone']}</a>
  <a href="{WA}" target="_blank" rel="noopener" aria-label="WhatsApp">{ICON['wa']}</a>
</nav>"""
    svc = "".join(f'<li><a href="{ctx.link(s["href"])}">{esc(s["title"])}</a></li>' for s in SERVICES)
    return f"""</main>
<footer class="ftr">
  <div class="ftr-cta">
    <div class="wrap ftr-cta-in">
      <p class="ftr-big">Breathe <em>out.</em></p>
      <div class="ftr-cta-r">
        <p>Book online in a minute. We call you to set the time and confirm the flat price.</p>
        <div class="acts"><a class="pill pill-hot pill-lg" href="{ctx.link('/booking/')}">Book a visit {ICON['arrow']}</a><a class="pill pill-ghost pill-lg" href="{TEL}">{ICON['phone']} {PHONE}</a></div>
      </div>
    </div>
  </div>
  <div class="wrap ftr-grid">
    <div class="ftr-brand">
      <a class="brand" href="{ctx.link('/')}">{MARK}<span>Dryer Vent<br>Services</span></a>
      <p>Dryer vent cleaning, repairs and installations. Owner-operated, based in Staten Island, serving New York and New Jersey since 2020.</p>
    </div>
    <div><h2>Services</h2><ul>{svc}</ul></div>
    <div><h2>Company</h2><ul>
      <li><a href="{ctx.link('/about/')}">About</a></li><li><a href="{ctx.link('/gallery/')}">Gallery</a></li>
      <li><a href="{ctx.link('/reviews/')}">Reviews</a></li><li><a href="{ctx.link('/faq/')}">FAQ</a></li>
      <li><a href="{ctx.link('/articles/')}">Articles</a></li><li><a href="{ctx.link('/areas/')}">Service areas</a></li>
      <li><a href="{ctx.link('/contact/')}">Contact</a></li></ul></div>
    <div><h2>Reach us</h2><ul>
      <li><a href="{TEL}">{PHONE}</a></li>
      <li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
      <li><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></li></ul>
      <h2 class="mt">Hours</h2>
      <p class="hours">Sun–Thu: open 24 hours<br>Fri: 12:00 AM – 3:00 PM<br>Sat: 9:30 PM – 12:00 AM</p>
    </div>
  </div>
  <div class="wrap ftr-base">
    <span>© 2026 Dryer Vent Services</span>
    <span>★ 5.0 on Google · 101 reviews</span>
    <a href="https://pro.housecallpro.com/DryerVentServices/556059/terms" target="_blank" rel="noopener">Terms and conditions</a>
    <a href="{ctx.own('pages.html')}">Design demo · all pages</a>
  </div>
</footer>
{bar}
<script src="{ctx.own('assets/site.js')}" defer></script>
</body>
</html>
"""


def crumbs(ctx, items):
    out = [f'<a href="{ctx.link("/")}">Home</a>']
    for label, href in items:
        out.append(f'<a href="{ctx.link(href)}">{esc(label)}</a>' if href
                   else f'<span aria-current="page">{esc(label)}</span>')
    return '<nav class="crumbs" aria-label="Breadcrumb">' + '<i>›</i>'.join(out) + "</nav>"


def em_title(h1_el):
    if h1_el is None:
        return ""
    parts = []
    for c in h1_el.descendants:
        if isinstance(c, NavigableString):
            hot = c.parent.name == "em" or (c.parent.name == "span" and "gradient-text" in (c.parent.get("class") or []))
            parts.append(("em" if hot else "t", str(c)))
        elif c.name == "br":
            parts.append(("t", " "))
    out = ""
    for kind, s in parts:
        s = esc(re.sub(r"\s+", " ", s))
        out += f"<em>{s.strip()}</em>" if kind == "em" else s
    out = re.sub(r"\s+", " ", out).strip().replace("</em><em>", " ")
    return re.sub(r"(\w)<em>", r"\1 <em>", out)


def acts(ctx, label="Book a visit", dark=True):
    g = "pill-ghost" if dark else "pill-line"
    return (f'<div class="acts"><a class="pill pill-hot pill-lg" href="{ctx.link("/booking/")}">{esc(label)} {ICON["arrow"]}</a>'
            f'<a class="pill {g} pill-lg" href="{TEL}">{ICON["phone"]} {PHONE}</a></div>')


def head2(kicker, title, intro="", cls=""):
    intro = f'<p class="h2-intro">{intro}</p>' if intro else ""
    k = f'<p class="tag">{kicker}</p>' if kicker else ""
    return f'<header class="h2 {cls}">{k}<h2>{title}</h2>{intro}</header>'


def hero(ctx, kicker, title, lede, crumbs_items, extra="", media="", cls=""):
    m = f'<div class="hero-media">{media}</div>' if media else ""
    return f"""
<section class="hero {cls}{' hero-m' if media else ''}">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(ctx, crumbs_items)}
      <p class="tag tag-d">{kicker}</p>
      <h1>{title}</h1>
      <p class="lede">{lede}</p>
      {extra}
    </div>
    {m}
  </div>
  <div class="hero-cap" aria-hidden="true"></div>
</section>"""


def cta_band(ctx, title, text_, label="Book a visit"):
    return f"""
<section class="band-cta">
  <div class="wrap band-cta-in">
    <h2>{title}</h2>
    <div><p>{text_}</p>{acts(ctx, label, dark=True)}</div>
  </div>
</section>"""


# ---------------- Interactive pieces ----------------

def tunnel(ctx, mode="home"):
    """The scrub-to-clean duct. mode: home | game"""
    return f"""<div class="tun" data-mode="{mode}">
  <div class="tun-stage">
    <canvas class="tun-c" aria-label="A dryer vent seen from the inside, packed with lint. Drag across it to clean it." role="img"></canvas>
    <div class="tun-hint"><span>{ICON['brush']}</span>Drag to clean</div>
    <div class="tun-done" hidden>
      <p class="tun-done-k">Clear run</p>
      <p class="tun-done-t">{'That is the feeling.' if mode == 'home' else 'Unclogged. Air is moving again.'}</p>
      <a class="pill pill-hot" href="{ctx.link('/booking/') if mode == 'home' else ctx.link('/')}">{'Book the real thing' if mode == 'home' else 'Back to home'} {ICON['arrow']}</a>
    </div>
  </div>
  <div class="tun-panel">
    <div class="gauge" aria-live="polite">
      <span class="gauge-l">Airflow</span>
      <span class="gauge-v"><b class="tun-pct">12</b>%</span>
      <span class="gauge-bar"><i class="tun-bar"></i></span>
    </div>
    <button type="button" class="pill pill-ghost tun-auto">{ICON['brush']} Auto-clean</button>
    <button type="button" class="tun-reset" hidden>Clog it again</button>
  </div>
</div>"""


def compare(ctx, cls=""):
    b = ctx.asset("assets/img/before-after/ba18-before.webp")
    a = ctx.asset("assets/img/before-after/ba18-after.webp")
    thumbs = "".join(
        f'<button type="button" class="cmp-t" data-i="{i}" aria-label="Job {i+1}"><img src="{ctx.asset(f"assets/img/before-after/ba{n:02d}-before.webp")}" alt="" loading="lazy" width="80" height="120"></button>'
        for i, n in enumerate([18] + list(range(2, 18)) + [1]))
    return f"""<figure class="cmp {cls}" data-base="{ctx.asset('assets/img/before-after/')}">
  <div class="cmp-stage" style="--split:50%">
    <img class="cmp-a" src="{a}" alt="The same dryer vent after cleaning, clear to the outside" width="800" height="1200">
    <div class="cmp-b"><img src="{b}" alt="A dryer vent packed with lint before cleaning" width="800" height="1200"></div>
    <span class="cmp-tag cmp-tag-b">Before</span><span class="cmp-tag cmp-tag-a">After</span>
    <input class="cmp-range" type="range" min="0" max="100" value="50" aria-label="Slide to compare before and after">
    <span class="cmp-line" aria-hidden="true"></span>
  </div>
  <figcaption class="cmp-bar">
    <button type="button" class="cmp-prev rbtn" aria-label="Previous job">{ICON['arrow-l']}</button>
    <span class="cmp-count">Job <b>1</b> of 18</span>
    <button type="button" class="cmp-next rbtn" aria-label="Next job">{ICON['arrow']}</button>
  </figcaption>
  <div class="cmp-thumbs">{thumbs}</div>
</figure>"""


SYMPTOMS = [
    ("cycle", "Clothes need more than one cycle to dry", 2, "cleaning"),
    ("hot", "The laundry room gets hot or humid", 2, "cleaning"),
    ("smell", "A burning or hot smell when it runs", 4, "cleaning"),
    ("year", "Over a year since the last cleaning", 1, "cleaning"),
    ("flap", "The outside flap barely opens", 2, "cleaning"),
    ("lint", "Lint collects around the outside vent", 2, "cleaning"),
    ("birds", "Chirping or scratching in the wall", 3, "bird-nest"),
    ("hose", "The hose behind the dryer is crushed or loose", 3, "repairs"),
]


def checker(ctx):
    chips = "".join(
        f'<label class="chip"><input type="checkbox" value="{k}" data-w="{w}" data-s="{s}"><span>{esc(t)}</span></label>'
        for k, t, w, s in SYMPTOMS)
    links = {s["slug"]: ctx.link(s["href"]) for s in SERVICES}
    return f"""<div class="chk" data-links='{json.dumps(links)}' data-burn="{ctx.link('/articles/burning-smell/')}">
  <div class="chk-l">
    <p class="chk-q">What is your dryer doing? Tap everything that sounds familiar.</p>
    <div class="chips">{chips}</div>
  </div>
  <div class="chk-r" aria-live="polite">
    <div class="meter"><svg viewBox="0 0 200 110" aria-hidden="true"><path d="M20 100a80 80 0 0 1 160 0" class="meter-bg"/><path d="M20 100a80 80 0 0 1 160 0" class="meter-fg" pathLength="100"/></svg><span class="meter-n">—</span></div>
    <p class="chk-v">Nothing picked yet</p>
    <p class="chk-t">Pick a symptom or two, and we'll tell you what we would check first.</p>
    <a class="pill pill-hot chk-go" href="{ctx.link('/booking/')}" hidden>Book a visit {ICON['arrow']}</a>
    <a class="chk-more" href="#" hidden></a>
  </div>
</div>"""


def run_builder(ctx):
    return f"""<div class="rb">
  <div class="rb-ctl">
    <fieldset><legend>Where is your dryer?</legend>
      <label class="seg"><input type="radio" name="rbf" value="0" checked><span>Basement</span></label>
      <label class="seg"><input type="radio" name="rbf" value="1"><span>1st floor</span></label>
      <label class="seg"><input type="radio" name="rbf" value="2"><span>2nd floor</span></label>
      <label class="seg"><input type="radio" name="rbf" value="3"><span>3rd floor</span></label>
    </fieldset>
    <fieldset><legend>Where does the vent leave the house?</legend>
      <label class="seg"><input type="radio" name="rbe" value="wall" checked><span>Side wall</span></label>
      <label class="seg"><input type="radio" name="rbe" value="roof"><span>Roof</span></label>
    </fieldset>
    <div class="rb-out" aria-live="polite">
      <p class="rb-price">Your price is set by <b class="rb-f">the basement</b> and <b class="rb-e">a wall exit</b>.</p>
      <ul class="rb-free">
        <li>{ICON['check']}Long run? Same price.</li>
        <li>{ICON['check']}Heavily clogged? Same price.</li>
        <li>{ICON['check']}Bird nest inside? Same price.</li>
      </ul>
      <p class="rb-note">Repairs and parts are quoted on site and only done with your OK.</p>
    </div>
  </div>
  <div class="rb-pic"><svg class="rb-svg" viewBox="0 0 400 420" role="img" aria-label="Cross-section of a house showing the dryer and the vent run to the outside">
    <defs><pattern id="rbg" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8L8 0" stroke="currentColor" stroke-width=".6" opacity=".25"/></pattern></defs>
    <path class="rb-house" d="M60 150 L200 40 L340 150 V380 H60 Z"/>
    <rect x="20" y="380" width="360" height="30" class="rb-ground"/>
    <path d="M60 230H340M60 305H340M60 150H340" class="rb-floor"/>
    <path class="rb-run-bg" d=""/>
    <path class="rb-run" d=""/>
    <g class="rb-dryer"><rect x="-17" y="-34" width="34" height="34" rx="3"/><circle cx="0" cy="-15" r="9"/></g>
    <g class="rb-hood"><rect x="-7" y="-9" width="14" height="18" rx="2"/></g>
    <text x="72" y="322" class="rb-lab">Basement</text><text x="72" y="247" class="rb-lab">1st floor</text><text x="72" y="167" class="rb-lab">2nd floor</text><text x="168" y="104" class="rb-lab">3rd floor</text>
  </svg></div>
</div>"""


# Services anatomy: hotspots on a side-view drawing of a laundry wall.
ANATOMY = [
    # slug, x, y, label
    ("cleaning", 220, 150, "The whole run"),
    ("repairs", 120, 236, "Transition hose"),
    ("installations", 262, 90, "Wall duct"),
    ("inspection", 70, 150, "Airflow"),
    ("bird-nest", 382, 120, "Inside the hood"),
    ("bird-guard", 420, 170, "Exterior guard"),
]


def anatomy(ctx):
    dots = "".join(
        f'<button type="button" class="an-dot" data-s="{s}" style="left:{x/480*100:.2f}%;top:{y/300*100:.2f}%"><span>{i}</span><em>{esc(l)}</em></button>'
        for i, (s, x, y, l) in enumerate(ANATOMY, 1))
    cards = "".join(
        f'<a class="an-card" data-s="{s["slug"]}" href="{ctx.link(s["href"])}"><span class="an-n">{i}</span><b>{esc(s["title"])}</b><span>{esc(s["desc"])}</span></a>'
        for i, s in enumerate(sorted(SERVICES, key=lambda x: [a[0] for a in ANATOMY].index(x["slug"])), 1))
    return f"""<div class="an">
  <div class="an-pic">
    <svg viewBox="0 0 480 300" aria-hidden="true">
      <rect x="0" y="0" width="340" height="300" class="an-room"/>
      <rect x="340" y="0" width="30" height="300" class="an-wall"/>
      <rect x="370" y="0" width="110" height="300" class="an-out"/>
      <rect x="40" y="170" width="120" height="120" rx="8" class="an-dryer"/>
      <circle cx="100" cy="232" r="34" class="an-door"/>
      <path d="M160 236 C 200 236, 190 160, 230 150 L 262 150 V 120" class="an-hose"/>
      <path d="M262 120 V 70 Q 262 55 277 55 H 355 V 120 H 392" class="an-duct"/>
      <rect x="388" y="104" width="22" height="32" rx="3" class="an-hood"/>
      <path d="M412 108h16M412 120h16M412 132h16" class="an-guard"/>
      <path class="an-air" d="M160 236 C 200 236, 190 160, 230 150 L 262 150 V 70 Q 262 55 277 55 H 355 V 120 H 440"/>
    </svg>
    {dots}
  </div>
  <div class="an-cards">{cards}</div>
</div>"""


# Schematic positions for the area map (x,y in a 600x520 box).
AREA_POS = {
    "upstate-ny": (250, 40), "monsey": (360, 150), "fair-lawn": (300, 215), "teaneck": (360, 230),
    "clifton": (275, 265), "queens": (500, 300), "five-towns": (540, 415), "brooklyn": (450, 345),
    "staten-island": (360, 380), "linden": (285, 340), "edison": (220, 400), "lakewood": (300, 480),
}


def route_map(ctx, current=None):
    hx, hy = AREA_POS["staten-island"]
    lines, dots, cards = "", "", ""
    for a in AREAS:
        x, y = AREA_POS[a["slug"]]
        if a["slug"] != "staten-island":
            mx = (hx + x) / 2
            lines += f'<path d="M{hx} {hy} C {mx} {hy}, {mx} {y}, {x} {y}" class="rm-l" data-s="{a["slug"]}"/>'
        cur = (" is-cur" if a["slug"] == current else "") + (" rm-w" if x > 470 else "")
        dots += (f'<a class="rm-st{cur}" data-s="{a["slug"]}" href="{ctx.link(a["href"])}" style="left:{x/600*100:.2f}%;top:{y/520*100:.2f}%">'
                 f'<span class="rm-code">{a["code"]}</span><span class="rm-name">{esc(a["title"].split(",")[0].replace(" (Summer)", ""))}</span></a>')
        cards += f'<div class="rm-card" data-s="{a["slug"]}" hidden><img src="{ctx.asset(a["img"])}" alt="" loading="lazy" width="400" height="250"><b>{esc(a["title"])}</b><span class="rm-cty">{esc(a["county"])}</span><p>{esc(a["desc"])}</p><a class="lnk" href="{ctx.link(a["href"])}">Area page {ICON["arrow"]}</a></div>'
    return f"""<div class="rm">
  <div class="rm-map">
    <svg viewBox="0 0 600 520" aria-hidden="true">
      <path d="M330 0 C 340 120, 400 200, 420 300 C 430 360, 470 420, 600 430" class="rm-water"/>
      <text x="120" y="300" class="rm-state">NEW JERSEY</text><text x="470" y="190" class="rm-state">NEW YORK</text>
      {lines}
      <circle cx="{hx}" cy="{hy}" r="22" class="rm-home"/>
    </svg>
    {dots}
  </div>
  <div class="rm-side">
    <div class="rm-card rm-default"><b>Home base: Staten Island</b><p>Every route starts here. Hover or tap a station to see the area, or open its page.</p></div>
    {cards}
  </div>
</div>"""
