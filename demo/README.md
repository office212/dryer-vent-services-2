# Design demo v2: "Clean the run"

A full, interactive redesign of every page of the site, as a **demo only**.
Nothing outside this `demo/` folder was changed, and the live site is untouched.

- 58 pages: home, 9 main pages, 6 services, 12 areas, 28 articles, thanks, 404
  (plus `pages.html`, an index of all of them for reviewing).
- All text, photos, reviews and numbers come from the live pages; only the design
  and the interactive parts are new.
- Demo pages are `noindex`, carry no analytics, and the contact form is not connected.

## Concept
The visitor does the job. The home page opens on the inside of a clogged duct:
drag across it and the lint comes away, the airflow gauge climbs, the duct starts
moving and daylight shows at the far end. Every page keeps that hands-on idea:

| Where | Interactive part |
|---|---|
| Home, 404 | Drag-to-clean duct (canvas). On the 404 it "unclogs" the page |
| Home, Services | Symptom checker: tap what the dryer does, get what we'd check first |
| Home, FAQ | Run builder: pick floor and vent exit, see the flat-price rule drawn on a house |
| Home, Services | Duct anatomy: hotspots on a laundry wall, one per service |
| Home, Gallery, Booking | Before/after slider across 18 real jobs, with thumbnails |
| Home, Areas, each area | Route map from Staten Island to all 12 areas |
| Gallery | Filters (inside / outside / guards) and a full-screen viewer |
| FAQ, Articles, area pages | Live search (questions, articles, neighborhoods); article topic filters |
| Articles | Reading progress, section index that follows you, "next article" |
| Booking | Work-order ticket that fills in as you choose; opens the booking system |
| Contact | Live validation (phone confirm must match), progress count |
| Thanks | Tick-off checklist for the visit |

Look: steel greys, ink and one hot orange; round, duct-like shapes. Type is
Anybody (a variable-width face: wide for headings, condensed for the accent words),
Geist for text and Geist Mono for small labels.

## View it
From the repository root: `python3 -m http.server`, then open
`http://localhost:8000/demo/`. Links are relative, so it works from any folder.

## Rebuild
`python3 demo/_build/build.py` (needs `beautifulsoup4`). It reads the live pages
and regenerates every demo page. Layout and components: `demo/_build/ui.py`;
page templates: `demo/_build/pages.py`; styles: `demo/assets/site.css`;
behaviour: `demo/assets/site.js`.
