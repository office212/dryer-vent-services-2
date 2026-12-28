# 05 · HAZARD: design system

One idea: the site is printed matter from the world of safety labels. Every block is a label, a tag or a sticker with real
anatomy (signal band, pictogram square, ruled panel, 3px keyline, punched hole). Nothing is a "card". Yellow comes in
blocks, never as wallpaper; at least half of any screen stays paper, white or black.

## Colour tokens (style.css `:root`)

| token | value | role |
|---|---|---|
| `--yellow` | #ffd60a | fields (hero h1 field, page-header field, figures strip), pictogram squares, primary button, ticked check boxes, phone number on black |
| `--black` | #0c0c0c | keylines, signal bands, all type on light, the two dark bands (evidence, closing) |
| `--white` | #ffffff | label stock: labels, tags, stickers, panels |
| `--paper` | #f6f4ee | the page ground everywhere (header and footer included) |
| `--red` | #e5341d | BEFORE marker only (band on a before sticker), form errors. Never decoration. White type on it only at 19px bold or larger |
| `--green` | #1f9d55 | the CLEARED stamp only, always at display size on white |
| `--ink-2` | #4b4942 | secondary text on light grounds |
| `--rule` | rgba(12,12,12,.22) | hairlines inside ruled panels |

## Type

- Display: **Big Shoulders Display** 900 (h1, numerals, phone number) and 800 (h2, h3, label titles, questions). Always caps.
  h1 home `clamp(3.3rem, 8.3vw, 7.5rem)/.86` · h1 inner `clamp(2.7rem, 6.2vw, 5.6rem)/.9` · h2 `clamp(2.6rem, 6vw, 5.6rem)/.88`
  · h3 `clamp(1.6rem, 2.1vw, 2rem)/1` · numerals `clamp(4.2rem, 9vw, 8.4rem)/.8` · closing phone `16.6cqi` (the full width of the wrap). Tracking .01em.
- Text: **Barlow** 400 body `1.0625rem/1.55` (never under 16px), 500 lead `clamp(1.125rem, 1.45vw, 1.3125rem)/1.45`, 600 strong.
- Label: **Barlow Semi Condensed** 600, caps, tracking .09em, 13 to 16px: bands, buttons, captions, navigation, table heads.
- Nothing under 13px. Line length of running text stays under 68 characters.

## Grid and rhythm

- `.wrap`: max 1344px, side padding `--pad: clamp(16px, 4vw, 56px)`. 12 columns in spirit: heads split 7/5, hero 58/42.
- Spacing steps: 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64 · 96 · 128. Sections: `padding-block: clamp(56px, 7vw, 104px)`, 40px on phones; two sections on the paper ground share one gap.
- Section head (`.sec-head`): huge h2 left, lead and link right on the same baseline, a 3px rule under both. No centred heads.
- Keyline `--key: 3px` everywhere; radius `--r: 18px` for labels, 10px for buttons and small frames. No drop shadows on
  stock (the only shadow in the system is the one under the peeling flap).

## Components (the whole site is made of these)

1. **Hazard stripe** `.stripe`: 45° yellow/black, 8 to 14px high, only along edges: top of page, top of the closing band,
   bottom of the footer. Slides 56px once when first seen.
2. **Signal band** `.band`: black strip, 44px, label type; left = the signal word (yellow `b`), right = a quiet note.
   It heads every label. On a page header it carries the breadcrumb.
3. **Label** `.label`: white stock, 3px keyline, 18px corners, band on top, cells divided by 3px rules.
   Variants: service label `.svc` (band = the title, yellow pictogram square + text; inverts on hover), notice `.notice`,
   question label `.faq-label`, shipping label `.ship`, photo label `.card`.
4. **Pictogram square** `.pict`: yellow square, black line pictogram drawn on a 64 grid, stroke 3, round joins, radius 3.
   Set: brush, clamp, hood, gauge, nest, cage (services) · flame, bolt, shirt (hero benefits) · small UI icons on a 24 grid.
5. **Ruled panel / list** `.ruled`, `.checks`, `.details`, `.zones`: rows separated by hairlines, 3px rule top and bottom.
   Check rows start with a keyline box that carries a tick.
6. **Tag** `.tag`: white stock with clipped top corners, a punched hole with a ring, optionally a string to a rail (`.tag-rail`).
   Used for the inspection tag (process), reviews, the score, steps on inner pages, the booking work order.
7. **Sticker** `.peel`: the before/after unit. A BEFORE sticker (red band) lies on an AFTER print (black band) of the same
   size; white die-cut margin, keyline frame, 2:3 photo (4:5 in the hero). See "Signature interaction". Free-standing photos use the
   same frame as `.snap` (white margin, keyline, optional black caption tab, tilted 1 to 2 degrees).
8. **Stamp** `.stamp`: green CLEARED in display type inside a double green frame on white, turned -8°. It thumps in.
9. **Buttons** `.btn`: yellow, keyline, caps label type, 56px high, arrow. Hover/focus inverts to black with yellow type.
   `.btn--black` on yellow fields, `.btn--line` secondary, `.btn--sm` 44px. Text link `.more`: caps label with an arrow and a rule.
10. **Figures** `.figures`: yellow strip of heavy numerals with label captions, cells divided by keylines.
11. **Questions** `.faq`: `<details>` rows, square plus/minus marker, question in display caps, answer in text type.
12. **Shipping label** `.ship`: band "From", giant state code square, ruled rows of destinations with arrows.
13. **Evidence strip** `.evidence`: a horizontal, snapping row of stickers on black, with square arrow buttons.
14. **Page header** `.page-header`: a label: breadcrumb band, yellow field with the h1 and lead, actions, optional photo cell.
15. **Closing band** `.closing`: black, striped top edge, white h2, the phone number in yellow across the full width,
    actions, hours as three ruled cells.
16. Shell: header (paper, 3px rule, real logo, caps navigation, current page on a yellow chip, phone, Book Now),
    phone menu (full sheet of ruled rows in display caps), phone dock (Book Now + Call), footer (ruled columns on paper).

## Motion

Mechanical and short; every motion happens once or answers the hand. No fade-ups, no parallax, no loops.
- Stripes slide once (0.8s). Stamps thump: scale 1.7 to 1 with a turn, 0.26s, slight overshoot.
- Checks tick: the box fills yellow and the tick draws (0.3s) when its row reaches 68% of the viewport height.
- Tags settle with one small swing when first seen. Buttons and labels invert instantly on hover (no easing).
- The sticker follows the pointer exactly; on release it snaps open or shut in 0.3 to 0.6s (ease-out).
- Reduce motion: no slide, swing, thump or hint; ticks and stamps are simply shown; the sticker still follows a drag,
  and a tap or Enter switches it at once. Nothing runs while off screen: the only frame loop lives during a drag or snap.
- Without JavaScript: everything is visible; stickers show before and after side by side; checks are ticked; the
  navigation sits open under the header on small screens.

## Phone

- Header: logo and a MENU button (44px). The menu is a full sheet: eight ruled rows in display caps, then e-mail and WhatsApp.
- A dock at the bottom on every page: Book Now (yellow) and Call (black). The demo flag sits above it.
- Target: the whole homepage in 9 screens (390x844) or fewer.
- Hero: band, h1 on yellow in four lines, then the sticker overlapping the edge of the yellow field so the curled corner is
  in the first screen, its caption in the white field at its left; then the intro line and the trust cells two by two.
  The panel buttons and small pictograms are left out here: the dock carries Book and Call.
- Service labels two by two: band title over a pictogram on yellow, without the description (it is on the services pages).
- Evidence strip and review tags swipe sideways (the corner of a sticker takes the drag, the rest of it scrolls); no arrows.
- Process: no photo, check boxes at the right. Notice: no story paragraph, figures in three cells.
- Shipping labels stack, destinations in two columns. Footer links in two columns.
- Tap targets are at least 44px. Nothing depends on hover.

## Signature interaction: peel the sticker (`[data-peel]`, script.js `Peel`)

- The corner of every BEFORE sticker rests curled. In the hero it lifts once by itself after a second, and it lifts under
  the pointer on hover.
- Drag the corner: the paper folds along the perpendicular bisector of (corner, pointer), so the curl follows the hand in
  any direction. The front is cut with `clip-path`; the back of the sticker, its shadow and the shade on the print are
  three polygons in an inline SVG. Past 40% of the diagonal (or with a flick) a release peels it off; otherwise it lies back.
- Tap or click the corner, the sticker itself or the words under it, or press Enter or Space on it: the sticker peels itself. Arrow keys nudge the peel.
- Open state: the AFTER print with the green CLEARED stamp thumping in; the removed sticker parks as a small sticker at the
  corner. Press it (same button, `aria-pressed`) to put the sticker back. The caption under the sticker says what to do.
- The same engine drives the hero sticker and every sticker of the evidence strip (`before_after()`), on any page.

## Second interaction: the inspection tag (`[data-ticks]`)

The process hangs as a tag from the section rule. Its three check boxes tick themselves one by one as the visitor scrolls
(the band counts "Checked 1 of 3"), and when the third is ticked the CLEARED stamp lands beside the booking button.

## Helpers in theme.py (use these on every page)

`layout` · `page_header` · `section` (with `sec_head`) · `band` · `pict` · `book_link` `call_link` `wa_link` `more_link` ·
`service_labels` · `card_grid` · `peel` · `before_after` · `process_tag` · `step_list` · `check_list` · `stat_list` ·
`review_list` · `area_groups` · `faq_list` · `snap` · `cta` · `hours_cells`.

## Content rules kept

Real copy only. Label words written for the design ("Notice", "Read before use", "Inspection tag", "From", "To",
"Peel the corner", "Cleared", "Checked 2 of 3", "Job 4 of 18") state no fact. No regulatory marks, no warning triangles.
