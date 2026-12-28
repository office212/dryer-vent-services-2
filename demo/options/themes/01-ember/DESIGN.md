# EMBER: the design system

One idea decides everything: **heat**. A clogged vent runs hot, a clear one runs cool. The site is a warm, dark, quiet
room; things that are "restricted" glow ember, things that are "clear" turn cool, and the visitor does the cooling.
Two rules follow from it and hold on every page:

- **Ember is action.** `--ember` is only ever a call to action (Book, the growing underline of the thing you are about
  to click). It never changes. It stays under a tenth of any screen.
- **Thermal is state.** `--thermal` is the colour of instruments (rail, ring, readout, markers). It runs
  ember -> glow -> pale -> cool as things clear. `--cool` appears only where something is clear: the end of the rail,
  the last process step, check marks, the last section marker of a page.

## Colour tokens

| token | value | role |
|---|---|---|
| `--soot` | #14110f | the page |
| `--coal` | #1e1a17 | surfaces: bands, cards, plates on photos, fields |
| `--pit` | #0f0d0b | the footer and the open phone menu |
| `--ash` | #2e2925 | hairlines |
| `--ash-2` | #4a4039 | stronger hairline: field borders, ticks, hovered edges |
| `--bone` | #f2ebe1 | text, the logo plate |
| `--smoke` | #b3a89b | secondary text, labels, resting row titles |
| `--ember` | #ff6a1a | action |
| `--glow` | #ffb347 | highlight: stars, pointer light, the hot end of a line |
| `--cool` | #7fc8d9 | the clear state (rare) |
| `--thermal` | ember..cool | state colour; set by script on `.hero` / `.thermo`, by `--tc` on section markers |

Warm near-black, never #000. No blue-black, no neon, no glass. Photos carry the only other colours.

## Type

Two families, three voices.

- **Display**: Archivo, `font-stretch: 125%`, weight 800 (750 for h2, 700 for row titles), tracking -0.02em, leading 0.96 to 1.
  - home h1 `min(7.6vw, 13.2svh)` capped at 7.75rem; phone 13.4vw (four lines: Expert / Dryer Vent / Cleaning / & Repair)
  - inner h1 `clamp(2.4rem, 5.6vw, 5.25rem)`; h2 `clamp(2rem, 4.4vw, 4rem)`; row titles `clamp(1.5rem, 3.55vw, 3.3rem)`
  - numerals `8.4vw`, a pair (`.numerals--2`) `11.7vw`, phone 20.5vw (pair 10.8vw); the closing phone number fills the measure: `(100vw - 2 * pad) / 8.6`
- **Text**: Archivo at normal width. Body 17px/1.6 (16px on phones), lead 20px/1.5 (18px on phones), weights 400 and 500.
  h3 is Archivo at `font-stretch: 112%`, weight 700, 1.3rem.
- **Labels**: JetBrains Mono 500, 13px, caps, tracking 0.08em, colour smoke. Never under 13px.
  Section labels are numbered: `01 / Services`. The number takes the section's temperature `--tc`: the first section of a
  page is ember and the last is cool, so every page cools as it is read. `layout()` numbers and colours them itself.

## Grid and rhythm

- `.wrap`: max 1400px, side padding `--pad: clamp(20px, 5vw, 80px)`. 12 columns, gap `--gap` (16 to 24px).
- Section padding `--sec: clamp(68px, 8.8vw, 136px)` top and bottom, 48px on phones. Sections are divided by their label row: label, a
  short ticked segment in the section's temperature, then an ash hairline to the right edge.
- Everything left-aligned. Nothing centred. Corners are 2px (machined), circles only for the rail thumb and the ring.
- Spacing steps: 4, 8, 12, 16, 24, 36, 56, 88.
- Bands: most sections sit on soot; the reviews sit on coal; the process sits on `.sec--heat`, a full-bleed coal band
  that is hot at the left and cool at the right (top to bottom on phones). Use the heat band once per page at most.
- `.sec--about`: the van photo runs off the left edge of the screen, heading and check list stand beside it.

## Components (the whole site is built from these)

1. **Shell header** `.site-header`: the real logo on a bone tag that hangs 12px below the bar; nav in Archivo 500 15px;
   phone in mono; `Book` button. Transparent over the top of the page, soot with a hairline once scrolled.
   Under 1120px the nav becomes the phone menu.
2. **Phone menu** `#site-nav.is-open`: full-screen pit sheet, the eight pages as large display rows with hairlines,
   Call and Book at the foot, hours in mono. Escape and the same button close it.
3. **Buttons**: `.btn` (ember fill, soot text, arrow that slides), `.btn--ghost` (hairline, bone text),
   `.btn--sm`; `.more` (text link, mono caps, ember underline that grows from the left).
4. **Section head** `.sec-head`: numbered label row, display h2, optional lead in the right-hand columns.
5. **Thermal compare** `.thermo`: a real before photo; the after photo opens through it as an iris from the middle of
   the duct, edged by a thin ring in `--thermal`; under it the **rail** (ticked scale, CLOGGED at the hot end, CLEAR at
   the cool end, round thumb); a readout plate on the photo (Airflow: Restricted / Clearing / Clear); job counter and
   arrows for the 18 real jobs. Used in the hero (where it also drives the page heat) and wherever before/after appears.
6. **Burner rows** `.burners`: a list of big display titles with hairlines. One row is always open. Numbered rows
   (services, from 960px): title with its description under it, always readable; the photo opens at the right, beside
   them, so an open row has no empty half. Plain rows (areas) and narrow screens: description and photo open together.
   Hovering or focusing another row moves the opening. The open row's index turns ember and an ember underline grows
   along its hairline. On touch the services rows are all open; the area rows get a plus button. Homepage only.
7. **Heat line** `.heatline`: the process on one line that runs ember -> cool, three nodes, mono state label above each
   heading. Vertical on phones. The line draws once when it scrolls in.
8. **Numerals** `.numerals`: real figures as huge display numerals over a mono label and a hairline.
9. **Quote stage** `.stage`: one large review at a time; arrows, drag, swipe and arrow keys; ticks show the position.
   `.reviews` is the plain list form for pages that show all ten.
10. **Questions** `.faq`: `<details>` rows, display question, drawn plus that turns to a minus.
11. **Check list** `.checks`: hairline rows with a drawn cool tick (cool = verified clear).
12. **Light edge** `.lit`: a coal plate whose edge catches a soft ember light that follows the pointer.
13. **Closing band** `.closing`: the page's last heading, the phone number set enormous (it warms under the pointer),
    Book, WhatsApp, hours.
14. **Band header** `.band` (inner pages, `page_header()`): mono breadcrumb, display h1, lead, actions, and the
    **temperature line** `.temp-line` closing the band. Its `cls` sets the layout, see "Inner pages".
15. **Footer** `.site-footer`: pit, four columns, mono headings.
16. Small parts: `.frame` (every photo: 2px corners, ash hairline, slightly lowered saturation), `.embed-note` on a
    `.map-plate` or `.widget-plate`, `.form` fields, `.prose`, `.details` definition rows, `.dock`.

## Inner pages (`inner.css`, loaded on every page but the homepage)

Shared parts:

- **Proof** `.proof` / `proof(ctx, d, start)`: the thermal compare turned sideways. Heading, rail and job buttons at the
  left, photo at the right; the section is the heat host and cools with the photo. `start` picks the first job (each
  service page opens with a job of its own kind: `SERVICE_JOB`).
- **Side index** `.side-index` + `data-spy`: sticky contents on an upright heat line; the current part fills its node.
- **Ladder** `.ladder`: steps as rungs on an upright heat line. **Hob** `.hob`: four reasons, four burner rings; the ring
  under the pointer lights (all lit on touch). **Names** `.names`: links set as a run of large names with slashes.
- `reason()` turns "<strong>Name:</strong> text" into heading and text; `unwidow()` keeps a stray " ?" on its line.

One layout idea per page type:

| page | idea |
|---|---|
| services | `.bank`: six upright burners, one open; the opening follows pointer and focus. Two columns on tablets, one on phones |
| service | tall photo from header to temperature line; sticky index; hob, ladder, proof, names |
| areas | two mosaics of six (one large tile), the New Jersey one mirrored; on phones rows with a small picture |
| area | the place name is the headline (`.h1-place`), street picture off the right edge; places as a field of names; reasons beside the map plate |
| articles | a front page: lead, three cards, rows, second feature, cards, rows (`ART_PLAN`), and "Find an article" |
| article | on coal; contents left, 36.5em measure at 19px/1.7 (18px on phones), figures wider than the text with captions; `.read-line` under the header fills ember to cool while reading |
| about | headline at 9.2vw, van across the screen, first paragraph as a statement, numerals, heat band |
| FAQ | the title stays at the left, eleven questions pass at the right |
| gallery | square grid with four large photos; word buttons narrow it by caption; full-screen lightbox (arrows, swipe, Escape) |
| reviews | 5.0 at 14.5vw; ten reviews on a wall of uneven plates |
| booking | `.book-panel`: one action on a lit plate, call and WhatsApp under it; assurances; steps; included; reviews; proof; questions |
| contact | three direct ways across the first screen; form on a coal plate, errors said field by field |
| thank you | the only page that is cool from the first pixel: cool haze, open rings |
| 404 | the zero is a clogged duct; the rail clears it |

## Photos

Real job photos only, always in a `.frame`. One treatment: `saturate(.9) contrast(1.04)`; a before photo in the compare
is graded a little warm, an after photo is left neutral. Portrait photos are cropped with `object-fit: cover`, never
stretched. Area and article pictures stay small.

## Motion

Slow and thermal. Things glow in and settle; nothing flies, nothing loops.

- Easing `--ease: cubic-bezier(.2,.7,.2,1)`; durations 0.5 to 1.2s. Only transform and opacity, except the opening rows.
- **Thermal lag**: the iris follows the hand at once, but heat (haze, `--thermal`, the readout word) follows about a
  second behind, the way metal cools.
- Reveal `.rv`: 14px rise and fade, once, only on section heads and a few large blocks. Hidden only under `html.js`
  and only when motion is allowed.
- Pointer light: card edges and row hairlines catch a small ember light under the pointer (fine pointers only).
- Reduce motion: no intro, no lag, no reveal, no drift; every control still works, instantly.
- Nothing runs when it is off screen: there are no loops, only short `requestAnimationFrame` runs while a hand is on
  a control. The hero intro waits until the hero is visible.

## The signature interaction

`.hero` holds two custom properties: `--pos` (0 clogged .. 1 clear) and `--heat` (1 .. 0).

- Dragging the rail thumb (or dragging outward on the photo itself, or the arrow keys on the focused rail) sets `--pos`.
  The after photo opens as an iris (`clip-path: circle()`), the ring follows its edge.
- `--heat` trails behind. It drives: two ember hazes (radial gradients, opacity and transform only) that sink and fade;
  a cool wash and a cool haze that fade in; `--thermal` (ring, thumb, readout, trust ticks); and the readout word.
- On load it plays once: 0 to about a third, slowly, then rests there. Any touch cancels it.
- Without JavaScript the photo rests half open and the rail is not shown. With reduce motion it is a plain, instant slider.
- The Book button stays ember throughout: when the screen has cooled it is the one warm thing left.

## Phone

- Header 60px: logo tag, a round Call button, `Menu`.
- Hero: four-line headline at 13.4vw, intro, Book and Call side by side, then the photo (full width, 5:4)
  with the rail under it, all inside the first screen of a 390 x 844 phone; the trust facts follow. The rail thumb is 44px; the photo takes horizontal drags and lets vertical scrolling through.
- A two-button dock (Call / Book) slides up from the bottom once the hero buttons have scrolled away, and steps aside
  at the closing band. The demo flag sits above it.
- Burner rows: services all open (photo beside the description); areas closed with a plus button, one open at a time.
- Heat line turns vertical; the homepage pair stays side by side, longer sets stack; the quote stage swipes; the closing phone number still fills the width.
- Tap targets 44px or more. Nothing depends on hover.

## For whoever continues

`theme.py` helpers: `layout`, `page_header` (band), `sec_head`, `section`, `burner_list`, `thermo`, `proof`, `step_list`,
`ladder`, `reason`, `name_links`, `stat_list`, `check_list`, `faq_list`, `review_stage`, `review_list`, `area_groups`, `cta`
(closing band), `book_link`, `call_link`, `more_link`, `out_link`, `crumbs`. Compose pages from these; add a class, not a new look.
Section numbers and their temperatures are filled in by `layout()` from the `[[SEC]]` / `[[NUM]]` tokens that `sec_label()` prints.
