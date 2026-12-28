# 13 · POSTER: design system

The site is a series of posters in the International Typographic Style. One grotesque, three flat colours, a visible
twelve-column grid, flush-left type, and the business's real figures set as the largest things on the page.
Nothing is rounded, nothing is shadowed, nothing is centred.

## 1. Colour (three fields, strict roles)

| token | value | role |
|---|---|---|
| `--signal` | `#ff4b14` | the signal field; rules, numerals and hover states on black |
| `--black` | `#0d0d0d` | the black field; all type on signal and on paper |
| `--paper` | `#f3f0e8` | the paper field; all type on black; the logo plate |
| `--signal-ink` | `#e83e0b` | orange *type* on paper (display sizes only, 3.6:1) |
| `--signal-tone` | `#ea3f0b` | tone-on-tone numerals that run behind text on a signal field |
| `--black-tone` | `#1f1f1e` | tone-on-tone numerals behind text on a black field |
| `--grey-p` / `--grey-b` | `#55534d` / `#a9a69f` | secondary text on paper / on black. On signal there is no grey: only black |

Every band of the page is a `.field` with one modifier: `field--signal`, `field--paper`, `field--black`.
The modifier sets `--bg --fg --line --soft --muted --accent` and the button colours, so every component inside
recolours itself. Never put paper-coloured text on signal (2.9:1) and never use orange for small text on paper.

Homepage rhythm, a strict triad repeated three times:
signal (hero) · paper (services) · black (before/after) · signal (process) · paper (about) · black (reviews) ·
signal (areas) · paper (questions) · black (closing) · paper (footer, the colophon).

Inner pages open on the field of their section: services signal, areas black, articles paper, gallery and reviews black,
about / faq / contact paper, booking and thanks signal, 404 black. `layout(..., top='signal'|'black'|'paper')` colours the header to match.

## 2. Type: Schibsted Grotesk only (variable, 400 to 900)

| role | size | weight | tracking | leading |
|---|---|---|---|---|
| giant numeral `.num` | up to `30vw` (hero row `11.2vw`, phone rows `26vw`) | 900 | -0.04em | 0.8 |
| poster h1 (home) | `clamp(3.4rem, min(8.35vw, 15vh), 10.5rem)`, phone `17.4vw` | 800 | -0.035em | 0.88 |
| d1: section titles, inner h1 | `clamp(2.6rem, 6.6vw, 7.9rem)` | 800 | -0.035em | 0.92 |
| d2: list rows, area names, big quote | `clamp(2rem, 5vw, 6rem)` | 800 | -0.03em | 0.98 |
| d3: step titles, questions, h3 | `clamp(1.4rem, 2.3vw, 2.6rem)` | 700 | -0.02em | 1.08 |
| lead | `clamp(1.2rem, 1.55vw, 1.6rem)` | 500 | -0.01em | 1.28 |
| body | `1.0625rem` (17px; never under 16px) | 400 | 0 | 1.5 |
| label / nav / caption | `0.9375rem`, `0.875rem` minimum (14px) | 500 to 600 | 0 | 1.3 |

Sentence case everywhere, no all-caps labels, no letter-spaced eyebrows. Index numbers use tabular figures and a
leading zero (01 to 06). Hierarchy comes from scale and weight (400 against 800/900), never from colour tints.
Measure: text columns are three to four grid columns wide (about 34 to 62 characters), flush left, ragged right.

## 3. Grid and spacing

- Twelve columns from 720px up; four columns on phones. `--margin: clamp(20px, 2.8vw, 56px)`, `--gutter: clamp(12px, 1.7vw, 24px)`.
  `.wrap` gives the margins, `.grid` the columns. Text hangs from a column's left edge.
- `.gridlines` (13 hairlines on the column edges) is printed into a field where the construction should show:
  hero, process, areas, closing. They draw from the top when the field enters the screen.
- Spacing is a multiple of 8. Fields pad `clamp(42px, 9vw, 144px)` top and bottom; head to content `clamp(20px, 4.5vw, 72px)`.
- Rules: `1px` hairlines between rows, a `3px` rule to open a list or a block. No boxes, no cards, no radius, no shadow.
- Vertical labels (`.spine`): 14px, weight 600, turned ninety degrees in the left margin of a field (720px and up).

## 4. Components

1. **Field** `.field` + `.wrap` + optional `.gridlines` and `.spine`. Full-bleed band of one flat colour.
2. **Header and logo plate** `.site-header` / `.plate`. The real logo always sits on a paper plate flush with the top-left
   corner; at the top of the page the plate hangs below the header line like a tag. After 24px of scroll the header
   becomes a compact paper bar with the phone number. Phone: plate, Book, Menu.
3. **Phone menu** `.site-nav` under 1100px: a black full-screen poster, the eight links as a huge flush-left list with
   hairlines, then Book, the phone number and the hours. Opens with a crisp wipe from the top.
4. **Button** `.btn`: a square black (or signal) block made of two modules, label and arrow, split by a hairline.
   Hover swaps the two colours. `.btn--line` is the outlined version (calls), `.more` the text link with a drawn arrow.
5. **Info block** `.info`: label / value rows on hairlines (Call, Hours, Serving). Top right of every poster header.
6. **Figure** `.fig`: a real number as a giant numeral with a small label (`.fig-label`). It counts up once, sits sunk
   into the rule or edge below it, and drifts against the scroll. Used for 2,000+, 103, 2020, 5.0, 12, 18, 1 2 3.
7. **Section head** `.head`: d1 title flush left across the left columns, a narrow lead column at the right.
8. **Index list** `.svc` (home) and `.index` (inner pages): numbered rows in d2 type on hairlines.
   On the homepage it carries the signature cursor photo.
9. **Photo** `.ph`: square-cornered, greyscale with firm contrast. Job, service and van photos turn to their real colour
   on hover / focus / press (`.ph`); atmosphere pictures (areas, articles) turn to an orange duotone (`.ph--duo`).
10. **Diptych** `.dip`: before | after side by side, giant job numeral, previous / next, swipe, arrow keys, a Color switch.
11. **Quote stage** `.quotes`: one huge flush-left quote at a time with previous / next; `.quote-list` shows them all (inner pages).
12. **Bold list** `.areas`: two long lists (New York, New Jersey) in d2 type; a row swaps to black with signal type on hover.
13. **Numbered questions** `.faq`: `<details>` rows with 01, 02, 03, a drawn plus that turns into a minus.
14. **Steps** `.steps`: 1, 2, 3 as 30vw numerals standing on a 3px rule, text hanging under them.
15. **Closing field** `.closing`: black, the h2, then the phone number at full width as one tel link, then Book / WhatsApp.
16. **Footer** `.site-footer`: paper, the logo large, three link columns on a 3px rule, the small Grid switch.

## 5. Motion: crisp, linear or exponential, never a bounce

- `--ease: cubic-bezier(.16, 1, .3, 1)` (expo out) for everything that arrives; `linear` for scroll-linked drift.
  120ms for colour swaps, 240ms for small moves, 600ms for the grid lines and wipes.
- One motion idea: **the poster is being set**. Grid lines draw top to bottom, numerals count up once, giant numerals
  drift a few percent against the scroll (transform only) so a cropped numeral rises out of its edge as you pass.
- No fade-up on sections. Things that change on a visitor's action (photo swap, quote change, job change) wipe with
  `clip-path` in 300 to 400ms.
- Reduce motion: no count-up (final values are in the HTML), no drift, no drawing; the cursor photo docks beside the
  row instead of following; swaps are instant. No JavaScript: everything is visible, the header is not sticky, the
  services list shows its photos inline, the diptych shows job 01, all quotes and answers are readable.
- Nothing runs on a timer. `requestAnimationFrame` loops only run while the pointer is over the services list or while a
  field with drifting numerals is on screen, and stop when the tab is hidden.

## 6. Signature interaction: the cursor photo (services list)

- 720px and up, JavaScript on: the six photos live in one tilted frame (`.svc-frame`, 3:4, greyscale, 1px outline,
  paper mat, caption strip with the row number). At rest it is **docked** small in the empty two-column gap between a
  row's title and its text, on the active row (row 01 first; the row nearest the middle of the screen while you scroll).
- Pointer over a row: the frame leaves the dock, grows, and follows the cursor with a short lag (it never covers the title of the row
  you point at, and changes side when the pointer reaches the description); it leans up to 7 degrees
  with the direction of travel and settles at -3. Entering another row wipes the next photo in. A signal block sits
  offset behind the frame instead of a shadow. Leaving the list sends it back to the dock.
- Keyboard: Tab to a row docks the frame on that row. The whole row is one link.
- Touch and under 720px: no hover. Rows are closed to number and title; the first tap **opens the row with its photo**,
  its text and a "View service" link (one open at a time, the first is open on arrival); a second tap on the title goes to the page.
- Reduce motion: the frame only docks (on hover and focus), no lag, no lean.

Other interactions: numerals (count once, drift); the **Grid** switch (footer, and floating bottom right from 900px once the hero has scrolled;
key `G`) lays the twelve columns over the page; diptych previous / next / swipe / Color; quote previous / next / swipe.

## 7. Phone (under 720px; the CSS sits in block 10b)

Four columns, 20px margins, tight fields (42px padding): the homepage is about nine screens. The h1 breaks into four lines at 17.4vw.
The hero stacks: h1, lead, Book and Call side by side, 2,000+ at full width (27vw) over 103 | 2020, then the van hanging over the
bottom edge of the signal field. The hours are in the menu and the closing field; the van is not repeated in Who We Are, only its two
facts. Services are the tap-to-open list, one line per row. The diptych stays side by side. Steps put the numeral left and the text
right. The two area lists stand side by side with 12 behind them. Footer links in two columns. Every target is at least 44px.
Vertical labels and the floating Grid button are dropped; the Grid switch stays in the footer.

## 8. Rules for whoever continues

- Start every inner page with `page_header(...)`: a field, the breadcrumb, a giant figure or word, the h1 in d1, the lead,
  the info block. Pick the field by section (see 1) and pass the same value to `layout(top=...)`.
- Alternate fields; never put two fields of the same colour next to each other.
- A giant numeral must be a real figure from the content (6, 12, 18, 28, 44, 103, 5.0, 2020, 2,000+, a step or row number).
- Reuse the components above before inventing one. New pieces follow the same grammar: hairline, 3px rule, flush left,
  weight contrast, square corners, colour swap on hover.
