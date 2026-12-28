# 08 · DECO: the design system

One idea: **a dryer vent cover is a small grille, and New York Deco made grilles beautiful.**
Everything is a lobby fitting: stepped frames, brass keylines, louvered photo windows, a directory board, an elevator dial.
Exact geometry, thin lines, no rounded corners, no shadows, no glow. Symmetry carried by ornament and scale.

## 1. Colour tokens (roles)

| token | value | role |
|---|---|---|
| `--emerald` | `#0c3b33` | the page; default section ground |
| `--deep` | `#072722` | header, alternate sections, the fill inside frames |
| `--night` | `#0a0f0e` | the "display case" (before/after), closing band, footer, phone menu |
| `--brass` | `#c8a24a` | every line and ornament, numerals, the solid plaque. Flat. Never a foil gradient |
| `--brass-lt` | `#e6cf8f` | small text accents on dark (labels, links, current nav) 8.1:1 on emerald |
| `--cream` | `#f3ecd9` | text on dark; the ground of light panels and guest-book cards |
| `--mist` | `#c6cab9` | secondary running text on dark (7.3:1 on emerald) |
| `--ink` | `#0c3b33` | text on cream (10.5:1) |
| `--ink-2` | `#3d5a52` | secondary text on cream (6.4:1) |
| `--bronze` | `#7a5c14` | text accents on cream (5.3:1). Brass itself is never text on cream |
| `--line` | brass on dark, `#a8842f` on cream | keylines. Set by context, components only read `--line` |

A section switches context with a class: `.on-deep`, `.on-night`, `.on-cream`. Components read `--bg --fg --fg2 --accent --line`
and never hard-code a colour, so every component works on every ground.

## 2. Type

Three families, each with one job.

| role | face | size | weight / tracking |
|---|---|---|---|
| Lock-up (home h1) | Josefin Sans caps | three justified lines: `Expert` small between rules, `Dryer Vent` 1em, `Cleaning & Repair` .622em. Base `clamp(3rem, min(6.4vw, 11.4vh), 7.6rem)`, phone `9.7vw` | 300, .1em |
| h1 inner pages | Josefin Sans caps | `clamp(1.9rem, 1.1rem + 3vw, 3.75rem)`; `.is-long` for article titles | 300, .1em |
| h2 | Josefin Sans caps | `clamp(1.7rem, 1.15rem + 2.2vw, 2.9rem)` / 1.18 | 300, .14em |
| h3 | Josefin Sans caps | `1.0625rem` / 1.3 | 600, .18em |
| label / nav / button | Josefin Sans caps | `.8125rem` to `.875rem` (never under 13px) | 600, .16em to .26em |
| numerals ("engraved") | Josefin Sans | `clamp(3rem, 2rem + 4.4vw, 5.75rem)` / 1 | 300, .02em, brass on dark, ink on cream |
| deck, quote, big intro | Cormorant Garamond italic | `clamp(1.375rem, 1.15rem + .9vw, 1.75rem)` / 1.36. Never under 21px | 500 (600 for names of emphasis) |
| running text | Jost | `1.0625rem` / 1.7 (16px / 1.65 under 480px); small print `.875rem` | 400, 500 for emphasis |

Rules: headings are always caps and tracked, never bold. Josefin caps sit high in their line box: labels inside plaques
get `padding-top` + .2em (`--cap`) so they look centred. Tracked centred lines carry `padding-left: <tracking>` to stay optically centred.
The ampersand of the lock-up is the one Cormorant italic glyph inside a Josefin line. No other mixed lines.
Lines of running text stay under 68 characters.

## 3. Grid and rhythm

- Container `--wrap: 1240px`, side margin `--pad: clamp(20px, 4.4vw, 64px)`. 12 columns, 24px gutter on desktop.
- Spacing steps (a ziggurat, each about 1.6x): `4 8 12 20 32 52 84 136`. Section padding `clamp(72px, 7.6vw, 112px)`, 41px on phones.
- Section heads are centred: fan ornament, h2, deck. Two sections (About, Questions) are two-column for relief.
- Radius: 0 everywhere. Corners are stepped (ziggurat, two steps of `--s`) or chamfered at 45 degrees. Lines are 1px.
- Keylines come in pairs (a "double keyline"): the outer and an inner line 5px inside it.

## 4. Components (the whole site is built from these)

1. **Stepped frame** `.frame`: deep fill, double brass keyline, two-step ziggurat corners (clip-path rings, any size, `--s` step).
   Variants: `.frame--bare` (no fill), on cream the lines turn `#a8842f`.
2. **Louver** `.louver`: THE photo treatment. Every photo sits in a shaped opening behind horizontal brass slats.
   Shapes: `--window` (three-step crown, tall or wide), `--oct` (octagon medallion), `--plate` (chamfered rectangle).
   Closed slats are flat brass blades; open they are 2px brass lines across the photo. Always a double keyline around it.
   Helper: `louver(ctx, img, n, shape, ...)`.
3. **Grille** `.grille`: the before/after comparison (see 7). Helper: `before_after(ctx, d)`.
4. **Plaque** `.plaque`: the button. Chamfered rectangle, Josefin caps. `--solid` brass with deep text (primary),
   default outlined (secondary), `--sm` for the header. Text links are `.more`: caps label with a double brass chevron.
5. **Section head** `.head`: fan ornament with stepped rules, h2, deck in Cormorant italic. Helper: `section()`.
6. **Frieze** `.frieze`: a band between double keylines with fluted ends; short facts in caps divided by brass diamonds.
7. **Directory** `.directory`: one stepped frame holding cells divided by hairlines. Used for the six service plaques
   (numeral, octagon medallion, title, line) and for the two area columns (rows with a leader line and chevron).
8. **Tiers** `.tiers`: the steps of a process as a centred ziggurat, each tier wider than the one above, numeral at the left.
9. **Numerals** `.numerals`: real figures as large thin numerals over a caps label, divided by hairlines.
10. **Guest card** `.guest`: a review on a cream card with brass corner mounts, text in Cormorant italic, name in caps, drawn stars.
11. **Questions** `.faq`: native `<details>` rows between hairlines, caps question, brass chevron that turns.
12. **Closing band** `.closing`: night ground, a small sunburst rising behind a stepped frame, h2, the phone number as numerals, plaques.
13. **Shell**: sticky deep header (logo on a cream hanging plate with stepped corners, caps nav, phone, solid plaque);
    footer on night with a fan, four columns and a chevron band; page header with breadcrumb, fan, framed h1, deck, window photo.
14. Small parts: `.checks` (brass diamond bullets), `.chevrons` (chevron band divider), `.flute` (fluting), `.crumbs`,
    `.embed-note`, form fields (brass underline, caps labels), `.details/.zones/.ways` (directory rows), `.lightbox` (brass frame).

## 5. Motion

Slow mechanical elegance. Three motions only, each tied to a thing:
- **Slats turn**: louvers open in sequence when they enter view (900ms each, 60ms apart, `cubic-bezier(.6,.05,.2,1)`),
  flutter on hover; the grille slats flip; the phone menu is a wall of slats that turn shut over the page.
- **Rays sweep**: the hero sunburst draws once on load, then its two ray sets counter-rotate a few degrees with scroll.
- **Lines draw**: tier outlines and the dial needle. Nothing else moves. No fade-up on text. Text is never hidden.
- Everything is transform/opacity. Scroll work runs in one rAF and stops when the hero is off screen or the tab is hidden.
- `prefers-reduced-motion`: louvers are simply open, no draw, no sweep, grille slats snap between faces, menu fades.
- No JavaScript: `html` has no `.js`/`.anim` class, so louvers are open, the nav is a plain list under the header,
  the grille shows its before and after photos side by side.

## 6. Phone (under 640px: section 21 of style.css)

- Target: the homepage is 9 screens of 844px or less. Rows instead of stacks; nothing is dropped.
- Header 64px: logo plate, solid `Book Online` plaque, `Menu` button (three slats). The menu is full screen: eight slat rows
  that turn shut one after another, each carrying one nav link, then Call and Book plaques. Esc and the button close it.
- Hero: fan, framed lock-up, deck, Book and Call side by side, then the two windows on the sunburst.
- Frieze is a 2 x 2 grid. The service board is a full-width strip two rows high that snaps sideways, the next pair always
  showing (medallion left, text right). Tiers keep their stepped silhouette with 12px steps, numeral left.
- Numerals stay three across. Guest cards are a snap row. New York and New Jersey stay side by side. Targets are 44px or more.
- Left-aligned heads (About, Questions) lose their fan. The dial sits between Previous and Next.
- The rod on the right edge of the grille is the touch control (`touch-action: none` only there, so the page still scrolls
  over the photo); tapping a slat turns the grille down to it.

## 7. The signature interaction: the grille

`before_after(ctx, d)` prints a figure with the two real photos (shown side by side without JS). `script.js` then builds
12 slats. Each slat is a 3D element with two faces: the matching slice of the **before** photo on the front, of the
**after** photo on the back (`rotateX(180deg)`, backfaces hidden). One number drives everything: `P` from 0 to 12.
Slat `i` is turned by `clamp(P - i, 0, 1) * 180` degrees, so drawing `P` down the grille flips the slats one after another,
top to bottom; each slat eases to its target (a little mechanical lag).

- Mouse: drag straight down the slats, click a slat, or drag the knob on the rod. The slat under the pointer flutters; a brass
  cursor says "up/down".
- Touch: drag the knob on the rod (it is the tilt rod of a shutter), or tap a slat.
- Keyboard: the rod is a real `<input type="range" min=0 max=12 step=1>`: down or right turns one more slat to after, up or left one back,
  Page keys three, Home/End all.
- Invitation: the first time it is half in view it turns itself from 0 to halfway and stops, knob in the middle,
  "After" above, "Before" below. No instruction needed; a caps hint under the head says what the rod does.
- Jobs: Previous / Next step through the 18 real jobs. Every slat makes one half turn in sequence and swaps its two photos
  at the moment it is edge-on. If the grille stood fully open or shut it comes to rest halfway, so a new job always shows both sides.
  The five clearest jobs come first (`lead` in `before_after`). An elevator-style dial (a fan with 18 ticks and a needle) shows which job is up.
- Reduced motion: slats snap, no intro. Photos for a job load only when the grille is near the screen.

## 8. Helpers in theme.py (use these, do not hand-write the markup)

`layout` `page_header` `section(title, body, sid, lead, cls)` `head_block` `cta` `book_link` `call_link` `more_link`
`plaque` `louver` `before_after` `faq_list` `review_list` `stat_list` `check_list` `step_list` `card_grid`
`area_groups` `frieze` `fan` `chevron_band` `stars` `crumbs`.
Ground classes for `section(cls=...)`: `on-deep`, `on-night`, `on-cream`; add `is-narrow` for a reading column.
