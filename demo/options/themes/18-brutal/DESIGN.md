# 18 · BRUTAL: design system

One idea: **the site is a desk of solid things you can grab.** Everything is either a *block* (square corners, 3px black
line, hard offset shadow, flat fill) or a *pill / sticker* (fully round). Nothing is soft, blurred or gradient. Blocks press
into their shadow, windows are picked up by their title bar, stickers sit a few degrees off. Type and alignment do the
growing up: one heavy display face, strict left edges, generous cream.

## Colour tokens (roles)

| token | value | role |
|---|---|---|
| `--cream` | `#fff6e5` | the page. Also text on black |
| `--ink` | `#111111` | all lines (3px), all hard shadows, text, title bars, the closing block |
| `--blue` | `#1f4fd8` | the brand block: hero intro, before/after band, New York, services header. Text on it is white |
| `--orange` | `#ff8a1f` | action: every primary button, the marquee band, New Jersey, slider handle, stars. Text on it is ink, never white |
| `--white` | `#ffffff` | card and window bodies, secondary buttons, pills |
| `--yellow` | `#ffd84a` | small highlights only: the round sticker, the about block, link hover, open accordion marker |
| `--mint` | `#b8f0d2` | "clear / after / done" only: the After tag, the last process step, success states |
| `--muted` | `#4a463f` | secondary text on cream and white |

Never: orange text on a light ground, blue text on black, any gradient, any blur, any transparency on a fill.
Fill classes: `.fill-blue .fill-orange .fill-yellow .fill-mint .fill-white .fill-ink` set background, text colour, focus
colour (`--focus`) and shadow colour (`--drop`: ink everywhere, cream on ink).

## Type

- **Unbounded** (700 / 800 / 900): h1, h2, h3, big numerals, button labels, the marquee. Tracking -0.02em to -0.035em at
  display sizes, line-height 0.98 to 1.1. Mixed case always, never all caps.
- **Public Sans** (400 / 500 / 600 / 700): all running text. 17px / 1.6 (16px minimum on phones), lead 19 to 21px / 1.45.
  Articles 18px.
- **Martian Mono** (500 / 700): window title bars, tags, counters, captions, footer small print. 13px minimum, 13 to 14px
  typical, tracking 0. Sentence case.

Scale: h1 home `clamp(2.6rem, min(6.4vw, 10.4vh), 5.9rem)` in four short lines; h1 inner `clamp(2rem, 4.6vw, 4rem)`;
h2 (`--h2`) `clamp(1.75rem, 4.6vw, 4.2rem)` at weight 900, about 26px on phones; h3 `clamp(1.15rem, 1.6vw, 1.5rem)`; big numerals `clamp(3.5rem, 7vw, 6.5rem)`.

## Grid and rhythm

- `.wrap`: max 1360px, side padding `--pad` = clamp(16px, 4vw, 40px). 12 columns, gap `--gap` = clamp(16px, 2vw, 28px).
- Spacing steps: 4 8 12 16 24 32 48 72 112. Sections: `--sec` clamp(56px, 8vw, 116px), 28px on phones (28 + 28 between sections).
- Uneven on purpose: rows alternate 7 / 5 and 5 / 7 columns; neighbours are offset vertically by 32 to 64px; a window may
  hang over the edge of the block it belongs to. Left edges always line up with the wrap.
- Line 3px everywhere. Shadows, no blur: `--sh-sm` 4px (pills, small buttons), `--sh` 6px (cards, buttons),
  `--sh-lg` 8px (windows, big blocks). Radius: 0 for blocks, 999px for pills and stickers. Nothing in between.

## Components (the whole site is built from these)

1. **Block** `.block` + a fill class: the basic solid rectangle with line and hard shadow.
2. **Window** `.win`: block with an ink title bar (`.win-bar`: small coloured square, mono title, optional meta, grip
   dots when it can be moved), a body and an optional `.win-foot`. Used for every framed photo, the before/after
   viewer, the rating, the phone menu, the gallery lightbox, embed stand-ins.
3. **Button** `.btn`: Unbounded 700, 3px line, 6px shadow. Hover lifts 2px; `:active` moves 6px into its shadow.
   `.btn--white`, `.btn--blue`, `.btn--ink`, sizes `.btn--sm` (44px) default (56px) `.btn--lg` (68px) `.btn--giant`.
4. **Pill** `.pill`: round, 3px line, white; inverts to ink on hover. Area links, breadcrumb, tags (`.tag`, mono).
5. **Sticker** `.sticker`: round or rectangular label turned 3 to 10 degrees with a 4px shadow. Figures and dates only.
6. **Band** `.band`: full-bleed marquee between two 3px rules (orange = trust facts, blue = logo tagline in the footer).
   Separator is the drawn dryer glyph (panel and round door). On phones the blue footer band is left out.
7. **Service card** `.svc`: numbered link block, big numeral, title, text, arrow box; the photo runs to the card edges behind one 3px
   line. Presses. Under 1000px: compact card (numeral, title and a corner photo in one row, text below), 2 columns, 1 on phones.
8. **Before/after** `.ba`: window with a draggable divider (chunky orange handle), Before / After tags, job stepper and
   (optional) the 18 numbered job keys.
9. **Step** `.step`: numbered block with the numeral on a coloured square hanging off its corner; thick elbow arrows
   (drawn, like duct bends) join the steps.
10. **Quote card** `.quote`: review, tilted about 1 degree, five drawn stars, name in bold, date in mono; lives in a rail.
11. **Accordion** `.faq details`: block; the plus sits in a square and turns 45 degrees; the open block gets a yellow marker.
12. **Section head** `.sec-head`: h2 left, lead and "more" button right on desktop, stacked on phones, where the "more" button becomes a
    46px square arrow key beside the h2 (its label stays for screen readers). No eyebrow labels.
13. **Page header** `.phead` + tone: full-bleed colour block with a breadcrumb pill, h1, lead, actions and (optional)
    a photo window that hangs over its bottom edge.
14. **Check list** `.checks`, **stats** `.stats` (figure blocks), **area blocks** `.areas`, **closing** `.closing`
    (ink block, cream text, giant orange button, blue hard shadow), **dock** (phone action bar), **footer** with the
    giant phone number.

Photos: always inside a window or a 3px frame, never rounded, never tinted; job photos cropped 4:5 portrait, the van 3:2.

## Motion

- Press and pop only: 120ms press, 160 to 200ms pop (`cubic-bezier(.2, 1.3, .4, 1)`), nothing eases longer than 220ms.
- Marquees move at a constant slow speed, pause on hover and when off screen, and stand still with reduce motion.
- Dragging is 1:1 with the pointer; a carried window tilts up to 2.5 degrees with its speed and drops flat on release.
- No scroll-triggered fade-ins. The only entrance: the hero windows pop into the pile once (only with `html.js`).
- Reduce motion: no marquee, no pop, no tilt; dragging, pressing, sliders and accordions still work, instantly.

## Signature interaction: the pile of windows (`[data-pile]`, script.js "pile")

Desktop and tablet (760px and up): four things lie in a pile beside the headline: the before/after window (its slider
works inside it), the van window, the Google rating window and the round "Since 2020" sticker. Grab a title bar (or the
sticker) and carry it anywhere inside the hero; a click brings a window to the front; it is clamped to the hero. Each
title bar has a grip button: focus it and use the arrow keys (Shift = bigger steps) to move the window, Enter to bring it
forward. A quiet "Drag the windows" note sits under the pile until something moves; then "Tidy up" takes its place and puts the pile back. Without JavaScript the pile simply sits there.

Phone (under 760px): the three windows become one deck of equal cards with the edges of the next cards showing like a
hard shadow. Swipe the top card left or right (or use the two arrow keys under it) and it flies to the back. The photo
area itself is the before/after slider; swipe that card by its title bar. The sticker moves up next to the headline. Without JavaScript the cards stack
vertically.

## Phone behaviour

- Header: logo, Menu button. The menu is a `<dialog>` window on a blue ground with eight big rows, Book and Call.
- After the first screen a dock with Call and Book stays at the thumb (hidden near the footer).
- One column, 16px side padding, blocks keep the 3px line and a 5 to 6px shadow; the uneven offsets are dropped.
- Rails (reviews) scroll natively with snap; the 18 job keys become one row that scrolls sideways and follows the chosen job;
  process arrows point down; the review arrows are hidden.
- The homepage aims for nine 844px screens: the questions start closed, the about block shows its figures as three square
  stickers (the van is the deck's second card), footer links flow in rows, and the giant footer number replaces the extra
  call buttons.

## Helpers in theme.py (use these, do not hand-roll)

`layout` `page_header` `section` `sec_head` `window` `btn` / `book_link` / `call_link` / `more_link` `crumbs` `cta`
`faq_list` `before_after` `review_list` `review_rail` `stat_list` `check_list` `step_list` `card_grid` `svc_grid`
`area_groups` `band` `stars` `sticker`.
