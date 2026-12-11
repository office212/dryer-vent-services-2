# Page templates. Executed by build.py (shares its globals).

RUN = [
    ("01", "Dryer", "Lint trap housing and the back of the machine, where lint first escapes the filter."),
    ("02", "Transition", "The short hose behind the dryer. Foil and plastic get crushed; we look for kinks and tears."),
    ("03", "Wall duct", "The hidden run through walls, floors and ceilings. Most clogs live here, out of sight."),
    ("04", "Exterior hood", "The flap or guard outside. Lint, nests and stuck louvres choke the exit."),
]


def run_diagram(cls=""):
    items = "".join(
        f'<li><span class="run-n">{n}</span><b>{t}</b><p>{d}</p></li>' for n, t, d in RUN)
    return f"""<ol class="run {cls}">{items}<li class="run-end"><span class="run-n">→</span><b>Daylight</b><p>Air leaves the house freely. We measure it, so you know it does.</p></li></ol>"""


def svc_rows(ctx, items, numbered=True):
    rows = []
    for i, s in enumerate(items, 1):
        rows.append(f"""<li><a class="row" href="{ctx.link(s['href'])}">
  <span class="row-n">{i:02d}</span>
  <span class="row-t"><b>{esc(s['title'])}</b><span>{esc(s['desc'])}</span></span>
  <img src="{ctx.asset(s['img'])}" alt="" loading="lazy" decoding="async" width="240" height="180">
  <span class="row-go">{ICON['arrow']}</span>
</a></li>""")
    return '<ol class="rows">' + "\n".join(rows) + "</ol>"


def quote_cards(items, cls=""):
    out = []
    for r in items:
        out.append(f"""<figure class="quote">
  <p class="stars" aria-label="5 out of 5 stars">★★★★★</p>
  <blockquote>{esc(r['q'])}</blockquote>
  <figcaption><b>{esc(r['name'])}</b><span>Google review, {esc(r['when'])}</span></figcaption>
</figure>""")
    return f'<div class="quotes {cls}">' + "\n".join(out) + "</div>"


def area_board(ctx, current=None, compact=False):
    cols = []
    for st, name in (("NY", "New York"), ("NJ", "New Jersey")):
        lis = []
        for a in AREAS:
            if a["state"] != st:
                continue
            cur = ' aria-current="page"' if a["slug"] == current else ""
            lis.append(f'<li><a href="{ctx.link(a["href"])}"{cur}><span class="code">{a["code"]}</span>'
                       f'<b>{esc(a["title"].replace(", NY", "").replace(", NJ", ""))}</b>'
                       f'<span class="cty">{esc(a["county"])}</span>{ICON["arrow"]}</a></li>')
        cols.append(f'<div class="board-col"><h3><span>{st}</span>{name}</h3><ul>{"".join(lis)}</ul></div>')
    return f'<div class="board{" board-c" if compact else ""}">' + "".join(cols) + "</div>"


def faq_list(items, open_first=False, start=1):
    out = []
    for i, it in enumerate(items, start):
        body = it["body"]
        op = " open" if (open_first and i == start) else ""
        out.append(f"""<details class="qa"{op}>
  <summary><span class="qa-n">{i:02d}</span><span class="qa-q">{esc(it['q'])}</span><span class="qa-x">{ICON['plus']}</span></summary>
  <div class="qa-a">{body}</div>
</details>""")
    return '<div class="qas">' + "\n".join(out) + "</div>"


def faq_items(ctx):
    items = []
    for it in FAQ:
        b = BeautifulSoup(str(it["body"]), "html.parser").div
        fix_fragment(b, ctx)
        for t in b.find_all(["p", "li"]):
            for c in t.find_all(string=True):
                c.replace_with(re.sub(r"\s+", " ", str(c)))
        items.append({"q": it["q"], "body": inner(b)})
    return items


def stats(dark=False):
    return f"""<dl class="stats{' stats-d' if dark else ''}">
  <div><dt>Serving since</dt><dd>2020</dd></div>
  <div><dt>Dryer vent jobs</dt><dd>2,000+</dd></div>
  <div><dt>Google rating</dt><dd>5.0</dd></div>
  <div><dt>Google reviews</dt><dd>101</dd></div>
</dl>"""


# ==========================================================================
# HOME
# ==========================================================================
def page_home():
    ctx = Ctx("")
    t, d = meta_of("index.html")
    home_faq = [
        {"q": "Why is dryer vent cleaning important?", "body": "<p>Cleaning your dryer vent prevents lint buildup, which is the #1 cause of dryer fires. It also helps your clothes dry faster and lowers your energy bills.</p>"},
        {"q": "How often should I clean my dryer vent?", "body": "<p>Experts recommend cleaning your dryer vent at least once a year. Larger families may need it more often.</p>"},
        {"q": "How do I know if my vent is clogged?", "body": "<p>Signs include clothes taking longer to dry, the dryer getting very hot, or a burning smell.</p>"},
    ]
    gal = ["Gallery-36", "Gallery-38", "Gallery-25", "Gallery-11", "Gallery-14"]
    gal_alt = {
        "Gallery-36": "Lint pulled out of a dryer vent, piled on the ground",
        "Gallery-38": "Cleaning rod running through a dryer vent duct",
        "Gallery-25": "Rooftop dryer vent with a bird nest and debris",
        "Gallery-11": "Clean metal dryer vent duct after cleaning",
        "Gallery-14": "Exterior dryer vent with a mesh bird guard",
    }
    strip = "".join(
        f'<figure><img src="{ctx.asset("images/gallery/" + g + ".webp")}" alt="{esc(gal_alt[g])}" loading="lazy" decoding="async" width="720" height="1559"><figcaption>{esc(gal_alt[g])}</figcaption></figure>'
        for g in gal)

    body = f"""
<section class="hero hero-home">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <p class="kick on-dark">Staten Island · New York · New Jersey</p>
      <h1>Dryer vent cleaning &amp; repair, <em>from the dryer to daylight.</em></h1>
      <p class="lede">We clean, repair and install the whole vent run, not just the part you can see. Airflow is tested before and after, so a job is finished when the air says it is.</p>
      {btn_row(ctx, "Book a cleaning")}
      <ul class="hero-proof">
        <li><b>5.0</b> Google rating, 101 reviews</li>
        <li><b>2,000+</b> vents since 2020</li>
        <li><b>Flat rate</b> set by floor, not by mess</li>
      </ul>
    </div>
    <div class="hero-media">
      {compare(ctx, "port")}
      <p class="hero-media-note">Real jobs, photographed inside the duct. Drag to see the same vent after cleaning.</p>
    </div>
  </div>
</section>

<section class="sect sect-run">
  <div class="wrap">
    {sec_head("01", "What a visit covers", "Four places lint hides. <em>We check every one.</em>", "Most cleanings stop at the hose behind the dryer. Ours follows the air the whole way out.")}
    {run_diagram()}
  </div>
</section>

<section class="sect">
  <div class="wrap">
    <div class="split-head">
      {sec_head("02", "Services", "Six jobs, <em>one trade.</em>", "Dryer vents are all we do. Pick the job, or call and describe what you are seeing.")}
      <a class="link-more" href="{ctx.link('/services/')}">All services {ICON['arrow']}</a>
    </div>
    {svc_rows(ctx, SERVICES)}
  </div>
</section>

<section class="sect sect-ink">
  <div class="wrap">
    <div class="price">
      <div>
        <p class="kick on-dark"><span class="sh-n">03</span>Pricing</p>
        <h2>Priced by the floor. <em>Not by the mess.</em></h2>
      </div>
      <div class="price-r">
        <p>A cleaning is priced by the floor the dryer is on and where the vent leaves the house. Long runs, heavy lint and bird nests do not change the price.</p>
        <p>Repairs and new installations are quoted on site, before any work starts, and only go ahead with your approval.</p>
        <table class="spec">
          <tr><th>Standard cleaning</th><td>30–45 minutes</td></tr>
          <tr><th>Recommended</th><td>Once a year, or every 6–9 months for big households</td></tr>
          <tr><th>Payment</th><td>At the visit, once the work is done</td></tr>
        </table>
      </div>
    </div>
    {stats(dark=True)}
  </div>
</section>

<section class="sect sect-gal">
  <div class="wrap">
    <div class="split-head">
      {sec_head("04", "From the job sheet", "What comes out of <em>a vent.</em>", "Unfiltered photos from recent visits across Staten Island, Brooklyn and New Jersey.")}
      <a class="link-more" href="{ctx.link('/gallery/')}">Full gallery {ICON['arrow']}</a>
    </div>
  </div>
  <div class="film">{strip}</div>
</section>

<section class="sect">
  <div class="wrap">
    <div class="split-head">
      {sec_head("05", "Reviews", "What neighbors <em>wrote.</em>", "Rated 5.0 from 101 Google reviews.")}
      <a class="link-more" href="{ctx.link('/reviews/')}">All reviews {ICON['arrow']}</a>
    </div>
    {quote_cards(REVIEWS[:3], "quotes-3")}
  </div>
</section>

<section class="sect sect-paper2">
  <div class="wrap two">
    <div>
      {sec_head("06", "Answers", "Short answers to <em>common questions.</em>")}
      <a class="link-more" href="{ctx.link('/faq/')}">Every question {ICON['arrow']}</a>
    </div>
    {faq_list(home_faq, open_first=True)}
  </div>
</section>

<section class="sect">
  <div class="wrap">
    <div class="split-head">
      {sec_head("07", "Where we work", "Twelve areas, <em>two states.</em>", "Based in Staten Island. Booked across the city, Long Island, Rockland, the Catskills and North and Central Jersey.")}
      <a class="link-more" href="{ctx.link('/areas/')}">Area pages {ICON['arrow']}</a>
    </div>
    {area_board(ctx, compact=True)}
  </div>
</section>
{closing(ctx, "Book your visit", "Lint out. <em>Air through.</em>", "Send your details in one short form. We call you to set a time that works, and confirm the price before we come.")}
"""
    write("", head(ctx, t, d, "p-home") + header(ctx, "home") + body + footer(ctx))


# ==========================================================================
# MAIN-PAGE HERO
# ==========================================================================
def page_hero(ctx, kicker, title, lede, crumbs_items, extra="", media="", cls=""):
    m = f'<div class="ph-media">{media}</div>' if media else ""
    return f"""
<section class="ph {cls}{' ph-m' if media else ''}">
  <div class="wrap ph-grid">
    <div class="ph-copy">
      {crumbs(ctx, crumbs_items)}
      <p class="kick on-dark">{kicker}</p>
      <h1>{title}</h1>
      <p class="lede">{lede}</p>
      {extra}
    </div>
    {m}
  </div>
</section>"""


# ==========================================================================
# SERVICES
# ==========================================================================
def page_services():
    ctx = Ctx("services/")
    t, d = meta_of("services/index.html")
    body = page_hero(ctx, "Our services", "Six services. <em>All of them vents.</em>",
                     "Expert dryer vent solutions for safety, efficiency, and peace of mind. Choose a service to see how we work.",
                     [("Services", None)], btn_row(ctx))
    cards = []
    for i, s in enumerate(SERVICES, 1):
        cards.append(f"""<a class="svc-card" href="{ctx.link(s['href'])}">
  <figure><img src="{ctx.asset(s['img'])}" alt="{esc(s['alt'])}" loading="lazy" decoding="async" width="800" height="600"></figure>
  <span class="svc-n">{i:02d}</span>
  <h2>{esc(s['title'])}</h2>
  <p>{esc(s['desc'])}</p>
  <span class="link-more">How it works {ICON['arrow']}</span>
</a>""")
    body += f"""
<section class="sect">
  <div class="wrap">
    <div class="svc-grid">{''.join(cards)}</div>
  </div>
</section>
<section class="sect sect-paper2">
  <div class="wrap">
    {sec_head("—", "Every cleaning includes", "The whole run, <em>start to finish.</em>")}
    {run_diagram()}
  </div>
</section>
<section class="sect">
  <div class="wrap">
    <div class="split-head">
      {sec_head("—", "Customer reviews", "Rated 5 stars <em>on Google.</em>")}
      <a class="link-more" href="{ctx.link('/reviews/')}">Read all reviews {ICON['arrow']}</a>
    </div>
    {quote_cards(REVIEWS[3:6], "quotes-3")}
  </div>
</section>
{closing(ctx, "Not sure which one?", "Describe it. <em>We'll name it.</em>", "Tell us what the dryer is doing. We'll tell you whether it needs a cleaning, a repair or a new run, before we come.")}
"""
    write("services/", head(ctx, t, d, "p-services") + header(ctx, "services") + body + footer(ctx))


def page_service(svc):
    slug = svc["slug"]
    ctx = Ctx(f"services/{slug}/")
    path = f"services/{slug}/index.html"
    t, d = meta_of(path)
    s = soup(path)
    m = s.main
    hero = m.select_one(".page-hero")
    eyebrow = text(hero.select_one(".svc-sub-eyebrow")) or "Service"
    h1 = text(hero.find("h1"))
    lede = text(hero.find("p", class_=False)) or text(hero.find_all("p")[1])
    secs = m.find_all("section", recursive=False)
    why = secs[1]
    why_h2 = text(why.find("h2"))
    why_ps = [text(p) for p in why.find_all("p")]
    checks = []
    for li in why.select(".checklist li, ul li"):
        st = li.find("strong")
        k = text(st).rstrip(":") if st else ""
        v = text(li)
        if st:
            v = v[len(text(st)):].strip()
        checks.append((k, v))
    img = why.find("img")
    proc = secs[2]
    proc_h2 = text(proc.find("h2"))
    proc_p = text(proc.find("p"))
    steps = []
    for c in proc.select(".process-card"):
        h = re.sub(r"^\d+\.\s*", "", text(c.find("h3")))
        steps.append((h, text(c.find("p"))))
    cta = secs[3]
    cta_h2 = em_title(cta.find("h2"))

    media = f'<img src="{ctx.asset(img["src"])}" alt="{esc(img.get("alt",""))}" width="1500" height="2000">'
    body = page_hero(ctx, esc(eyebrow.title() if eyebrow.isupper() else eyebrow), esc(h1), esc(lede),
                     [("Services", "/services/"), (svc["title"], None)], btn_row(ctx), media)

    spec = "".join(f'<li><span class="spec-k">{esc(k)}</span><span>{esc(v)}</span></li>' for k, v in checks)
    paras = "".join(f"<p>{esc(p)}</p>" for p in why_ps)
    st = "".join(f'<li><span class="run-n">{i:02d}</span><b>{esc(h)}</b><p>{esc(p)}</p></li>' for i, (h, p) in enumerate(steps, 1))
    others = [x for x in SERVICES if x["slug"] != slug]
    body += f"""
<section class="sect">
  <div class="wrap two two-wide">
    <div>
      {sec_head("01", "Why it matters", esc(why_h2))}
      <div class="prose-s">{paras}</div>
    </div>
    <ul class="speclist">{spec}</ul>
  </div>
</section>
<section class="sect sect-paper2">
  <div class="wrap">
    {sec_head("02", "On the day", esc(proc_h2), esc(proc_p))}
    <ol class="run run-3">{st}</ol>
  </div>
</section>
<section class="sect">
  <div class="wrap">
    <div class="split-head">
      {sec_head("03", "Related work", "Other <em>services.</em>")}
      <a class="link-more" href="{ctx.link('/services/')}">All services {ICON['arrow']}</a>
    </div>
    {svc_rows(ctx, others)}
  </div>
</section>
{closing(ctx, esc(svc['title']), cta_h2, "Book online in a minute, or call and we'll talk it through. Flat pricing, confirmed before we arrive.", "Book this service")}
"""
    write(f"services/{slug}/", head(ctx, t, d, "p-service") + header(ctx, "services") + body + footer(ctx))


# ==========================================================================
# GALLERY
# ==========================================================================
def page_gallery():
    ctx = Ctx("gallery/")
    t, d = meta_of("gallery/index.html")
    src = read("gallery/index.html")
    s = soup("gallery/index.html")
    items = []
    for fig in s.select("#grid figure"):
        img = fig.find("img")
        name = img["src"].split("/")[-1].rsplit(".", 1)[0]
        items.append((name, img.get("alt", ""), int(img.get("width", 720)), int(img.get("height", 1559))))
    for m_ in re.finditer(r'\{name:"([^"]+)",w:(\d+),h:(\d+),alt:"([^"]*)"\}', src):
        items.append((m_.group(1), m_.group(4), int(m_.group(2)), int(m_.group(3))))
    figs = []
    for i, (name, alt, w, h) in enumerate(items, 1):
        figs.append(f'<figure class="g-item"><img src="{ctx.asset("images/gallery/" + name + ".webp")}" alt="{esc(alt)}" width="{w}" height="{h}" loading="lazy" decoding="async"><figcaption><span>{i:02d}</span>{esc(alt)}</figcaption></figure>')
    body = page_hero(ctx, "Our work", "The gallery. <em>Unretouched.</em>",
                     "Photos from real visits: inside the duct, behind the dryer and up on the wall outside. Nothing staged.",
                     [("Gallery", None)], btn_row(ctx))
    body += f"""
<section class="sect">
  <div class="wrap two two-cmp">
    <div>
      {sec_head("01", "Before and after", "Same vent, <em>forty minutes apart.</em>", "Eighteen jobs, each shot before and after cleaning from the same spot. Drag the handle, or use the arrows to move between jobs.")}
      <p class="small-note">Photos are taken with a phone held at the vent opening or inside the duct. Lighting is what was there on the day.</p>
    </div>
    {compare(ctx, "rect")}
  </div>
</section>
<section class="sect sect-paper2">
  <div class="wrap">
    {sec_head("02", "On the job", f"{len(items)} photos <em>from the field.</em>")}
    <div class="g-grid" data-more="12">{''.join(figs)}</div>
    <p class="g-more-wrap"><button type="button" class="btn btn-line g-more">Show more photos</button></p>
  </div>
</section>
{closing(ctx, "Book your visit", "Want yours to look like <em>the after?</em>", "One short form, and we call you to set the time.")}
"""
    write("gallery/", head(ctx, t, d, "p-gallery") + header(ctx, "gallery") + body + footer(ctx))


# ==========================================================================
# REVIEWS
# ==========================================================================
def page_reviews():
    ctx = Ctx("reviews/")
    t, d = meta_of("reviews/index.html")
    body = page_hero(ctx, "Customer reviews", "101 reviews. <em>All five stars.</em>",
                     "What our customers say about Dryer Vent Services, in their own words, on Google.",
                     [("Reviews", None)], btn_row(ctx))
    body += f"""
<section class="sect sect-tight">
  <div class="wrap">{stats()}</div>
</section>
<section class="sect">
  <div class="wrap">
    {sec_head("01", "Selected reviews", "In their <em>own words.</em>")}
    {quote_cards(REVIEWS, "quotes-wall")}
  </div>
</section>
<section class="sect sect-paper2">
  <div class="wrap">
    {sec_head("02", "Live from Google", "Every review, <em>as it comes in.</em>", "This feed updates on its own from our Google profile.")}
    <div class="frame"><iframe title="Customer reviews from Google, via Housecall Pro" loading="lazy" src="https://client.housecallpro.com/reviews/widget/93a75d59-cc4b-477a-9c90-d0a5905fd2fa"></iframe></div>
  </div>
</section>
<section class="sect">
  <div class="wrap rate">
    <div>
      <p class="kick">Had us over?</p>
      <h2>Tell the next homeowner <em>how it went.</em></h2>
      <p>Reviews are how most of our customers find us. Two minutes on Google helps a neighbor pick a vent company they can trust.</p>
    </div>
    <a class="btn btn-ink btn-lg" href="https://g.page/r/CSb74Pe3W9RVEBE/review" target="_blank" rel="noopener">Rate us on Google {ICON['arrow']}</a>
  </div>
</section>
{closing(ctx, "Book your visit", "Join the <em>2,000+.</em>", "Book online in a minute. We call you to set a time.")}
"""
    write("reviews/", head(ctx, t, d, "p-reviews") + header(ctx, "reviews") + body + footer(ctx))


# ==========================================================================
# FAQ
# ==========================================================================
def page_faq():
    ctx = Ctx("faq/")
    t, d = meta_of("faq/index.html")
    items = faq_items(ctx)
    body = page_hero(ctx, "Good to know", "Questions, <em>answered plainly.</em>",
                     "Answers about cleaning, scheduling, pricing and safety for homes in Staten Island, New York and New Jersey.",
                     [("FAQ", None)], btn_row(ctx))
    body += f"""
<section class="sect">
  <div class="wrap faq-l">
    <aside class="faq-side">
      <p class="kick">{len(items)} questions</p>
      <h2>Didn't find <em>yours?</em></h2>
      <p>Call, text or WhatsApp. You will reach the person who does the work.</p>
      <a class="link-call" href="{TEL}">{ICON['phone']} {PHONE}</a>
      <a class="link-call" href="{WA}" target="_blank" rel="noopener">{ICON['wa']} WhatsApp Business</a>
    </aside>
    {faq_list(items, open_first=True)}
  </div>
</section>
{closing(ctx, "Ready when you are", "Questions answered? <em>Book the visit.</em>", "One short form. We call to set the time and confirm the flat price.")}
"""
    write("faq/", head(ctx, t, d, "p-faq") + header(ctx, "faq") + body + footer(ctx))


# ==========================================================================
# ABOUT
# ==========================================================================
def page_about():
    ctx = Ctx("about/")
    t, d = meta_of("about/index.html")
    media = f'<img src="{ctx.asset("images/gallery/work-car.webp")}" alt="Dryer Vent Services work van, Staten Island NY" width="1200" height="900">'
    body = page_hero(ctx, "About us", "Who <em>we are.</em>",
                     "A local, owner-operated business serving Staten Island, New York and New Jersey since 2020.",
                     [("About", None)], btn_row(ctx), media)
    body += f"""
<section class="sect">
  <div class="wrap">
    <div class="story">
      <p class="story-lede">Dryer Vent Services is a local, owner-operated business serving Staten Island, New York and New Jersey since <b>2020</b>. Over <b>2,000 jobs</b> later, we've built a reputation for thorough, honest work, and we intend to keep it that way.</p>
      <div class="story-cols">
        <p>We specialize exclusively in dryer vent systems: cleaning, repairs and full installations. Because this is all we do, we do it right.</p>
        <p>Every job includes an <b>airflow test before and after</b> the cleaning, so you know the vent is actually clear, not just serviced on paper. We inspect the entire line from the back of the dryer to the exterior exit, and we don't call the job done until airflow confirms it.</p>
        <p>Beyond cleaning, we repair damaged or non-compliant exhaust ducts and install new vent systems from scratch, including proper rigid metal ductwork, transitions and exterior hoods. If your setup needs more than a cleaning, we handle it completely.</p>
      </div>
    </div>
    {stats()}
  </div>
</section>
<section class="sect sect-ink">
  <div class="wrap two">
    <div>
      <p class="kick on-dark"><span class="sh-n">01</span>Why homeowners call us</p>
      <h2>The way <em>we work.</em></h2>
    </div>
    <ol class="ways">
      <li><span>01</span>Owner-operated and local</li>
      <li><span>02</span>Airflow tested before &amp; after every cleaning</li>
      <li><span>03</span>Repairs &amp; full installations, not just cleaning</li>
      <li><span>04</span>Upfront, flat-rate pricing, no surprises</li>
      <li><span>05</span>On time, and respectful of your home</li>
    </ol>
  </div>
</section>
<section class="sect">
  <div class="wrap two">
    <div>
      {sec_head("02", "The details", "Dryer Vent <em>Services.</em>")}
    </div>
    <table class="spec spec-l">
      <tr><th>Hours</th><td>Sun–Thu: open 24 hours<br>Fri: until 3:00 PM<br>Sat: from 9:30 PM</td></tr>
      <tr><th>Phone</th><td><a href="{TEL}">{PHONE}</a></td></tr>
      <tr><th>Email</th><td><a href="mailto:{EMAIL}">{EMAIL}</a></td></tr>
      <tr><th>WhatsApp</th><td><a href="{WA}" target="_blank" rel="noopener">WhatsApp Business</a></td></tr>
      <tr><th>Serving</th><td>Staten Island, New York &amp; New Jersey. <a href="{ctx.link('/areas/')}">See all areas</a></td></tr>
    </table>
  </div>
</section>
{closing(ctx, "Ready when you are", "One call, and the vent <em>is handled.</em>", "Book online, or call and talk to the person who'll do the work.")}
"""
    write("about/", head(ctx, t, d, "p-about") + header(ctx, "about") + body + footer(ctx))


# ==========================================================================
# BOOKING
# ==========================================================================
def page_booking():
    ctx = Ctx("booking/")
    t, d = meta_of("booking/index.html")
    quick = [
        {"q": "How often should I have my dryer vent cleaned?", "body": "<p>Most homes should have the vent cleaned once a year. If you do a lot of laundry, have a large family, or your vent line is long, every six months is the safer choice. Yearly cleaning keeps your dryer fast and efficient, and clears out the lint buildup that is a leading cause of house fires.</p>"},
        {"q": "Will my house get dirty during the cleaning?", "body": "<p>No. The lint is pulled out through the vent line and collected as we work, and we take care to protect the area around your dryer. We leave your laundry room clean when we finish, customers often tell us cleaner than we found it.</p>"},
        {"q": "How do I pay?", "body": "<p>You pay at the time of service, once the work is done. When we contact you to schedule, we will confirm the flat-rate price with you in advance, so there are no surprises.</p>"},
    ]
    card = f"""<div class="jobcard">
  <p class="jobcard-h"><span>Work order</span><span>New request</span></p>
  <ol class="jobcard-l">
    <li><b>Your details</b><span>Name, phone, address. About a minute.</span></li>
    <li><b>No date to pick</b><span>We call you and set the time together.</span></li>
    <li><b>No payment now</b><span>Pay at the visit, once the work is done.</span></li>
  </ol>
  <button type="button" class="btn btn-signal btn-lg btn-block" data-book>Book online now {ICON['arrow']}</button>
  <div class="jobcard-alt">
    <a href="{TEL}">{ICON['phone']} {PHONE}</a>
    <a href="{WA}" target="_blank" rel="noopener">{ICON['wa']} WhatsApp</a>
  </div>
</div>"""
    body = page_hero(ctx, "Book online", "Book your <em>dryer vent cleaning.</em>",
                     "Send your information in one short form, and we will contact you right away to schedule a time that works for you.",
                     [("Book online", None)],
                     '<p class="rating-line"><span class="stars">★★★★★</span> Rated 5.0 on Google <span>· 101 reviews</span></p>',
                     card, "ph-book")
    body += f"""
<section class="sect">
  <div class="wrap">
    {sec_head("01", "Simple process", "How it <em>works.</em>", "Three steps, and we handle the scheduling with you personally.")}
    <ol class="run run-3">
      <li><span class="run-n">01</span><b>Fill in the short form</b><p>Send us your name, phone number and address. It takes about a minute, and there is no date or time to pick.</p></li>
      <li><span class="run-n">02</span><b>We contact you right away</b><p>As soon as your information comes in, we contact you to set up an appointment at a time that works for you.</p></li>
      <li><span class="run-n">03</span><b>We clean, you see the results</b><p>We arrive at the agreed time, clean your vent, and show you your before and after airflow readings.</p></li>
    </ol>
  </div>
</section>
<section class="sect sect-ink">
  <div class="wrap two two-cmp">
    <div>
      <p class="kick on-dark"><span class="sh-n">02</span>Every visit</p>
      <h2>What's <em>included.</em></h2>
      <p class="on-dark-p">Every cleaning visit includes the full service below, at one flat rate.</p>
      <ul class="incl">
        <li>{ICON['check']}Full vent line cleaning, from the dryer all the way to the outside vent</li>
        <li>{ICON['check']}Airflow test before and after, with the readings shown to you</li>
        <li>{ICON['check']}Exterior vent cover checked and cleared of lint</li>
        <li>{ICON['check']}Blocked or crushed sections pointed out and explained on the spot</li>
      </ul>
      <p class="on-dark-p small-note">Need more than a cleaning? We also handle repairs, new installations, bird nest removal and bird guard installation. Mention it in the form or when we call.</p>
    </div>
    {compare(ctx, "rect")}
  </div>
</section>
<section class="sect">
  <div class="wrap">
    <div class="split-head">
      {sec_head("03", "Testimonials", "What your neighbors <em>say.</em>", "Real reviews from Google. 5.0 from 101 reviews.")}
      <a class="link-more" href="{ctx.link('/reviews/')}">Read all reviews {ICON['arrow']}</a>
    </div>
    {quote_cards(REVIEWS[:6], "quotes-3")}
  </div>
</section>
<section class="band">
  <div class="wrap"><p>Proudly serving <b>Staten Island</b>, <b>Brooklyn</b>, <b>Queens</b> and <b>New Jersey</b>. <a href="{ctx.link('/areas/')}">See every area {ICON['arrow']}</a></p></div>
</section>
<section class="sect">
  <div class="wrap two">
    <div>{sec_head("04", "Answers", "Quick <em>questions.</em>", "Anything else, just ask when we call.")}</div>
    {faq_list(quick)}
  </div>
</section>
<section class="close">
  <div class="wrap close-in">
    <div class="ticket">
      <div class="ticket-l">
        <p class="kick">Book your visit</p>
        <h2>Ready when <em>you are.</em></h2>
        <p>Send us your information and we will contact you right away to schedule your cleaning.</p>
      </div>
      <div class="ticket-r">
        <button type="button" class="btn btn-signal btn-lg" data-book>Book online now {ICON['arrow']}</button>
        <a class="link-call" href="{TEL}">{ICON['phone']} or call {PHONE}</a>
        <p class="ticket-fine">No payment now. Flat-rate pricing, confirmed before the visit.</p>
      </div>
    </div>
  </div>
</section>
<script>window.HCP_SRC = {json.dumps(HCP_SRC)};</script>
"""
    write("booking/", head(ctx, t, d, "p-booking") + header(ctx, "") + body + footer(ctx))


# ==========================================================================
# CONTACT
# ==========================================================================
def page_contact():
    ctx = Ctx("contact/")
    t, d = meta_of("contact/index.html")
    body = page_hero(ctx, "Get in touch", "Contact <em>us.</em>",
                     "Questions and quotes that don't need a visit right away. For the fastest answer, call.",
                     [("Contact", None)], "")
    body += f"""
<section class="sect">
  <div class="wrap contact">
    <form class="form" id="contactForm" novalidate>
      {sec_head("01", "Send a message", "Tell us what's <em>going on.</em>", "Fields marked * are required.")}
      <div class="f-grid">
        <label class="f"><span>Full name *</span><input name="name" type="text" autocomplete="name" required></label>
        <label class="f"><span>Email *</span><input name="email" type="email" autocomplete="email" required></label>
        <label class="f"><span>Phone *</span><input name="phone" type="tel" autocomplete="tel" placeholder="+1 (___) ___-____" required></label>
        <label class="f"><span>Confirm phone *</span><input name="phone_confirm" type="tel" placeholder="Re-enter phone" required></label>
        <label class="f"><span>ZIP code *</span><input name="zip" type="text" inputmode="numeric" placeholder="e.g. 10314" required></label>
      </div>
      <fieldset class="f-pick">
        <legend>Which service do you need? *</legend>
        <label><input type="checkbox" name="services[]" value="Cleaning"><span>Dryer vent cleaning</span></label>
        <label><input type="checkbox" name="services[]" value="Repair"><span>Repair</span></label>
        <label><input type="checkbox" name="services[]" value="Installation"><span>New installation</span></label>
      </fieldset>
      <label class="f f-wide"><span>How can we help? (optional)</span><textarea name="message" rows="5" placeholder="Tell us a bit about the issue"></textarea></label>
      <div class="f-send">
        <button class="btn btn-signal btn-lg" type="submit">Send request {ICON['arrow']}</button>
        <p class="f-note">Protected by reCAPTCHA on the live site.</p>
      </div>
      <p class="f-demo" role="status" hidden>Demo only: this form is not connected. On the live site it sends to the office.</p>
    </form>
    <aside class="ways-to">
      <p class="kick">Other ways to reach us</p>
      <a class="way" href="{TEL}"><span class="way-k">Call</span><b>{PHONE}</b><span>The fastest way to schedule or ask a question.</span></a>
      <a class="way" href="mailto:{EMAIL}"><span class="way-k">Email</span><b>{EMAIL}</b><span>We get back to you as soon as we can.</span></a>
      <a class="way" href="{WA}" target="_blank" rel="noopener"><span class="way-k">WhatsApp</span><b>WhatsApp Business</b><span>Message us for a quick reply.</span></a>
      <div class="way way-static"><span class="way-k">Hours</span>
        <table class="hours"><tr><th>Sun–Thu</th><td>Open 24 hours</td></tr><tr><th>Fri</th><td>12:00 AM – 3:00 PM</td></tr><tr><th>Sat</th><td>9:30 PM – 12:00 AM</td></tr></table>
      </div>
    </aside>
  </div>
</section>
<section class="close">
  <div class="wrap close-in">
    <div class="ticket">
      <div class="ticket-l">
        <p class="kick">Skip the form</p>
        <h2>Book directly on <em>our system.</em></h2>
        <p>Leave your details and we call you to set the time.</p>
      </div>
      <div class="ticket-r">
        <a class="btn btn-signal btn-lg" href="{ctx.link('/booking/')}">Book online now {ICON['arrow']}</a>
        <a class="link-call" href="{TEL}">{ICON['phone']} or call {PHONE}</a>
      </div>
    </div>
  </div>
</section>
"""
    write("contact/", head(ctx, t, d, "p-contact") + header(ctx, "contact") + body + footer(ctx, mobile_bar=False))


# ==========================================================================
# AREAS
# ==========================================================================
def page_areas():
    ctx = Ctx("areas/")
    t, d = meta_of("areas/index.html")
    body = page_hero(ctx, "Where we work", "Service <em>areas.</em>",
                     "Professional dryer vent cleaning, repairs, and installations across New York and New Jersey. Choose your area to learn more.",
                     [("Service areas", None)], btn_row(ctx))
    blocks = ""
    for st, name, intro in (("NY", "New York", "Serving the boroughs and the counties around them."),
                            ("NJ", "New Jersey", "Fast, reliable service across Central and Northern NJ.")):
        cards = []
        for a in AREAS:
            if a["state"] != st:
                continue
            cards.append(f"""<a class="area" href="{ctx.link(a['href'])}">
  <figure><img src="{ctx.asset(a['img'])}" alt="" loading="lazy" decoding="async" width="800" height="500"><span class="code">{a['code']}</span></figure>
  <h3>{esc(a['title'])}</h3>
  <p class="area-cty">{esc(a['county'])}</p>
  <p>{esc(a['desc'])}</p>
</a>""")
        blocks += f"""
<section class="sect{' sect-paper2' if st == 'NJ' else ''}">
  <div class="wrap">
    {sec_head(st, name, f"{name} <em>service zones.</em>", intro)}
    <div class="areas">{''.join(cards)}</div>
  </div>
</section>"""
    body += blocks
    body += closing(ctx, "Not on the list?", "Call and <em>ask.</em>", "We regularly travel beyond these twelve areas. If you're close, there's a good chance we cover you.")
    write("areas/", head(ctx, t, d, "p-areas") + header(ctx, "areas") + body + footer(ctx))


def page_area(area):
    slug = area["slug"]
    ctx = Ctx(f"areas/{slug}/")
    path = f"areas/{slug}/index.html"
    t, d = meta_of(path)
    s = soup(path)
    m = s.main
    hero = m.select_one(".hero-modern")
    label = text(hero.select_one(".section-label"))
    h1 = em_title(hero.find("h1"))
    sub = text(hero.select_one(".hero-sub"))
    book = text(hero.select_one(".btn"))
    secs = m.find_all("section", recursive=False)
    main_s = secs[1]
    h2 = text(main_s.find("h2"))
    para = text(main_s.select_one("p.muted"))
    groups = []
    for det in main_s.select("details"):
        groups.append((text(det.find("summary")), [text(sp) for sp in det.select(".nb-content span")]))
    aside = main_s.select_one(".card")
    aside_h = text(aside.find("h3"))
    checks = []
    for li in aside.select("li"):
        st = li.find("strong")
        k = text(st).rstrip(":") if st else ""
        v = text(li)[len(text(st)):].strip() if st else text(li)
        checks.append((k, v))
    ifr = m.find("iframe")
    map_src = ifr["src"] if ifr else ""

    media = f'<img src="{ctx.asset(area["img"])}" alt="{esc(area["title"])}" width="1200" height="800"><span class="code code-xl">{area["code"]}</span>'
    body = page_hero(ctx, esc(label.title() if label.isupper() else label), h1, esc(sub),
                     [("Service areas", "/areas/"), (area["title"], None)],
                     btn_row(ctx, book), media)
    nb = "".join(
        f'<div class="nb"><h3>{esc(g)}</h3><ul>{"".join(f"<li>{esc(x)}</li>" for x in items)}</ul></div>'
        for g, items in groups)
    spec = "".join(f'<li><span class="spec-k">{esc(k)}</span><span>{esc(v)}</span></li>' for k, v in checks)
    body += f"""
<section class="sect">
  <div class="wrap two two-wide">
    <div>
      {sec_head("01", "Local service", esc(h2))}
      <div class="prose-s"><p>{esc(para)}</p></div>
      <div class="nbs">{nb}</div>
    </div>
    <div>
      <p class="kick">{esc(aside_h)}</p>
      <ul class="speclist">{spec}</ul>
    </div>
  </div>
</section>
<section class="sect sect-paper2">
  <div class="wrap">
    {sec_head("02", "Service map", f"{esc(area['title'].split(',')[0])} <em>coverage.</em>", "Our primary service zones. Just outside the line? Call and ask.")}
    <div class="map"><iframe src="{esc(map_src)}" title="{esc(area['title'])} service area map" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
  </div>
</section>
<section class="sect">
  <div class="wrap">
    {sec_head("03", "Also nearby", "Other <em>areas.</em>")}
    {area_board(ctx, current=slug, compact=True)}
  </div>
</section>
{closing(ctx, esc(label.title() if label.isupper() else label), h1, esc(sub), book)}
"""
    write(f"areas/{slug}/", head(ctx, t, d, "p-area") + header(ctx, "areas") + body + footer(ctx))


# ==========================================================================
# ARTICLES
# ==========================================================================
def reading_time(words):
    return max(2, math.ceil(words / 220))


def page_articles():
    ctx = Ctx("articles/")
    t, d = meta_of("articles/index.html")
    feat = ARTICLES[0]
    rest = ARTICLES[1:]
    body = page_hero(ctx, "Field notes", "Dryer vent safety, <em>written down.</em>",
                     "Guides to protect your home from fire hazards, save on energy bills, and extend the life of your clothes dryer.",
                     [("Articles", None)], "", "", "ph-light")
    lis = []
    for i, a in enumerate(rest, 2):
        lis.append(f"""<a class="art" href="{ctx.link(a['href'])}">
  <figure><img src="{ctx.asset(a['img'])}" alt="" loading="lazy" decoding="async" width="600" height="400"></figure>
  <p class="art-meta"><span>No. {i:02d}</span><span>{fmt_date(a['date'])}</span></p>
  <h2>{esc(a['title'])}</h2>
  <p>{esc(a['desc'])}</p>
</a>""")
    body += f"""
<section class="sect sect-first">
  <div class="wrap">
    <a class="art-feat" href="{ctx.link(feat['href'])}">
      <figure><img src="{ctx.asset(feat['img'])}" alt="{esc(feat['alt'])}" width="1200" height="800"></figure>
      <div>
        <p class="art-meta"><span>No. 01</span><span>Start here</span><span>{fmt_date(feat['date'])}</span></p>
        <h2>{esc(feat['title'])}</h2>
        <p>{esc(feat['desc'])}</p>
        <span class="link-more">Read the article {ICON['arrow']}</span>
      </div>
    </a>
    <div class="arts">{''.join(lis)}</div>
  </div>
</section>
{closing(ctx, "Book your visit", "Reading about it is <em>step one.</em>", "Step two is a clean vent. Book online, or call to talk it through.")}
"""
    write("articles/", head(ctx, t, d, "p-articles") + header(ctx, "articles") + body + footer(ctx))


def page_article(art, idx):
    slug = art["slug"]
    ctx = Ctx(f"articles/{slug}/")
    path = f"articles/{slug}/index.html"
    t, d = meta_of(path)
    s = soup(path)
    m = s.main
    hero = m.select_one(".articles-hero")
    h1 = em_title(hero.find("h1"))
    ps = hero.find_all("p")
    lede = text(ps[1]) if len(ps) > 1 else ""
    a = m.find("article")
    # pull out the related links and the old cta box
    related = a.select_one(".related-articles")
    rel_links = [(x.get("href"), text(x)) for x in related.find_all("a")] if related else []
    if related:
        related.decompose()
    cta = a.select_one(".cta-box")
    cta_h = text(cta.find("h3")) if cta else ""
    cta_p = text(cta.find("p")) if cta else ""
    if cta:
        cta.decompose()
    final = m.select_one(".articles-final")
    fin_h = em_title(final.find("h2")) if final else ""
    fin_p = text(final.select_one("p.muted")) if final else ""
    fix_fragment(a, ctx)
    # figures with captions from alt text
    for img in a.find_all("img"):
        fig = s.new_tag("figure")
        fig["class"] = "fig"
        img.wrap(fig)
        cap = s.new_tag("figcaption")
        cap.string = img.get("alt", "")
        fig.append(cap)
    for box in a.select(".tip-box, .warning-box"):
        kind = "warn" if "warning-box" in box["class"] else "tip"
        box["class"] = ["note", "note-" + kind]
        lab = s.new_tag("span")
        lab["class"] = "note-k"
        lab.string = "Warning" if kind == "warn" else "Field note"
        box.insert(0, lab)
    toc = []
    for i, h in enumerate(a.find_all("h2"), 1):
        h["id"] = f"s{i}"
        toc.append(f'<li><a href="#s{i}"><span>{i:02d}</span>{esc(text(h))}</a></li>')
    words = len(text(a).split())
    body_html = inner(a)
    first_img = ""
    # first figure becomes the lead image
    fm = re.match(r"\s*(<figure class=\"fig\">.*?</figure>)", body_html, re.S)
    if fm:
        first_img = fm.group(1).replace('class="fig"', 'class="fig fig-lead"')
        body_html = body_html[fm.end():]
    rel = "".join(f'<li><a href="{ctx.link(h)}">{esc(tx)}{ICON["arrow"]}</a></li>' for h, tx in rel_links)
    nxt = ARTICLES[(idx + 1) % len(ARTICLES)]
    body = f"""
<section class="ah">
  <div class="wrap ah-in">
    {crumbs(ctx, [("Articles", "/articles/"), (f"No. {idx+1:02d}", None)])}
    <p class="art-meta"><span>Field note No. {idx+1:02d}</span><span>{fmt_date(art['date'])}</span><span>{reading_time(words)} min read</span></p>
    <h1>{h1}</h1>
    <p class="ah-lede">{esc(lede)}</p>
  </div>
</section>
<div class="wrap">{first_img}</div>
<section class="sect sect-article">
  <div class="wrap art-l">
    <aside class="art-side">
      <div class="art-side-in">
        <p class="kick">In this article</p>
        <ol class="toc">{''.join(toc)}</ol>
        <div class="side-book">
          <p><b>{esc(cta_h)}</b></p>
          <a class="btn btn-signal btn-block" href="{ctx.link('/booking/')}">Book a visit {ICON['arrow']}</a>
          <a class="link-call" href="{TEL}">{ICON['phone']} {PHONE}</a>
        </div>
      </div>
    </aside>
    <article class="prose">
      {body_html}
      <div class="art-cta">
        <p class="kick">{esc(cta_h)}</p>
        <p>{esc(cta_p)}</p>
        <a class="btn btn-signal" href="{ctx.link('/booking/')}">Book a visit {ICON['arrow']}</a>
      </div>
      <div class="art-rel">
        <p class="kick">Keep reading</p>
        <ul>{rel}</ul>
      </div>
    </article>
  </div>
</section>
<section class="sect sect-paper2 sect-tight">
  <div class="wrap">
    <a class="next-art" href="{ctx.link(nxt['href'])}">
      <span class="kick">Next field note</span>
      <b>{esc(nxt['title'])}</b>
      {ICON['arrow']}
    </a>
  </div>
</section>
{closing(ctx, "Book your visit", fin_h, esc(fin_p))}
"""
    write(f"articles/{slug}/", head(ctx, t, d, "p-article") + header(ctx, "articles") + body + footer(ctx))


# ==========================================================================
# THANKS, 404
# ==========================================================================
def page_thanks():
    ctx = Ctx("thanks/")
    t, d = meta_of("thanks/index.html")
    body = f"""
<section class="ph ph-thanks">
  <div class="wrap ph-grid">
    <div class="ph-copy">
      <p class="stamp" aria-hidden="true"><span>Received</span></p>
      <p class="kick on-dark">Thank you</p>
      <h1>Your visit is <em>booked.</em></h1>
      <p class="lede">Your appointment request has been received and your time slot is reserved. A confirmation is on its way to you, and we will reach out first if we need any extra details before the visit.</p>
    </div>
  </div>
</section>
<section class="sect">
  <div class="wrap">
    {sec_head("01", "What happens next", "Three steps to a dryer that <em>runs right.</em>")}
    <ol class="run run-3">
      <li><span class="run-n">01</span><b>Check your messages</b><p>A confirmation with your appointment details is on its way by text and email. Keep it handy for the day of the visit.</p></li>
      <li><span class="run-n">02</span><b>We remind you</b><p>You get a reminder before your appointment, and another heads up when your technician is on the way to your home.</p></li>
      <li><span class="run-n">03</span><b>We handle the rest</b><p>Your technician arrives with everything needed to clean, repair or install your dryer vent, and walks you through the results before leaving.</p></li>
    </ol>
  </div>
</section>
<section class="sect sect-paper2">
  <div class="wrap two">
    <div>
      {sec_head("02", "Before we arrive", "A few things <em>that help.</em>", "A little preparation makes the visit faster and smoother.")}
    </div>
    <ul class="speclist">
      <li><span class="spec-k">Clear the path</span><span>Make sure we can reach the back of the dryer and move it safely if needed.</span></li>
      <li><span class="spec-k">Know your vent exit</span><span>If you know where the vent leaves the house, point it out when we arrive. If not, we will find it.</span></li>
      <li><span class="spec-k">Keep pets comfortable</span><span>The dryer will be moved and the vent run tested, so a quiet room for pets helps everyone.</span></li>
    </ul>
  </div>
</section>
<section class="sect">
  <div class="wrap rate">
    <div>
      <p class="kick">Need to change something?</p>
      <h2>No problem. <em>Call us.</em></h2>
      <p>If you need a different time or have a question about your visit, call and we will sort it out.</p>
    </div>
    <a class="btn btn-ink btn-lg" href="{TEL}">{ICON['phone']} {PHONE}</a>
  </div>
</section>
"""
    write("thanks/", head(ctx, t, d, "p-thanks") + header(ctx, "") + body + footer(ctx, mobile_bar=False))


def page_404():
    ctx = Ctx("404")
    t, d = meta_of("404.html")
    links = [("/", "Home"), ("/services/", "Services"), ("/gallery/", "Gallery"), ("/reviews/", "Reviews"),
             ("/faq/", "FAQ"), ("/articles/", "Articles"), ("/areas/", "Service areas"), ("/about/", "About"), ("/contact/", "Contact")]
    lk = "".join(f'<li><a href="{ctx.link(h)}"><span>{i:02d}</span>{l}{ICON["arrow"]}</a></li>' for i, (h, l) in enumerate(links, 1))
    body = f"""
<section class="ph ph-404">
  <div class="wrap ph-grid">
    <div class="ph-copy">
      <p class="kick on-dark">Error 404 · Page not found</p>
      <h1>This page took a <em>wrong turn.</em></h1>
      <p class="lede">The page you are looking for does not exist, or it has moved. Like a blocked vent, it is not letting anything through, so let us point you back to clear airflow.</p>
      <div class="acts"><a class="btn btn-signal" href="{ctx.link('/')}">Back to home {ICON['arrow']}</a><a class="link-call on-dark" href="{ctx.link('/services/')}">View services</a></div>
    </div>
    <div class="ph-media ph-media-404" aria-hidden="true">
      <svg viewBox="0 0 400 300"><path d="M20 150h120a30 30 0 0 1 30 30v40" fill="none" stroke="currentColor" stroke-width="22"/><path d="M230 220v-40a30 30 0 0 1 30-30h120" fill="none" stroke="currentColor" stroke-width="22" opacity=".35"/><circle cx="200" cy="232" r="9" fill="var(--signal)"/><text x="20" y="80" class="t404">404</text></svg>
    </div>
  </div>
</section>
<section class="sect">
  <div class="wrap two">
    <div>{sec_head("—", "Popular pages", "Most people find it <em>here.</em>")}</div>
    <ol class="linklist">{lk}</ol>
  </div>
</section>
{closing(ctx, "Book your visit", "Skip the search, <em>book the visit.</em>", "If you landed here looking to get your dryer vent taken care of, you're one tap away.")}
"""
    write("404", head(ctx, t, d, "p-404") + header(ctx, "") + body + footer(ctx))


# ==========================================================================
# DEMO INDEX OF ALL PAGES
# ==========================================================================
def page_map():
    ctx = Ctx("pages")
    groups = [
        ("Main pages", [("/", "Home"), ("/services/", "Services"), ("/gallery/", "Gallery"), ("/reviews/", "Reviews"),
                        ("/faq/", "FAQ"), ("/articles/", "Articles"), ("/areas/", "Service areas"),
                        ("/booking/", "Book online"), ("/about/", "About"), ("/contact/", "Contact"),
                        ("/thanks/", "Thanks (after booking)")]),
        ("Services", [(s["href"], s["title"]) for s in SERVICES]),
        ("Service areas", [(a["href"], a["title"]) for a in AREAS]),
        ("Articles", [(a["href"], a["title"]) for a in ARTICLES]),
    ]
    out = ""
    total = 1
    for g, items in groups:
        total += len(items)
        lis = "".join(f'<li><a href="{ctx.link(h)}"><span>{i:02d}</span>{esc(l)}</a></li>' for i, (h, l) in enumerate(items, 1))
        out += f'<div class="pm-g"><h2>{g} <small>{len(items)}</small></h2><ol>{lis}</ol></div>'
    out += f'<div class="pm-g"><h2>Other <small>1</small></h2><ol><li><a href="{ctx.own("404.html")}"><span>01</span>Not found (404)</a></li></ol></div>'
    body = f"""
<section class="ph">
  <div class="wrap ph-grid"><div class="ph-copy">
    <p class="kick on-dark">Design demo · not the live site</p>
    <h1>Every page, <em>redesigned.</em></h1>
    <p class="lede">{total} pages in the "From dryer to daylight" concept. All text and photos come from the live site; only the design is new.</p>
  </div></div>
</section>
<section class="sect"><div class="wrap pm">{out}</div></section>
"""
    write("pages", head(ctx, "All pages | Design demo", "Index of every page in the design demo.", "p-map") + header(ctx, "") + body + footer(ctx))


page_home()
page_services()
for s_ in SERVICES:
    page_service(s_)
page_gallery()
page_reviews()
page_faq()
page_about()
page_booking()
page_contact()
page_areas()
for a_ in AREAS:
    page_area(a_)
page_articles()
for i_, a_ in enumerate(ARTICLES):
    page_article(a_, i_)
page_thanks()
page_404()
page_map()
print(f"Built {len(BUILT)} pages")
