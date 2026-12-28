# LINT: the design system

One idea: the site is made of laundry-room materials. Warm white cotton is the page, linen is the panel, woven care labels carry
information, thread draws the lines, pinked swatches carry the reviews, and lint is the one thing that moves: the visitor blows it away.
After the first screen everything is calm, airy and still.

Two shape rules hold everywhere. Rectangles with almost square corners are labels (things you read). Round things are things you
touch (buttons, slider handle, menu button, porthole photos, the airflow dot).

## Colour tokens (style.css `:root`)

| token | value | role |
|---|---|---|
| `--white` | #faf7f2 | the page |
| `--paper` | #fffdf9 | face of a care label, form fields |
| `--linen` | #efe8dc | alternate sections, panels, footer |
| `--linen-2` | #e2d9c8 | edges and folds on linen, hairlines |
| `--lint` | #a8a096 | decoration only: stitches on light grounds, rules, lint |
| `--lint-2` | #7d766d | large secondary type and icons only (4.2:1 on white) |
| `--muted` | #655f57 | small secondary text (passes AA on white, linen and mint) |
| `--teal` | #0e4d4a | headings, links, symbols, dark sections |
| `--teal-2` | #0a3b39 | pressed/hover teal, deep edge of dark sections |
| `--mint` | #bfe3d6 | highlight: the Clear state, focus rings, one swatch tone, thread on teal |
| `--orange` | #f07f2e | calls to action only. Text on orange is always `--ink` (white fails AA) |
| `--orange-2` | #de6c1b | hover on orange |
| `--ink` | #1c1a18 | body text |

Sections alternate white, linen and (twice per page at most) teal. Classes: `.section`, `.section.tone-linen`, `.section.tone-teal`.
Linen surfaces carry a faint woven texture (`--weave`, two crossed 1px gradients). No other gradients, no glows, no glass.

## Type

- **Fraunces** (variable, served with SOFT pinned at 100; optical size automatic) for h1 to h3, big numerals and quotes.
  Weight 380 for display, 460 for h3. The italic is the accent: one whole line of a headline, numerals of steps, the tagline.
- **Figtree** 400/500/600/700 for text and interface.

| role | size | line | tracking |
|---|---|---|---|
| h1 home `.hero h1` | clamp(2.875rem, 1rem + 6.6vw, 6.5rem) | .96 | -.022em |
| h1 inner `.page-header h1` | clamp(2.5rem, 1.3rem + 4.4vw, 5rem) | 1 | -.02em |
| h2 | clamp(2.125rem, 1.3rem + 3.2vw, 4rem) | 1.02 | -.018em |
| h3 | clamp(1.375rem, 1.2rem + .6vw, 1.75rem) | 1.15 | -.01em |
| lead `.lead` | clamp(1.125rem, 1.05rem + .4vw, 1.3125rem) | 1.5 | 0 |
| body | 1.0625rem (16.5px under 700px) | 1.6 | 0 |
| small `.note` | .9375rem | 1.5 | 0 |
| label caps `.caps` | .8125rem (13px, the floor), Figtree 600, uppercase | 1.3 | .09em |

Label caps are the voice of a care label: they appear only on labels and tags (never as an eyebrow over a heading).
Numbers use `font-variant-numeric: tabular-nums lining-nums` wherever they sit in a row.

## Grid and rhythm

- `.wrap`: 12 columns, max 1280px, column gap 24px (16px on phones), page margin `--gutter` = clamp(20px, 5vw, 72px).
- 8px base. Space tokens `--s1` 4, `--s2` 8, `--s3` 12, `--s4` 16, `--s5` 24, `--s6` 32, `--s7` 48, `--s8` 64, `--s9` 96, `--s10` 128.
- Section padding `--sec` = clamp(72px, 9vw, 144px). Section head: h2 on columns 1 to 7, lead on 8 to 12, bottom aligned
  (`.section-head`); on phones they stack.
- Left aligned throughout. Nothing is centred except the closing band.
- Radius: 3px labels, 6px photos, 999px round things. Shadows only under labels and swatches (soft, warm, short).

## Components

1. **Button** `.button`: 56px pill, orange, ink text, arrow that slides 4px on hover. `.button.small` 44px. `.button.ghost` teal
   outline. On teal sections the ghost is warm white. `.more`: text link with a thread underline that draws on hover.
   `.phone-link`: Fraunces number with a small round phone glyph.
2. **Care label** `.care-label`: paper face, 3px corners, a folded top edge with a stitch line (`.care-label::before`), a drawn
   symbol, Fraunces title, text, a caps line at the bottom. Used for the six services (`.big`: half photo), and as the information panel on inner pages
   (`.care-label.panel`: details, zones, aside box, embed note). Hover: it swings 1.2deg from its seam.
3. **Care symbols** `SYM[...]` in theme.py: 48px grid, 2px stroke, round joins, built from the laundry grammar (square, circle in a
   square, bars, dots, cross-out). One per service; `check`, `plus`, `phone`, `star`, `stitch-x` in the same hand.
4. **Swatch** `.swatch`: a fabric sample. Pinked (zigzag) edges cut with a CSS mask, tones `.t-linen .t-mint .t-paper .t-teal`,
   weave texture, a rotation of under 1.2deg. Used for reviews.
5. **Stitched label** `.stitched`: a woven name tape: paper ground, an inner dashed stitch in teal thread that turns orange on
   hover. Used for the twelve areas, for Before/After tags, crumbs and small chips.
6. **Thread** `.thread`: a thin teal line (SVG, non-scaling 1.5px stroke). In the process it starts as a tangle and ends straight,
   and it draws itself once when it scrolls into view. `--stitch-h` / `--stitch-v` are the dashed (sewn) versions for seams.
7. **Photo**: `.frame` (6px radius, hairline, object-fit cover, one crop per context: 4:5 for job photos, 3:2 for the van) and
   `.porthole` (circle, for small photos). A photo may carry one `.tag` (a small stitched label) in a corner. No other treatments.
8. **Before/after** `.ba`: 4:5 frame, the divider is a sewn seam, the handle is a 56px round button; Before and After are tags;
   round previous/next buttons and a counter in Fraunces italic. The homepage adds `.ba-picks`: six round portholes that jump to a
   job (`job_picker`), and opens on the clearest pair (`before_after(..., pairs=[...])`, same 18 jobs, another order).
9. **Airflow indicator** `.airflow`: three words (Blocked, Flowing, Clear) on a thread with one dot that travels; a text button
   beside it (Blow it clear / Clog it again). Words only, never numbers.
10. **Questions** `.faq`: details/summary, Fraunces question, thread rules, a plus that turns into a minus.
11. **Ribbon** `.ribbon`: a linen band with a stitch along both edges, facts in Fraunces italic, cross-stitches between them.
12. **Steps** `.steps`: three columns on a thread, a ring on the thread for each step, Fraunces italic numeral.
13. **Lists**: `.checks` (thread tick), `.stats` (Fraunces numeral over a caps label), `.spec` rows (dl with a dotted leader)
    for zones, details and ways.
14. **Closing band** `.cta`: teal, pinked top edge, the one centred block: big Fraunces line, Book, Call, WhatsApp.
15. **Shell**: `.site-header` (84px desktop, 68px tablet, 64px phone, aligned to `.wrap`, sticky, paper white, hairline once scrolled), the phone sheet, the
    `.site-footer` (linen, real logo, tagline across the full width in Fraunces italic with orange cross-stitches; three lines on phones).
16. **Page header** `.page-header` for inner pages: crumbs as small stitched text, h1, lead, actions, optional framed photo, and a
    light dusting of lint (`data-lint="dust"`) that drifts off as the page loads.
17. **Form** `.form`: paper fields with a linen edge, 52px tall, mint focus ring with a teal stitch; checkboxes are round.

18. **Washing line** `.washing` (homepage services, `washing_line`): two lines, `[big, small, small]` and `[small, small, big]`. The thread is a
    polyline that bends where labels hang (`LINES` in theme.py, 1000 = width of the wrap); every label hangs by two loops `.cl-tabs`
    and leans with its stretch (`--hang`, `--lean`). Under 1040px the line goes: big labels take the full width, small ones pair up; on
    phones they become compact rows with a porthole and a small symbol badge.
19. **Sheet** `.care-label.sheet` with `.reasons`: one label, four panels divided by stitches. The live "Name: sentence" becomes h3 and text.
20. **Proof band** `proof(ctx, d, pairs, tone)`: before/after for any page. Service pages show only the jobs that match (`SERVICE_PAIRS`).

## Inner pages (each has one idea)

| page | idea |
|---|---|
| Services | one long woven label `.longlabel` with six panels; the sticky photo follows the panel being read; symbols in the header jump to panels |
| Service | photo with a round symbol seal, four-panel sheet of reasons, thread process, matching before/after, symbol list of the others |
| Areas | two sewn panels with six tapes each (porthole, name, line) |
| Area | place names as a sewn sheet, one panel per zone; reasons beside a folded map sheet (`MAP_ART`, shows no streets); other areas |
| Articles | lead + three beside it, then rows, trios and wide linen cards (`ART_KIND`); "Find an article" filters titles and descriptions |
| Article | one 40rem column at 19px/1.7 (18px on phones), contents left, booking label right (both sticky), reading thread under the header |
| About | oversized title, van across the page with a label, first paragraph as a statement beside the figures |
| FAQ | title stays beside the eleven questions |
| Gallery | four blocks of eleven (two large, one tall, eight small; every second block mirrored), before/after between them; lightbox with arrows, swipe, Escape |
| Reviews | giant 5.0, ribbon of figures, wall of ten swatches in balanced columns (`review_wall`) |
| Booking | hanging label with the button, stays in view beside the three steps; reviews are a swipe rail on phones |
| Contact | ways to reach on the left, form as a label; services as symbol tiles; messages appear next to the field |
| Thank you | mint seal with a tick that draws once; tips as swatches |
| 404 | the number is buried in lint: the homepage game again |

## Motion

Soft, floating, short. One easing: `--float` = cubic-bezier(.22, .8, .26, 1). Durations 160 to 520ms.

- The lint is the only thing that moves on its own, and only on the first screen.
- Three scroll moments, each once, each belonging to its component: the thread draws (process), care labels swing in from their
  seam (services), swatches settle (reviews). Nothing else fades up.
- Hover and press answer the hand: label swing, arrow slide, thread underline, seam handle.
- Hidden-for-reveal states exist only under `html.js` (the class is set in the head) and are removed by `.in`.
- Reduce motion: no lint on load, no scroll moments, no transitions over 120ms. Everything is simply in place.

## Phone

- Header: logo, Book, Menu. The menu is a full sheet that unrolls from the top: Fraunces links, Book and the phone number at the
  bottom. Esc and the button close it; focus stays inside; the page behind does not scroll.
- Hero stacks: headline, intro, Book (full width), Call, airflow indicator, photo. The lint is densest on the photo.
- Care labels in one column, compact: symbol and title left, porthole right; reviews become a swipeable rail of swatches with a peek of the next one; the process thread turns
  vertical; areas stack as two sewn panels; all targets 44px or more; nothing depends on hover.

## The signature: blow the lint away (script.js, `Lint`)

- The clean scene is the page itself: h1, intro, Book, Call and a real after photo. A `<canvas>` (2D, `pointer-events: none`,
  `aria-hidden`) is laid over the first screen by the script. No script or reduce motion: no canvas, the screen is clean.
- Lint = sprites drawn once (fine fibres, long threads, specks, fuzzy tufts) in the lint greys and beiges. About 3,400 fibres and
  190 tufts on a desktop, 1,250 and 84 on a phone; pixel ratio capped at 2 (1.5 on phones). Density follows the layout:
  `data-lint-dense` (the photo) is thick, `data-lint-light` (the copy) gets a few stray fibres, `data-lint-none` (logo) none.
- The pointer, a finger (touchmove is passive, the page still scrolls) or the auto gust is a jet of air: fibres inside its radius
  take an impulse away from it and along its movement, fly with drag and a little lift, tumble, fade and are gone. Weak pushes
  only shove lint aside. The jet acts along the whole path between two pointer events, so quick strokes leave no gaps, and lint that
  is still settling can be blown too. Pressing and dragging over the lint does not select text or pick up the photo.
- Slow devices: after a dozen slow frames the canvas drops to pixel ratio 1.
- Once the page scrolls, the header sits above the lint; tufts never land on the header.
- `.airflow` follows the share of lint that is gone: Blocked, then Flowing, then, once about two thirds is gone, one gust sweeps
  the rest away and it reads Clear. The photo (ba15, the bright foil duct) is dimmed while blocked and brightens
  step by step.
- Nobody is stuck: after 4 idle seconds a gust crosses the screen by itself, and again every 7 seconds until it is clear.
  The button does the same on demand (keyboard: Enter or Space), then becomes "Clog it again", which lets fresh lint settle.
- The loop runs only while something is moving and the hero is on screen and the tab is visible.
- Reduce motion: starts clean; "Clog it again" lays still lint; the jet makes fibres fade where they lie; no gusts.
- Inner pages: `data-lint="dust"` on `.page-header` lays about 260 fibres that one gust carries off shortly after load.
