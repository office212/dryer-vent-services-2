# CASEBOOK: design system

One idea: the firm's proof is its photographs, so the site is the photographer's working table.
**Film carries the pictures. Paper carries the words. Yellow grease pencil is the hand that points.**
Everything on a page is one of those three things. If a new piece is none of them, it does not belong.

## 1. Colour tokens (style.css `:root`)

| token | value | role |
|---|---|---|
| `--film` | `#0f0f10` | the table: ground of every dark section, header, footer |
| `--carbon` | `#1c1c1f` | film base (strips), raised panels on the table |
| `--smoke` | `#2e2e33` | hairlines and hole rims on dark |
| `--paper` | `#efe9dc` | ground of light sections, typed labels, sheet header |
| `--card` | `#f9f5ec` | index cards, assignment cards, print borders (one step lighter than paper so they lift) |
| `--kraft` | `#d9d0bd` | rules and edges on paper |
| `--ink` | `#1b1a17` | text on paper |
| `--ink-2` | `#57524a` | secondary text on paper |
| `--light` | `#ece7dd` | text on film |
| `--light-2` | `#aaa497` | secondary text on film |
| `--grease` | `#ffd23f` | grease-pencil marks, edge print on film, the primary button, the closing band |
| `--red` | `#e23b2e` | stamp ink only (large figures). `--red-deep #b3261c` for small stamp text. Rare. |

Sections alternate: film, paper, film, paper... Two classes set the local variables: `.on-film` and `.on-paper`
(`--bg --fg --fg-2 --rule --focus`). Never two film sections in a row; the yellow closing band separates the last film
section from the footer. Yellow is never used for thin lines or text on paper (too weak): on paper it only appears as a
broad highlight dab behind ink (ticks, hover swipes).

## 2. Type

| role | family | setting |
|---|---|---|
| headlines | **Antonio** 700, caps | h1 fills its column (`cqw`), line-height .9; h2 `clamp(2.75rem, 6.2vw, 5.5rem)`/.92; h3 1.7 to 2.1rem/1, weight 600 |
| typed | **Courier Prime** 400/700 | intro 1.125rem/1.6; labels, captions, links 0.9375rem; edge print 13px bold caps, +.06em, yellow |
| reading | **Literata** 400/600 | 1.0625rem/1.62, max 62ch; lead 1.25rem/1.5 |

Nothing under 13px. Body text is 16px or more on phones. Caps belong to Antonio and to the edge print; typed text is
sentence case. No eyebrow labels above headings. Hand marks are SVG paths, never a handwriting font.

## 3. Grid and rhythm

- `.wrap`: max 1320px, side margin `clamp(18px, 4.4vw, 64px)`. 12 columns, 24px gutter.
- Spacing on an 8px base: 8, 16, 24, 40, 64, 104, 152. Section padding `clamp(72px, 9.5vw, 152px)`.
- The frame: every job photo is cropped 2:3 portrait. The van is the one 3:2 landscape print.
- Tilt: only decorative prints turn (`--tilt`, between -2.4deg and 2.4deg). Anything that carries text stays square.
- Section compositions differ on purpose: split hero, header-over-grid, full-bleed reel, print left / copy right,
  copy left / stack right, three typed columns, typed lists. Do not repeat one layout twice in a row.

## 4. Components (theme.py helper in brackets)

1. **Film cell `.frame`** [`pair_frames`, `photo_frames`]: a link to its photo. Carbon base, eight sprocket holes per frame
   top and bottom (SVG tile at 12.5% width), yellow edge print: frame number above (`7`, `7A`), BEFORE / AFTER below.
   Photos on film are slightly desaturated so a sheet reads as one roll.
2. **Strip / contact sheet `.sheet > .sheet-body > .strip`** [`sheet`]: a grid of film cells, 6 per row (4 on phones), so
   every row is a strip. Optional paper header `.sheet-head` (typed cells) and typed footer `.sheet-foot`.
   `data-loupe` turns the loupe on. Keep a sheet at 12 to 18 frames (the loupe clones it).
3. **Loupe `.loupe`** (script): round lens, 2.2x, black rim, soft vignette, four reticle ticks.
4. **Print `.print`**: photo with a card-white border (thicker at the bottom for a typed caption), table shadow,
   optional `--tilt`. **Compare print `.compare`**: a print with the before/after divider (yellow line, round grip,
   hidden range input for the keyboard). Inline version: [`before_after`].
5. **Print viewer `dialog.viewer`** (in `layout`): any film cell opens here as a large print.
6. **Grease marks `.mark`** [`RING`, `TICK`, `ARROW`, `STARS`, `numeral(n)`]: yellow SVG strokes with the `#grease`
   filter; they draw themselves once when they scroll into view.
7. **Typed label `.label`**: paper strip with notched ends, Courier bold. Captions of film cells, counters.
8. **Assignment card `.card`** [`card_grid`]: card-white index card, print clipped on with a drawn paper clip,
   typed counter, Antonio title, Literata text. Variants: `--tall` (portrait print, services) and `--wide`
   (landscape picture on top: areas, articles).
9. **Index card `.index-card`** and **stack `.stack`** [`review_list`, `review_stack`]: ruled card, typed review.
10. **Stamp `.stamp`** [`stat_list`]: red ink frame, Antonio figure, typed label. On paper only.
11. **Typed list `.typed-list`** [`check_list`, `area_groups`, `link_list`]: Courier rows, drawn tick, dashed rule.
12. **Q and A `.qa`** [`faq_list`]: typed question, Literata answer, `<details>`.
13. **Buttons**: `.btn` (yellow block, Antonio caps, drawn arrow), `.btn--ink` (black, on yellow),
    `.btn--line` (outlined, typed: the phone number), `.more` (typed link, grows a yellow swipe on hover).
14. **Reel `.reel`** [`reel`]: one big strip of a title frame and step frames with captions below (home process).
15. **Closing band `.closing`** [`cta`]: grease yellow, ink headline, red stripe. The film carton.
16. **Shell**: header with the logo on a hanging paper plate, typed nav; phone menu as a paper index sheet;
    phone dock (Menu / Call / Book); footer with a film-leader edge print of the real tagline.

## 5. Motion

One language: things are handled. Nothing fades up on scroll.
- Marks draw: `stroke-dashoffset`, 900ms `cubic-bezier(.6,.1,.2,1)`, once, when 60% in view.
- The loupe follows the pointer with a short lag (time-based lerp, about 150ms to settle).
- Prints slide: the viewer print flies from the frame that was clicked and settles (420ms); stack cards leave with the
  throw and the next one rises.
- Hover on fine pointers only: a clipped print straightens and lifts.
- Reduce motion: marks are simply drawn, the loupe follows without lag, the viewer and the stack switch with no travel.
- Without JavaScript everything is visible: marks drawn, stack as a list of cards, frames link to their photos,
  the nav is an open list under the header.

## 6. Phone

- Strips are four frames wide; the hero sheet is two strips of four. Tap a frame: it opens as a print, full screen,
  with a large grip.
- The header is the plate and a Menu button; it scrolls away. A dock (Menu, Call, Book) slides up after the first
  screen and leaves before the footer.
- The menu is a paper index sheet sliding down over the page: eight links in Antonio, Book and Call pinned below.
- The process reel stays a reel: film and captions are pulled sideways, one frame at a time, the next one peeking in.
- The loupe lies on the hero sheet and can be picked up with a finger; it rides above the fingertip.
- The homepage stays within nine 844px screens: section padding 36px, service cards with an 82px print, areas in two columns.
- Cards become rows (print left, text right). Stack cards are swiped. List rows are 48px or more.

## 7. The signature interaction: the loupe

`<div class="sheet" data-loupe>`. On devices with a mouse the script builds one `.loupe` per sheet: a lens that holds a
clone of `.sheet-body`, scaled 2.2x and translated so that the point under the pointer sits at the centre of the lens.
Because it is a clone, the loupe magnifies everything truly: frames across their edges, the edge print, the grease ring,
the typed header. The film is desaturated; in the lens the photo is in full colour, so the loupe is where a frame comes
alive. On the hero sheet it first passes once over the ringed pair, then rests on the lower right corner (the invitation); it glides to
the pointer when it enters the sheet and goes back to rest when it leaves. The native cursor is hidden over the sheet;
the lens never takes pointer events, so a click always lands on the frame under the pointer.
Keyboard: frames are links; focus moves the loupe to the focused frame; arrow keys walk the sheet; Enter opens the print.
Click, tap or Enter on a frame "prints" it: `dialog.viewer` opens, the print travels from the frame and the divider sweeps
from before to after once. Drag anywhere on the print (mouse or finger) or use the arrow keys to move the divider.
Previous / Next walk all 18 jobs (or the photos of the same sheet group).
Second interaction: the review stack. Drag or swipe the top index card away, or use the arrow keys / buttons.

## 8. Inner pages: one layout idea each

| page | idea |
|---|---|
| services | a job board: each service is a ruled row with its own three-frame strip |
| service | the compare print of that trade beside the headline; clipped print and reasons; an upright film strip of three steps |
| areas | mounted slides on two tables: New York on paper, New Jersey on film, zone title stays put while slides pass |
| area | one slide in the header, neighborhoods as typed sheets, a map sheet with a red ring |
| articles | a reading table: lead, three cards, rows, second lead, rows, three cards (every row is full), plus a finder |
| article | paper only: typed contents at the side, reading column, progress line, closing card |
| about | the van print across the film/paper seam, stamps, a business card with the hours |
| FAQ | jump list at the side, questions open on desktop, first one open on phones |
| gallery | three contact sheets, one blown-up frame and one ringed frame each, then all pairs in sheets of six jobs |
| reviews | the figure 5.0 as headline picture, a wall of index cards |
| booking | headline and order card, three numbered steps, compare print with the included list |
| contact | the form is the paper on the table; the direct ways to reach the firm are typed beside it |
| thanks | the van print with a big grease tick |
| 404 | a strip whose frame 404 is blank and crossed out in red |

## 9. Components added for the inner pages (theme.py helper in brackets)

17. **Page header** [`page_header`]: `tone` film or paper; `side` puts a print beside the words, `strip` a film band below,
    `cls` picks a variant (`--split`, `--read`, `--gallery`...). On paper a line of sprocket holes closes the header bar.
18. **Slide** [`slide`]: a mounted 35mm slide, 3:2, red dot. Places only. A place picture is never shown as our work.
19. **Reasons** [`reasons`]: tick, Antonio title, one line of text, dashed rule.
20. **Upright strip** [`film_steps`]: film running down the page, one frame beside each numbered step.
21. **Film band** [`band`]: one strip of real job photos (6, or 4 on phones). It never says where a photo was taken.
22. **Story** [`story`]: `--lead`, `--card`, `--row`. While the finder is in use all become rows (`.is-finding`).
23. **Blown-up frame**: a film cell two columns and two strips large. Its index must fit both 6 and 3 columns
    without leaving a hole: check both. Never the ringed frame.
24. **Order card `.order`, business card `.bizcard`, map sheet**: card-white papers with a red rule. The full logo only.
25. **Tick boxes and fields** (contact): grey field, ink underline; the message about an error stands under its field.
26. **Marks**: `RING1` (one frame), `XMARK`, `BIGTICK`. One large mark per screen at most.

Index cards are sized by length: `--k` (1 to 1.42, set by `index_card`) scales type and ruling together, so a short review
fills its card. The marked phrase comes from `MARKED` and must be the customer's exact words.

## 10. Loading on phones

`later(html)` wraps photos further down; phones fetch them only when they are 420px away (script.js adds `.near`). Without the script
they are ordinary lazy photos.
The loupe copy is built inside a `<template>` with the `.wide-only` frames removed, otherwise the phone downloads
photos it never shows. First load of the homepage on a phone: 930KB (guide: 1,200KB).
