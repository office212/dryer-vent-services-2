# BENTO: design system

One idea: the site is a mosaic of tiles, and **a tile that does something has a port**: a round button sitting in a notch cut out
of its corner, like a duct opening. No port, nothing to press. Everything else is flat colour, tight type and real photos.

## Colour (tokens in style.css :root)
- `--canvas #efece6` page, and the notch that cuts into tiles · `--white #fff` default tile · `--sky #dfe9f5`, `--sand #e7dcc8` soft tiles
- `--navy #14284b` dark tiles, port icons, outline buttons · `--orange #f08a1c` ONLY for action: Book, call, active state
- `--ink #15171a` text · `--grey #5a5f66` secondary text · `--mist #b9c7de` secondary text on navy
- Text on orange is always ink or navy, never white (contrast). No shadows, gradients, glows or outlines round tiles.

## Type
- Hanken Grotesk: headings 700, -0.045em, line-height .94; interface 600; body 450. Instrument Serif italic: one accent word per heading (`accent(text, word)`).
- h1 home: 13.4vw phone, up to 144px desktop · h1 inner: 38 to 84 · h2 `--h2` 38 to 76 · h3 22 to 28 · body 17 · small 15 (never under 14)
- Giant figures (5.0, 2,000+, the phone number) are set in the same bold, tabular, tight.

## Grid
- 12 columns, gap 20 (12 on phones), page margin 28 (12), max width 1560, tile radius 28 (24), tile padding 32 (22).
- `.bento` is the grid; tiles take `c-N` (columns) and `r-N` (rows) on 1000px and up. Below that: two columns, `.half` takes one.
- Rows sit 96px apart (48 on phones). Never two rows with the same column split in a row; always one tile that breaks the seam.

## Components (theme.py helper)
1. `tile` `.tile` + colour (`white sky sand navy orange photo`)  2. `port()` notch + round button, bottom right (`plus arrow next phone`)
3. `accent()` heading  4. `.btn` pills: orange = book, line = everything else, navy on orange tiles
5. `before_after()` photo tile with a divider and job stepper  6. `svc_tiles()` tiles that open in place  7. `process_tile()` duct drawing with three steps
8. `reviews_live()` turning quotes, `review_list()` quote masonry  9. `area_tiles()` NY/NJ pair with pills  10. `faq_list()` accordion tile, round plus
11. `card_grid()` photo-on-top link tiles  12. `check_list()`, `step_list()`, `stat_list()`, `cta()` closing orange tile, `page_header()` title tile + photo tile

Photos fill their tile edge to edge (object-fit cover), no tint, and are cut only by the tile corner and the notch.

## Signature interaction: open in place
A service tile is a button. Press it (click, tap, Enter, Space) and it grows into a panel: photo, description, what it covers, links.
Desktop: the six tiles always occupy one fixed 640px block; two rows become three, the open tile takes 8 x 2 and the other five close
round it, so nothing below moves. It grows from the side it was on. Phone: it takes the full width of the two-column grid.
The port's plus turns into a close mark. Same button, Escape, or another tile closes it. Only one is open at a time.
GSAP Flip, real width/height (no stretched corners), 480ms. On phones script.js measures the text and sets `--span`. Reduce motion: the layout changes at once. No JS: each tile shows its text and links to its page.
The areas pair speaks the same language: the New York / New Jersey switch gives the chosen tile the wide place.

## Motion
200 to 350ms, `--spring`. Hover: tile lifts 2px, port turns orange. First load: hero tiles settle into place once. The divider nudges once.
Reviews turn every 7s; they stop on hover, focus, the pause button, off screen, hidden tab, reduce motion.

## Phone
Two-column mosaic, not a stack: small tiles pair up, big ones take the width. Header = logo, call, Book, menu. The menu is itself a mosaic of link tiles.
Process collapses to an accordion, quotes to one swipe strip, areas to one switchable tile. Home stays under 9 screens.

## For the inner pages
`page_header`, `section` and the list helpers already give every page tiles, but only stacked: compose them (varied spans, a tile that breaks the seam).
The van photo's rear door carries a garbled number: always crop to the side of the van (see `.h-van`, `.ab-van`). `page_about` still shows it uncropped.
