# KINETIC: design system

One idea: **the type is the air.** Letters share a fixed line and trade width inside it. Where air moves, a letter widens, gains
weight and turns cobalt; its neighbours thin out to make room. Nothing re-wraps, nothing jumps.

## Colour, by role
| token | value | role |
|---|---|---|
| `--paper` | #f4f2ec | ground |
| `--ink` | #0e0e10 | still type, rules, the before/after room, the footer |
| `--cobalt` | #1f3fff | moving air only: gust letters, open or hovered item, active numeral; as a ground: trust band, phone menu, closing |
| `--pale` | #dfe6ff | cobalt's quiet form: areas wall, asides; and "air" on ink or cobalt |
| `--orange` | #ff5a1f | booking buttons only, always with ink text |
| `--mute` | #55555c | secondary text on paper |
No radii, no shadows, no gradients. Edges are square; separation is a 1px ink rule or a change of ground.

## Type
- Display: **Anybody** (wdth 50-150, wght 100-900), always through `font-variation-settings` with `--wd` and `--wg`. Class `k`. Kerning off on fitted text.
- Text and interface: **Instrument Sans** 400-600. Body 17/1.55 (articles 18/1.65), lead `clamp(19px,1.7vw,25px)`/1.4, small 15, never under 14.
- Hero: 3 lines wide (15.6vw, max 22svh, never under 11vw), 4 lines tall (26.8vw, max 20svh). Line height 1 wide, .91 tall: tails must clear the line below.
- Inner page titles: three sizes by length (`t-s` up to 12 characters, `t-m` up to 46, `t-l` longer), broken and fitted by script.
- h2: wd 78, wg 850, `clamp(42px,6.2vw,104px)`/.9. h3: wd 88, wg 750, `clamp(22px,2vw,30px)`.
- Sentence case as given. No all-caps labels, no eyebrows, no arrows glued to links.

## Grid and rhythm
Side margin `--g` = clamp(16px,2.8vw,52px); fluid 12 columns, no max-width box up to 1920. Section padding `--s` = clamp(56px,8.6vw,140px).
Everything left-aligned; the fitted lines make both edges.

## Components
1. **Wind line** (`data-wind`): signature, see below. Hero, inner page titles, phone number.
2. **Band** (`.band`): cobalt strip of trust facts; drifts slowly, speed and slant follow scroll velocity.
3. **Words** (`.words`): giant service names, condensed; the open one widens to its column. Desktop: photo and text in a fixed stage at the right. Phone: open in place.
4. **Compare** (`.ba`): ink room; the words Before and After share one line and trade width with the divider. Range input, arrow keys, previous/next.
5. **Numerals** (`.steps`): 1 2 3; thin and narrow, wide and cobalt when active (scroll position, hover).
6. **Figures** (`.stats`): one height, each figure fitted to its own column.
7. **Quotes** (`.quotes`): reviews set large in a snap strip.
8. **Wall** (`.wall`): names in rows filled edge to edge; the hovered name takes width from its row. Also the phone menu.
9. **Questions** (`.faq`): ruled `details`; the open question widens.
10. **Closing** (`.cta`): cobalt; phone number fitted to the full width.
11. **Button** (`.btn`): square, 54px; its label widens on hover inside a reserved width. Orange = book, outline = call.
12. **Cards, checks, rows**: photos at 4:3, square corners, title in Anybody; lists with ink rules and a cobalt tick bar.
Photos: untouched colour, square, always cropped with object-fit, never under type.

## Signature: wind
Each letter is a span; a table of its advance widths (measured once) lets the script solve every frame so that a line's letters add up to
exactly the line width. Pressure u (0-1) falls off with distance to the pointer or finger; it rises fast and settles slowly.
Idle: a slow breath runs line by line. "Send a gust" does it by button (left and right arrow keys walk the wind along the words); "Pause motion" stops the breath and the band.
Phones: 30 frames a second, coarser steps, only the lines that change. Off screen or in a hidden tab: stopped.
Reduce motion: one frozen gust, no breath; the button moves it in single steps. No script: preset widths per word in CSS.

## Motion
`--rise` 180ms and `--settle` 620ms, cubic-bezier(.2,.8,.2,1). Width and weight are the only animated qualities, plus the band. No fade-ups.

## Phone
Header 64px: logo, Book, Menu. Menu: full cobalt sheet, the pages as a wall. Homepage at most 9 screens. Targets 44px or more.
Services open in place and hold their position on screen; numerals sit left of their text; footer lists in two columns.

## For the inner pages
Title is the only loud thing: `page_header()` fits it. Under it stay calm: `page_header(photo=...)` sets text beside a photo, `section()` puts the h2 in the left 4 columns
and content in the right 8 (`cls="wide"` puts it below, full width). Use the wall, figures, numerals and questions as they are.
