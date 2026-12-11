# Design demo: "From dryer to daylight"

A full redesign of every page of the site, as a **demo only**. Nothing outside
this `demo/` folder was changed, and the live site is untouched.

- 58 pages: home, 9 main pages, 6 services, 12 areas, 28 articles, thanks, 404
  (plus `pages.html`, an index of all of them for reviewing).
- All text, photos, reviews and numbers come from the live pages; only the design is new.
- Demo pages are `noindex`, carry no analytics, and the contact form is not connected.

## Concept
The site is laid out like the vent run itself. Heroes are the inside of the
duct (deep ink), the page opens into warm paper, and the footer is daylight.
Sections are numbered stations on a duct line; labels use a mono face, as on a
job sheet; the closing call to action is a tear-off work order.

Type: Archivo (wide cut for headings), Source Serif 4 italic for the accent
word and long reading, IBM Plex Mono for labels. One signal orange.

## View it
From the repository root: `python3 -m http.server`, then open
`http://localhost:8000/demo/`. Links are relative, so it works from any folder.

## Rebuild
`python3 demo/_build/build.py` (needs `beautifulsoup4`). It reads the live pages
and regenerates every demo page. Styles: `demo/assets/site.css`.
