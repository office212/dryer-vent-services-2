# Page templates, v2 "Clean the run". Executed by build.py.

TOPICS = {
    "Fire & safety": ["burning-smell", "warnings", "unattended", "gas", "thermal-fuse", "insurance", "winter-hazards", "exterior-signs", "hot-room"],
    "Energy & clothes": ["energy", "air", "how-often", "clothes-damage", "towels-vs-shirts", "condensation", "dryer-sheets", "lint-trap"],
    "Birds & outside": ["birds", "vent-covers", "summer"],
    "Home & family": ["large-family", "new-dryers", "stacked", "moving", "older-homes", "local-advantage", "diy-trap", "pets"],
}
TOPIC_OF = {s: t for t, ss in TOPICS.items() for s in ss}


def svc_list(ctx, items):
    return '<div class="svl">' + "".join(
        f'<a class="svl-i" href="{ctx.link(s["href"])}"><img src="{ctx.asset(s["img"])}" alt="" loading="lazy" width="600" height="450">'
        f'<span class="svl-t"><b>{esc(s["title"])}</b><span>{esc(s["desc"])}</span></span><span class="rbtn">{ICON["arrow"]}</span></a>'
        for s in items) + "</div>"


def quotes(items, cls=""):
    return f'<div class="qts {cls}">' + "".join(f"""<figure class="qt">
  <p class="stars" aria-label="5 out of 5 stars">★★★★★</p>
  <blockquote>{esc(r['q'])}</blockquote>
  <figcaption><span class="av" aria-hidden="true">{esc(r['name'][:1].upper())}</span><b>{esc(r['name'])}</b><span>Google · {esc(r['when'])}</span></figcaption>
</figure>""" for r in items) + "</div>"


def marquee(items):
    row = "".join(f'<span class="mq-i"><b>★★★★★</b> “{esc(r["q"][:120].rsplit(" ", 1)[0])}…” <i>{esc(r["name"])}</i></span>' for r in items)
    return f'<div class="mq" aria-hidden="true"><div class="mq-in">{row}{row}</div></div>'


def faq_list(items, search=False):
    s = ""
    if search:
        s = f'<label class="srch">{ICON["search"]}<input type="search" placeholder="Search {len(items)} questions, e.g. price, birds, fire" aria-label="Search questions" data-filter=".qa"></label><p class="srch-none" hidden>No question matches that. Call us, we probably know.</p>'
    out = "".join(f"""<details class="qa"{' open' if i == 0 and search else ''}>
  <summary><span class="qa-q">{esc(it['q'])}</span><span class="qa-x">{ICON['plus']}</span></summary>
  <div class="qa-a">{it['body']}</div>
</details>""" for i, it in enumerate(items))
    return s + f'<div class="qas">{out}</div>'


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
  <div><dt>Serving since</dt><dd data-count="2020">2020</dd></div>
  <div><dt>Vent jobs done</dt><dd><span data-count="2000">2,000</span>+</dd></div>
  <div><dt>Google rating</dt><dd>5.0</dd></div>
  <div><dt>Google reviews</dt><dd data-count="101">101</dd></div>
</dl>"""


# ==========================================================================
def page_home():
    ctx = Ctx("")
    t, d = meta_of("index.html")
    home_faq = [
        {"q": "Why is dryer vent cleaning important?", "body": "<p>Cleaning your dryer vent prevents lint buildup, which is the #1 cause of dryer fires. It also helps your clothes dry faster and lowers your energy bills.</p>"},
        {"q": "How often should I clean my dryer vent?", "body": "<p>Experts recommend cleaning your dryer vent at least once a year. Larger families may need it more often.</p>"},
        {"q": "How long does a standard cleaning take?", "body": "<p>A standard cleaning takes about 30–45 minutes. If the vent is long, clogged, damaged, or on a higher floor, it may take longer.</p>"},
    ]
    body = f"""
<section class="hero hero-home">
  <div class="wrap hh">
    <div class="hh-copy">
      <p class="tag tag-d">Staten Island · New York · New Jersey</p>
      <h1>Dryer vent cleaning <em>you can feel.</em></h1>
      <p class="lede">This is the inside of a real, clogged dryer vent. Go ahead: drag across it and clean it. Then let us do the one in your wall.</p>
      {acts(ctx, "Book a cleaning")}
      <ul class="hh-proof"><li><b>5.0</b> on Google</li><li><b>2,000+</b> vents since 2020</li><li><b>Airflow</b> tested before &amp; after</li></ul>
    </div>
    {tunnel(ctx, "home")}
  </div>
  <div class="hero-cap" aria-hidden="true"></div>
</section>

{marquee(REVIEWS)}

<section class="sect">
  <div class="wrap">
    {head2("Quick check", "Is your vent <em>clogged?</em>", "Most homeowners only find out when the dryer starts taking two cycles. Here are the signs we look for.")}
    {checker(ctx)}
  </div>
</section>

<section class="sect sect-ink">
  <div class="wrap">
    {head2("What we work on", "Six services. <em>One duct.</em>", "Tap a point on the drawing to see which service fixes that part of the run.", "h2-d")}
    {anatomy(ctx)}
  </div>
</section>

<section class="sect">
  <div class="wrap">
    {head2("How pricing works", "Build your run. <em>See your price rule.</em>", "A cleaning is priced by the floor the dryer is on and where the vent leaves the house. Nothing else changes it.")}
    {run_builder(ctx)}
  </div>
</section>

<section class="sect sect-steel2">
  <div class="wrap two two-c">
    <div>
      {head2("Real jobs", "Same vent. <em>About forty minutes later.</em>", "Eighteen real jobs, photographed from the same spot before and after. Drag the handle, or pick a job.")}
      <a class="lnk" href="{ctx.link('/gallery/')}">The full gallery {ICON['arrow']}</a>
    </div>
    {compare(ctx)}
  </div>
</section>

<section class="sect sect-ink">
  <div class="wrap">
    {stats(dark=True)}
  </div>
</section>

<section class="sect">
  <div class="wrap">
    <div class="split">{head2("Reviews", "What neighbors <em>wrote.</em>")}<a class="lnk" href="{ctx.link('/reviews/')}">All 101 reviews {ICON['arrow']}</a></div>
    {quotes(REVIEWS[:3], "qts-3")}
  </div>
</section>

<section class="sect sect-steel2">
  <div class="wrap">
    {head2("Where we work", "Every route starts <em>in Staten Island.</em>", "Twelve service areas across New York and New Jersey.")}
    {route_map(ctx)}
  </div>
</section>

<section class="sect">
  <div class="wrap two">
    <div>{head2("Answers", "Short answers.")}<a class="lnk" href="{ctx.link('/faq/')}">Every question {ICON['arrow']}</a></div>
    {faq_list(home_faq)}
  </div>
</section>
"""
    write("", head(ctx, t, d, "p-home") + header(ctx, "home") + body + footer(ctx))


# ==========================================================================
def page_services():
    ctx = Ctx("services/")
    t, d = meta_of("services/index.html")
    body = hero(ctx, "Our services", "Six services. <em>All of them vents.</em>",
                "Expert dryer vent solutions for safety, efficiency, and peace of mind. Tap a part of the duct to find the right one.",
                [("Services", None)], acts(ctx))
    body += f"""
<section class="sect sect-ink sect-flush">
  <div class="wrap">{anatomy(ctx)}</div>
</section>
<section class="sect">
  <div class="wrap">
    {head2("All services", "Pick the job.")}
    {svc_list(ctx, SERVICES)}
  </div>
</section>
<section class="sect sect-steel2">
  <div class="wrap">
    {head2("Not sure?", "Tell us the <em>symptoms.</em>")}
    {checker(ctx)}
  </div>
</section>
<section class="sect">
  <div class="wrap">
    <div class="split">{head2("Customer reviews", "Rated 5 stars <em>on Google.</em>")}<a class="lnk" href="{ctx.link('/reviews/')}">Read all reviews {ICON['arrow']}</a></div>
    {quotes(REVIEWS[3:6], "qts-3")}
  </div>
</section>
"""
    write("services/", head(ctx, t, d, "p-services") + header(ctx, "services") + body + footer(ctx))


def page_service(svc):
    slug = svc["slug"]
    ctx = Ctx(f"services/{slug}/")
    path = f"services/{slug}/index.html"
    t, d = meta_of(path)
    m = soup(path).main
    hero_el = m.select_one(".page-hero")
    eyebrow = text(hero_el.select_one(".svc-sub-eyebrow")) or "Service"
    h1 = text(hero_el.find("h1"))
    lede = text(hero_el.find("p", class_=False)) or text(hero_el.find_all("p")[1])
    secs = m.find_all("section", recursive=False)
    why = secs[1]
    why_h2 = text(why.find("h2"))
    why_ps = [text(p) for p in why.find_all("p")]
    checks = []
    for li in why.select("ul li"):
        st = li.find("strong")
        k = text(st).rstrip(":") if st else ""
        v = text(li)[len(text(st)):].strip() if st else text(li)
        checks.append((k, v))
    img = why.find("img")
    proc = secs[2]
    steps = [(re.sub(r"^\d+\.\s*", "", text(c.find("h3"))), text(c.find("p"))) for c in proc.select(".process-card")]
    cta_h2 = em_title(secs[3].find("h2"))
    media = f'<div class="ring-img"><img src="{ctx.asset(img["src"])}" alt="{esc(img.get("alt",""))}" width="1500" height="2000"></div>'
    body = hero(ctx, esc(eyebrow.title() if eyebrow.isupper() else eyebrow), esc(h1), esc(lede),
                [("Services", "/services/"), (svc["title"], None)], acts(ctx), media)
    cards = "".join(f'<details class="flip"{" open" if i == 0 else ""}><summary><b>{esc(k)}</b>{ICON["plus"]}</summary><p>{esc(v)}</p></details>' for i, (k, v) in enumerate(checks))
    st = "".join(f'<li class="st"><span class="st-n">{i}</span><b>{esc(h)}</b><p>{esc(p)}</p></li>' for i, (h, p) in enumerate(steps, 1))
    others = [x for x in SERVICES if x["slug"] != slug]
    body += f"""
<section class="sect">
  <div class="wrap two">
    <div>{head2("Why it matters", esc(why_h2))}<div class="prose-s">{''.join(f'<p>{esc(p)}</p>' for p in why_ps)}</div></div>
    <div class="flips">{cards}</div>
  </div>
</section>
<section class="sect sect-ink">
  <div class="wrap">
    {head2("On the day", esc(text(proc.find("h2"))), esc(text(proc.find("p"))), "h2-d")}
    <ol class="steps" data-steps>{st}</ol>
  </div>
</section>
<section class="sect">
  <div class="wrap">
    <div class="split">{head2("Related work", "Other services.")}<a class="lnk" href="{ctx.link('/services/')}">All services {ICON['arrow']}</a></div>
    {svc_list(ctx, others)}
  </div>
</section>
{cta_band(ctx, cta_h2, "Book online in a minute, or call and we'll talk it through. Flat pricing, confirmed before we arrive.", "Book this service")}
"""
    write(f"services/{slug}/", head(ctx, t, d, "p-service") + header(ctx, "services") + body + footer(ctx))


# ==========================================================================
def page_gallery():
    ctx = Ctx("gallery/")
    t, d = meta_of("gallery/index.html")
    src = read("gallery/index.html")
    s = soup("gallery/index.html")
    items = []
    for fig in s.select("#grid figure"):
        img = fig.find("img")
        items.append((img["src"].split("/")[-1].rsplit(".", 1)[0], img.get("alt", "")))
    for m_ in re.finditer(r'\{name:"([^"]+)",w:\d+,h:\d+,alt:"([^"]*)"\}', src):
        items.append((m_.group(1), m_.group(2)))

    def cat(alt):
        a = alt.lower()
        if "guard" in a:
            return "guards"
        if any(k in a for k in ("exterior", "siding", "hood", "wall", "roof", "ladder", "brick", "louvered", "window", "downspout")):
            return "outside"
        return "inside"
    counts = {}
    figs = []
    for i, (name, alt) in enumerate(items):
        c = cat(alt)
        counts[c] = counts.get(c, 0) + 1
        figs.append(f'<button type="button" class="g-i" data-c="{c}" data-i="{i}"><img src="{ctx.asset("images/gallery/" + name + ".webp")}" alt="{esc(alt)}" loading="lazy" decoding="async" width="720" height="1559"><span>{esc(alt)}</span></button>')
    chips = (f'<button type="button" class="fchip" aria-pressed="true" data-f="all">All <i>{len(items)}</i></button>'
             f'<button type="button" class="fchip" aria-pressed="false" data-f="inside">Inside the duct <i>{counts.get("inside",0)}</i></button>'
             f'<button type="button" class="fchip" aria-pressed="false" data-f="outside">Outside the house <i>{counts.get("outside",0)}</i></button>'
             f'<button type="button" class="fchip" aria-pressed="false" data-f="guards">Bird guards <i>{counts.get("guards",0)}</i></button>')
    body = hero(ctx, "Our work", "The gallery. <em>Unretouched.</em>",
                "Photos from real visits: inside the duct, behind the dryer and up on the wall outside. Nothing staged.",
                [("Gallery", None)], acts(ctx))
    body += f"""
<section class="sect">
  <div class="wrap two two-c">
    <div>{head2("Before and after", "Pick a job. <em>Drag the line.</em>", "Eighteen jobs, each shot before and after cleaning from the same spot.")}</div>
    {compare(ctx)}
  </div>
</section>
<section class="sect sect-steel2">
  <div class="wrap">
    {head2("On the job", f"{len(items)} photos from the field.", "Filter by where the photo was taken. Tap any photo to open it large.")}
    <div class="fchips" role="group" aria-label="Filter photos" data-target=".g-grid">{chips}</div>
    <div class="g-grid">{''.join(figs)}</div>
  </div>
</section>
<dialog class="lb" aria-label="Photo viewer"><button type="button" class="lb-x rbtn" aria-label="Close">×</button><button type="button" class="lb-p rbtn" aria-label="Previous photo">{ICON['arrow-l']}</button><figure><img alt=""><figcaption></figcaption></figure><button type="button" class="lb-n rbtn" aria-label="Next photo">{ICON['arrow']}</button></dialog>
{cta_band(ctx, "Want yours to look like <em>the after?</em>", "One short form, and we call you to set the time.")}
"""
    write("gallery/", head(ctx, t, d, "p-gallery") + header(ctx, "gallery") + body + footer(ctx))


# ==========================================================================
def page_reviews():
    ctx = Ctx("reviews/")
    t, d = meta_of("reviews/index.html")
    body = hero(ctx, "Customer reviews", "101 reviews. <em>All five stars.</em>",
                "What our customers say about Dryer Vent Services, in their own words, on Google.",
                [("Reviews", None)], acts(ctx))
    body += f"""
{marquee(REVIEWS)}
<section class="sect"><div class="wrap">{stats()}</div></section>
<section class="sect sect-steel2">
  <div class="wrap">
    {head2("Selected reviews", "In their <em>own words.</em>")}
    {quotes(REVIEWS, "qts-wall")}
  </div>
</section>
<section class="sect">
  <div class="wrap">
    {head2("Live from Google", "Every review, <em>as it comes in.</em>", "This feed updates on its own from our Google profile.")}
    <div class="frame"><iframe title="Customer reviews from Google, via Housecall Pro" loading="lazy" src="https://client.housecallpro.com/reviews/widget/93a75d59-cc4b-477a-9c90-d0a5905fd2fa"></iframe></div>
  </div>
</section>
{cta_band(ctx, "Had us over? <em>Tell the next homeowner.</em>", "Two minutes on Google helps a neighbor pick a vent company they can trust.", "Book a visit")}
<section class="sect sect-tight"><div class="wrap center"><a class="pill pill-line pill-lg" href="https://g.page/r/CSb74Pe3W9RVEBE/review" target="_blank" rel="noopener">★ Rate us on Google {ICON['arrow']}</a></div></section>
"""
    write("reviews/", head(ctx, t, d, "p-reviews") + header(ctx, "reviews") + body + footer(ctx))


# ==========================================================================
def page_faq():
    ctx = Ctx("faq/")
    t, d = meta_of("faq/index.html")
    items = faq_items(ctx)
    body = hero(ctx, "Good to know", "Questions, <em>answered plainly.</em>",
                "Answers about cleaning, scheduling, pricing and safety for homes in Staten Island, New York and New Jersey.",
                [("FAQ", None)], acts(ctx))
    body += f"""
<section class="sect">
  <div class="wrap faq-l">
    <aside class="faq-side">
      <h2>Didn't find <em>yours?</em></h2>
      <p>Call, text or WhatsApp. You'll reach the person who does the work.</p>
      <a class="pill pill-line" href="{TEL}">{ICON['phone']} {PHONE}</a>
      <a class="pill pill-line" href="{WA}" target="_blank" rel="noopener">{ICON['wa']} WhatsApp</a>
    </aside>
    <div>{faq_list(items, search=True)}</div>
  </div>
</section>
<section class="sect sect-steel2">
  <div class="wrap">{head2("Pricing, visually", "Build your run.", "The price question, answered by doing it.")}{run_builder(ctx)}</div>
</section>
"""
    write("faq/", head(ctx, t, d, "p-faq") + header(ctx, "faq") + body + footer(ctx))


# ==========================================================================
def page_about():
    ctx = Ctx("about/")
    t, d = meta_of("about/index.html")
    media = f'<div class="ring-img"><img src="{ctx.asset("images/gallery/work-car.webp")}" alt="Dryer Vent Services work van, Staten Island NY" width="1200" height="900"></div>'
    body = hero(ctx, "About us", "Who <em>we are.</em>",
                "A local, owner-operated business serving Staten Island, New York and New Jersey since 2020.",
                [("About", None)], acts(ctx), media)
    ways = ["Owner-operated and local", "Airflow tested before &amp; after every cleaning", "Repairs &amp; full installations, not just cleaning",
            "Upfront, flat-rate pricing, no surprises", "On time, and respectful of your home"]
    body += f"""
<section class="sect">
  <div class="wrap">
    <p class="big-say">Dryer Vent Services is a local, owner-operated business serving Staten Island, New York and New Jersey since <b>2020</b>. Over <b>2,000 jobs</b> later, we've built a reputation for thorough, honest work, and we intend to keep it that way.</p>
    <div class="cols3">
      <p>We specialize exclusively in dryer vent systems: cleaning, repairs and full installations. Because this is all we do, we do it right.</p>
      <p>Every job includes an <b>airflow test before and after</b> the cleaning, so you know the vent is actually clear, not just serviced on paper. We inspect the entire line from the back of the dryer to the exterior exit, and we don't call the job done until airflow confirms it.</p>
      <p>Beyond cleaning, we repair damaged or non-compliant exhaust ducts and install new vent systems from scratch, including proper rigid metal ductwork, transitions and exterior hoods. If your setup needs more than a cleaning, we handle it completely.</p>
    </div>
  </div>
</section>
<section class="sect sect-ink"><div class="wrap">{stats(dark=True)}</div></section>
<section class="sect">
  <div class="wrap two">
    <div>{head2("Why homeowners call us", "The way <em>we work.</em>")}</div>
    <ul class="ticks">{''.join(f'<li>{ICON["check"]}{w}</li>' for w in ways)}</ul>
  </div>
</section>
<section class="sect sect-steel2">
  <div class="wrap two">
    <div>{head2("The details", "Dryer Vent Services")}</div>
    <dl class="kv">
      <div><dt>Hours</dt><dd>Sun–Thu: open 24 hours<br>Fri: until 3:00 PM<br>Sat: from 9:30 PM</dd></div>
      <div><dt>Phone</dt><dd><a href="{TEL}">{PHONE}</a></dd></div>
      <div><dt>Email</dt><dd><a href="mailto:{EMAIL}">{EMAIL}</a></dd></div>
      <div><dt>Serving</dt><dd>Staten Island, New York &amp; New Jersey · <a href="{ctx.link('/areas/')}">all areas</a></dd></div>
    </dl>
  </div>
</section>
"""
    write("about/", head(ctx, t, d, "p-about") + header(ctx, "about") + body + footer(ctx))


# ==========================================================================
def page_booking():
    ctx = Ctx("booking/")
    t, d = meta_of("booking/index.html")
    svc_opts = "".join(f'<label class="chip"><input type="radio" name="bs" value="{esc(s["title"])}"{" checked" if i == 0 else ""}><span>{esc(s["title"])}</span></label>' for i, s in enumerate(SERVICES))
    ticket = f"""<form class="wo" id="wo" onsubmit="return false">
  <p class="wo-h"><span>Work order</span><span class="wo-no">No. ——</span></p>
  <fieldset><legend>What do you need?</legend><div class="chips chips-s">{svc_opts}</div></fieldset>
  <fieldset><legend>Dryer floor</legend><div class="segs">
    <label class="seg"><input type="radio" name="bf" value="Basement" checked><span>Basement</span></label><label class="seg"><input type="radio" name="bf" value="1st floor"><span>1st</span></label><label class="seg"><input type="radio" name="bf" value="2nd floor"><span>2nd</span></label><label class="seg"><input type="radio" name="bf" value="3rd floor"><span>3rd</span></label></div></fieldset>
  <div class="wo-sum" aria-live="polite"><span class="wo-s">Dryer Vent Cleaning</span> · <span class="wo-f">Basement</span></div>
  <button type="button" class="pill pill-hot pill-lg pill-block" data-book>Continue to booking {ICON['arrow']}</button>
  <p class="wo-fine">No date to pick and no payment now. We call you to set the time and confirm the flat price.</p>
</form>"""
    quick = [
        {"q": "How often should I have my dryer vent cleaned?", "body": "<p>Most homes should have the vent cleaned once a year. If you do a lot of laundry, have a large family, or your vent line is long, every six months is the safer choice.</p>"},
        {"q": "Will my house get dirty during the cleaning?", "body": "<p>No. The lint is pulled out through the vent line and collected as we work, and we take care to protect the area around your dryer.</p>"},
        {"q": "How do I pay?", "body": "<p>You pay at the time of service, once the work is done. When we contact you to schedule, we confirm the flat-rate price in advance, so there are no surprises.</p>"},
    ]
    body = hero(ctx, "Book online", "Book your <em>dryer vent cleaning.</em>",
                "Send your information in one short form, and we will contact you right away to schedule a time that works for you.",
                [("Book online", None)],
                f'<p class="rating"><span class="stars">★★★★★</span> Rated 5.0 on Google · 101 reviews</p><div class="acts"><a class="pill pill-ghost" href="{TEL}">{ICON["phone"]} {PHONE}</a><a class="pill pill-ghost" href="{WA}" target="_blank" rel="noopener">{ICON["wa"]} WhatsApp</a></div>',
                ticket, "hero-book")
    body += f"""
<section class="sect">
  <div class="wrap">
    {head2("Simple process", "How it <em>works.</em>")}
    <ol class="steps steps-l" data-steps>
      <li class="st"><span class="st-n">1</span><b>Fill in the short form</b><p>Send us your name, phone number and address. It takes about a minute, and there is no date or time to pick.</p></li>
      <li class="st"><span class="st-n">2</span><b>We contact you right away</b><p>As soon as your information comes in, we contact you to set up an appointment at a time that works for you.</p></li>
      <li class="st"><span class="st-n">3</span><b>We clean, you see the results</b><p>We arrive at the agreed time, clean your vent, and show you your before and after airflow readings.</p></li>
    </ol>
  </div>
</section>
<section class="sect sect-ink">
  <div class="wrap two two-c">
    <div>{head2("Every visit", "What's <em>included.</em>", "Every cleaning visit includes the full service below, at one flat rate.", "h2-d")}
      <ul class="ticks ticks-d">
        <li>{ICON['check']}Full vent line cleaning, from the dryer all the way to the outside vent</li>
        <li>{ICON['check']}Airflow test before and after, with the readings shown to you</li>
        <li>{ICON['check']}Exterior vent cover checked and cleared of lint</li>
        <li>{ICON['check']}Blocked or crushed sections pointed out and explained on the spot</li>
      </ul></div>
    {compare(ctx, "cmp-d")}
  </div>
</section>
{marquee(REVIEWS)}
<section class="sect">
  <div class="wrap">{head2("Testimonials", "What your neighbors <em>say.</em>")}{quotes(REVIEWS[:6], "qts-3")}</div>
</section>
<section class="sect sect-steel2">
  <div class="wrap two"><div>{head2("Answers", "Quick questions.")}</div>{faq_list(quick)}</div>
</section>
<script>window.HCP_SRC = {json.dumps(HCP_SRC)};</script>
"""
    write("booking/", head(ctx, t, d, "p-booking") + header(ctx, "") + body + footer(ctx))


# ==========================================================================
def page_contact():
    ctx = Ctx("contact/")
    t, d = meta_of("contact/index.html")
    body = hero(ctx, "Get in touch", "Contact <em>us.</em>",
                "Questions and quotes that don't need a visit right away. For the fastest answer, call.",
                [("Contact", None)], "")
    body += f"""
<section class="sect">
  <div class="wrap contact">
    <form class="form" id="contactForm" novalidate>
      {head2("Send a message", "Tell us what's <em>going on.</em>")}
      <div class="f-grid">
        <label class="f"><input name="name" type="text" autocomplete="name" required placeholder=" "><span>Full name</span></label>
        <label class="f"><input name="email" type="email" autocomplete="email" required placeholder=" "><span>Email</span></label>
        <label class="f"><input name="phone" type="tel" autocomplete="tel" required placeholder=" "><span>Phone</span></label>
        <label class="f"><input name="phone_confirm" type="tel" required placeholder=" "><span>Confirm phone</span><em class="f-err">Phone numbers don't match</em></label>
        <label class="f"><input name="zip" type="text" inputmode="numeric" required placeholder=" " pattern="\\d{{5}}(-\\d{{4}})?"><span>ZIP code</span><em class="f-err">Five digits, like 10314</em></label>
      </div>
      <fieldset class="f-pick"><legend>Which service do you need?</legend><div class="chips chips-s">
        <label class="chip"><input type="checkbox" name="services[]" value="Cleaning"><span>Dryer vent cleaning</span></label>
        <label class="chip"><input type="checkbox" name="services[]" value="Repair"><span>Repair</span></label>
        <label class="chip"><input type="checkbox" name="services[]" value="Installation"><span>New installation</span></label></div></fieldset>
      <label class="f f-wide"><textarea name="message" rows="4" placeholder=" "></textarea><span>How can we help? (optional)</span></label>
      <div class="f-send"><button class="pill pill-hot pill-lg" type="submit">Send request {ICON['arrow']}</button><span class="f-prog" aria-live="polite">0 of 6 required</span></div>
      <p class="f-demo" role="status" hidden>Demo only: this form is not connected. On the live site it goes to the office, protected by reCAPTCHA.</p>
    </form>
    <aside class="ways">
      <a class="way" href="{TEL}">{ICON['phone']}<b>{PHONE}</b><span>Fastest. Call to schedule or ask anything.</span></a>
      <a class="way" href="mailto:{EMAIL}">{ICON['mail']}<b>{EMAIL}</b><span>We get back to you as soon as we can.</span></a>
      <a class="way" href="{WA}" target="_blank" rel="noopener">{ICON['wa']}<b>WhatsApp Business</b><span>Message us for a quick reply.</span></a>
      <a class="way way-hot" href="{ctx.link('/booking/')}">{ICON['arrow']}<b>Skip the form</b><span>Book directly on our system.</span></a>
    </aside>
  </div>
</section>
"""
    write("contact/", head(ctx, t, d, "p-contact") + header(ctx, "contact") + body + footer(ctx, mobile_bar=False))


# ==========================================================================
def page_areas():
    ctx = Ctx("areas/")
    t, d = meta_of("areas/index.html")
    body = hero(ctx, "Where we work", "Service <em>areas.</em>",
                "Professional dryer vent cleaning, repairs, and installations across New York and New Jersey. Pick a station on the map.",
                [("Service areas", None)], acts(ctx))
    cards = "".join(f"""<a class="area" href="{ctx.link(a['href'])}" data-st="{a['state']}">
  <figure><img src="{ctx.asset(a['img'])}" alt="" loading="lazy" decoding="async" width="800" height="500"><span class="code">{a['code']}</span></figure>
  <b>{esc(a['title'])}</b><span class="area-cty">{esc(a['county'])}</span><p>{esc(a['desc'])}</p></a>""" for a in AREAS)
    body += f"""
<section class="sect sect-steel2"><div class="wrap">{route_map(ctx)}</div></section>
<section class="sect">
  <div class="wrap">
    {head2("All areas", "Twelve areas, <em>two states.</em>")}
    <div class="fchips" role="group" aria-label="Filter areas" data-target=".areas"><button type="button" class="fchip" aria-pressed="true" data-f="all">All <i>12</i></button><button type="button" class="fchip" aria-pressed="false" data-f="NY">New York <i>6</i></button><button type="button" class="fchip" aria-pressed="false" data-f="NJ">New Jersey <i>6</i></button></div>
    <div class="areas">{cards}</div>
  </div>
</section>
{cta_band(ctx, "Not on the list? <em>Call and ask.</em>", "We regularly travel beyond these twelve areas. If you're close, there's a good chance we cover you.")}
"""
    write("areas/", head(ctx, t, d, "p-areas") + header(ctx, "areas") + body + footer(ctx))


def page_area(area):
    slug = area["slug"]
    ctx = Ctx(f"areas/{slug}/")
    path = f"areas/{slug}/index.html"
    t, d = meta_of(path)
    m = soup(path).main
    h = m.select_one(".hero-modern")
    label = text(h.select_one(".section-label"))
    label = label.title() if label.isupper() else label
    h1 = em_title(h.find("h1"))
    sub = text(h.select_one(".hero-sub"))
    book = text(h.select_one(".btn"))
    ms = m.find_all("section", recursive=False)[1]
    h2t = text(ms.find("h2"))
    para = text(ms.select_one("p.muted"))
    groups = [(text(det.find("summary")), [text(sp) for sp in det.select(".nb-content span")]) for det in ms.select("details")]
    aside = ms.select_one(".card")
    checks = []
    for li in aside.select("li"):
        st = li.find("strong")
        checks.append((text(st).rstrip(":") if st else "", text(li)[len(text(st)):].strip() if st else text(li)))
    ifr = m.find("iframe")
    media = f'<div class="ring-img"><img src="{ctx.asset(area["img"])}" alt="{esc(area["title"])}" width="1200" height="800"><span class="code code-xl">{area["code"]}</span></div>'
    body = hero(ctx, esc(label), h1, esc(sub), [("Service areas", "/areas/"), (area["title"], None)], acts(ctx, book), media)
    nb_all = sum(len(x) for _, x in groups)
    nb = "".join(f'<div class="nb"><h3>{esc(g)}</h3><div class="nb-l">{"".join(f"<span>{esc(x)}</span>" for x in xs)}</div></div>' for g, xs in groups)
    cards = "".join(f'<details class="flip"{" open" if i == 0 else ""}><summary><b>{esc(k)}</b>{ICON["plus"]}</summary><p>{esc(v)}</p></details>' for i, (k, v) in enumerate(checks))
    body += f"""
<section class="sect">
  <div class="wrap two">
    <div>{head2("Local service", esc(h2t))}<div class="prose-s"><p>{esc(para)}</p></div></div>
    <div><p class="tag">{esc(text(aside.find('h3')))}</p><div class="flips">{cards}</div></div>
  </div>
</section>
<section class="sect sect-steel2">
  <div class="wrap">
    {head2("Neighborhoods", f"{nb_all} neighborhoods, <em>one van.</em>", "Type to check yours.")}
    <label class="srch">{ICON['search']}<input type="search" placeholder="Your neighborhood" aria-label="Search neighborhoods" data-filter=".nb-l span"></label>
    <p class="srch-none" hidden>Not listed. Call {PHONE}: if you're nearby, we likely cover you.</p>
    <div class="nbs">{nb}</div>
  </div>
</section>
<section class="sect">
  <div class="wrap">
    {head2("Service map", f"{esc(area['title'].split(',')[0])} <em>coverage.</em>")}
    <div class="map"><iframe src="{esc(ifr['src'] if ifr else '')}" title="{esc(area['title'])} service area map" loading="lazy" referrerpolicy="no-referrer-when-downgrade" allowfullscreen></iframe></div>
  </div>
</section>
<section class="sect sect-steel2">
  <div class="wrap">{head2("The network", "Other areas.")}{route_map(ctx, current=slug)}</div>
</section>
{cta_band(ctx, f"Ready when <em>{esc(area['title'].split(',')[0])}</em> is.", "Book online in a minute, or call. Flat pricing, confirmed before we arrive.", book)}
"""
    write(f"areas/{slug}/", head(ctx, t, d, "p-area") + header(ctx, "areas") + body + footer(ctx))


# ==========================================================================
def reading_time(words):
    return max(2, math.ceil(words / 220))


def page_articles():
    ctx = Ctx("articles/")
    t, d = meta_of("articles/index.html")
    chips = f'<button type="button" class="fchip" aria-pressed="true" data-f="all">All <i>{len(ARTICLES)}</i></button>' + "".join(
        f'<button type="button" class="fchip" aria-pressed="false" data-f="{esc(k)}">{esc(k)} <i>{len(v)}</i></button>' for k, v in TOPICS.items())
    cards = "".join(f"""<a class="art" href="{ctx.link(a['href'])}" data-c="{esc(TOPIC_OF.get(a['slug'], ''))}" data-q="{esc((a['title'] + ' ' + a['desc']).lower())}">
  <figure><img src="{ctx.asset(a['img'])}" alt="" loading="lazy" decoding="async" width="600" height="400"></figure>
  <span class="art-k">{esc(TOPIC_OF.get(a['slug'], ''))}</span>
  <b>{esc(a['title'])}</b><p>{esc(a['desc'])}</p></a>""" for a in ARTICLES)
    body = hero(ctx, "Articles", "Dryer vent safety, <em>written down.</em>",
                "Guides to protect your home from fire hazards, save on energy bills, and extend the life of your clothes dryer.",
                [("Articles", None)],
                f'<label class="srch srch-d">{ICON["search"]}<input type="search" placeholder="Search {len(ARTICLES)} articles, e.g. birds, gas, energy" aria-label="Search articles" data-filter=".art"></label>')
    body += f"""
<section class="sect">
  <div class="wrap">
    <div class="fchips" role="group" aria-label="Filter by topic" data-target=".arts">{chips}</div>
    <p class="srch-none" hidden>No article matches. Try "fire", "birds" or "energy".</p>
    <div class="arts">{cards}</div>
  </div>
</section>
"""
    write("articles/", head(ctx, t, d, "p-articles") + header(ctx, "articles") + body + footer(ctx))


def page_article(art, idx):
    slug = art["slug"]
    ctx = Ctx(f"articles/{slug}/")
    path = f"articles/{slug}/index.html"
    t, d = meta_of(path)
    s = soup(path)
    m = s.main
    hero_el = m.select_one(".articles-hero")
    h1 = em_title(hero_el.find("h1"))
    ps = hero_el.find_all("p")
    lede = text(ps[1]) if len(ps) > 1 else ""
    a = m.find("article")
    related = a.select_one(".related-articles")
    rel = [(x.get("href"), text(x)) for x in related.find_all("a")] if related else []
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
    toc = []
    for i, h in enumerate(a.find_all("h2"), 1):
        h["id"] = f"s{i}"
        toc.append(f'<li><a href="#s{i}">{esc(text(h))}</a></li>')
    words = len(text(a).split())
    body_html = inner(a)
    fm = re.match(r"\s*(<figure class=\"fig\">.*?</figure>)", body_html, re.S)
    lead = ""
    if fm:
        lead = fm.group(1).replace('class="fig"', 'class="fig fig-lead"')
        body_html = body_html[fm.end():]
    relh = "".join(f'<a class="rel" href="{ctx.link(h)}">{esc(tx)}{ICON["arrow"]}</a>' for h, tx in rel)
    nxt = ARTICLES[(idx + 1) % len(ARTICLES)]
    body = f"""
<div class="readbar" aria-hidden="true"><i></i></div>
<section class="hero hero-art">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      {crumbs(ctx, [("Articles", "/articles/"), (TOPIC_OF.get(slug, "Article"), None)])}
      <p class="tag tag-d">{esc(TOPIC_OF.get(slug, ''))} · {fmt_date(art['date'])} · {reading_time(words)} min read</p>
      <h1>{h1}</h1>
      <p class="lede">{esc(lede)}</p>
    </div>
    <div class="hero-media">{lead.replace('fig fig-lead', 'fig fig-lead ring-img') if lead else ''}</div>
  </div>
  <div class="hero-cap" aria-hidden="true"></div>
</section>
<section class="sect">
  <div class="wrap art-l">
    <aside class="art-side"><div class="art-side-in">
      <p class="tag">In this article</p>
      <ol class="toc">{''.join(toc)}</ol>
      <a class="pill pill-hot pill-block" href="{ctx.link('/booking/')}">Book a visit {ICON['arrow']}</a>
    </div></aside>
    <article class="prose">
      {body_html}
      <div class="art-cta"><b>{esc(cta_h)}</b><p>{esc(cta_p)}</p><a class="pill pill-hot" href="{ctx.link('/booking/')}">Book a visit {ICON['arrow']}</a></div>
      <div class="rels"><p class="tag">Keep reading</p>{relh}</div>
    </article>
  </div>
</section>
<a class="next-art" href="{ctx.link(nxt['href'])}"><span class="wrap next-art-in"><span class="tag tag-d">Next article</span><b>{esc(nxt['title'])}</b>{ICON['arrow']}</span></a>
{cta_band(ctx, fin_h, esc(fin_p))}
"""
    write(f"articles/{slug}/", head(ctx, t, d, "p-article") + header(ctx, "articles") + body + footer(ctx))


# ==========================================================================
def page_thanks():
    ctx = Ctx("thanks/")
    t, d = meta_of("thanks/index.html")
    body = f"""
<section class="hero hero-thanks">
  <div class="wrap hero-grid">
    <div class="hero-copy">
      <div class="okring" aria-hidden="true">{ICON['check']}</div>
      <p class="tag tag-d">Thank you</p>
      <h1>Your visit is <em>booked.</em></h1>
      <p class="lede">Your appointment request has been received and your time slot is reserved. A confirmation is on its way to you, and we will reach out first if we need any extra details before the visit.</p>
    </div>
  </div>
  <div class="hero-cap" aria-hidden="true"></div>
</section>
<section class="sect">
  <div class="wrap">
    {head2("What happens next", "Three steps to a dryer that <em>runs right.</em>")}
    <ol class="steps steps-l" data-steps>
      <li class="st"><span class="st-n">1</span><b>Check your messages</b><p>A confirmation with your appointment details is on its way by text and email. Keep it handy for the day of the visit.</p></li>
      <li class="st"><span class="st-n">2</span><b>We remind you</b><p>You get a reminder before your appointment, and another heads up when your technician is on the way to your home.</p></li>
      <li class="st"><span class="st-n">3</span><b>We handle the rest</b><p>Your technician arrives with everything needed to clean, repair or install your dryer vent, and walks you through the results before leaving.</p></li>
    </ol>
  </div>
</section>
<section class="sect sect-steel2">
  <div class="wrap two">
    <div>{head2("Before we arrive", "A few things <em>that help.</em>", "Tick them off as you go.")}</div>
    <ul class="todo">
      <li><label><input type="checkbox"><span><b>Clear the path.</b> Make sure we can reach the back of the dryer and move it safely if needed.</span></label></li>
      <li><label><input type="checkbox"><span><b>Know your vent exit.</b> If you know where the vent leaves the house, point it out when we arrive. If not, we will find it.</span></label></li>
      <li><label><input type="checkbox"><span><b>Keep pets comfortable.</b> The dryer will be moved and the vent run tested, so a quiet room for pets helps everyone.</span></label></li>
    </ul>
  </div>
</section>
{cta_band(ctx, "Need to change <em>something?</em>", "If you need a different time or have a question about your visit, call and we will sort it out.", "Book another visit")}
"""
    write("thanks/", head(ctx, t, d, "p-thanks") + header(ctx, "") + body + footer(ctx, mobile_bar=False))


def page_404():
    ctx = Ctx("404")
    t, d = meta_of("404.html")
    links = [("/", "Home"), ("/services/", "Services"), ("/gallery/", "Gallery"), ("/reviews/", "Reviews"),
             ("/faq/", "FAQ"), ("/articles/", "Articles"), ("/areas/", "Service areas"), ("/about/", "About"), ("/contact/", "Contact")]
    lk = "".join(f'<a class="pill pill-line" href="{ctx.link(h)}">{l}</a>' for h, l in links)
    body = f"""
<section class="hero hero-home hero-404">
  <div class="wrap hh">
    <div class="hh-copy">
      <p class="tag tag-d">Error 404 · Page not found</p>
      <h1>This page is <em>clogged.</em></h1>
      <p class="lede">The page you are looking for does not exist, or it has moved. Like a blocked vent, it is not letting anything through. Clean it out, or take one of the routes below.</p>
      <div class="acts"><a class="pill pill-hot pill-lg" href="{ctx.link('/')}">Back to home {ICON['arrow']}</a></div>
    </div>
    {tunnel(ctx, "game")}
  </div>
  <div class="hero-cap" aria-hidden="true"></div>
</section>
<section class="sect"><div class="wrap">{head2("Popular pages", "Most people find it <em>here.</em>")}<div class="pills">{lk}</div></div></section>
"""
    write("404", head(ctx, t, d, "p-404") + header(ctx, "") + body + footer(ctx))


def page_map():
    ctx = Ctx("pages")
    groups = [
        ("Main pages", [("/", "Home"), ("/services/", "Services"), ("/gallery/", "Gallery"), ("/reviews/", "Reviews"),
                        ("/faq/", "FAQ"), ("/articles/", "Articles"), ("/areas/", "Service areas"),
                        ("/booking/", "Book online"), ("/about/", "About"), ("/contact/", "Contact"), ("/thanks/", "Thanks (after booking)")]),
        ("Services", [(s["href"], s["title"]) for s in SERVICES]),
        ("Service areas", [(a["href"], a["title"]) for a in AREAS]),
        ("Articles", [(a["href"], a["title"]) for a in ARTICLES]),
    ]
    out, total = "", 1
    for g, items in groups:
        total += len(items)
        out += f'<div class="pm-g"><h2>{g} <small>{len(items)}</small></h2>' + "".join(f'<a href="{ctx.link(h)}">{esc(l)}</a>' for h, l in items) + "</div>"
    out += f'<div class="pm-g"><h2>Other <small>1</small></h2><a href="{ctx.own("404.html")}">Not found (404), with the unclog game</a></div>'
    body = f"""
<section class="hero"><div class="wrap hero-grid"><div class="hero-copy">
  <p class="tag tag-d">Design demo · not the live site</p>
  <h1>Every page, <em>redesigned.</em></h1>
  <p class="lede">{total} pages in the "Clean the run" concept. All text and photos come from the live site; only the design and the interactive parts are new.</p>
</div></div><div class="hero-cap" aria-hidden="true"></div></section>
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
