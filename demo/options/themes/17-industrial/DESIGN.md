# 17 · INDUSTRIAL: the system

Idea: the page is cut like a machined part. Every slanted line on the site is the same 12 degrees (tan = .2126),
and one tool, the rotary brush, does the work: it spins as you scroll and it cleans the duct when you drag it.

## Colour (roles)
- cobalt #0b3fbf: hero, before/after, page headers. deep #072a80: areas band, hover on cobalt.
- orange #ff7a00: one action colour. Buttons, the closing band, the livery line, bristles. Never small text on white.
- black #0b0d12: spec bar, about band, footer, text. white #ffffff and light #eef2f7: reading bands. steel #c9d1dc: hub, hairlines.
- A band sets --bg / --fg / --mute; components inherit. Order on the homepage: cobalt, black bar, white, cobalt, light, black, white, deep, white, orange, black.

## Type
- Display: Sofia Sans Extra Condensed 900 italic, caps, line-height .84, tracking -.005em. Headings, numerals, spec values only.
  h1 home: 19vw on phones, up to 9.6rem on desktop, sized by the field height; h1 inner clamp(3.1rem .. 6.4rem); h2 clamp(3.1rem .. 6rem); h3 1.9 to 2.6rem; figures up to 17rem.
- Text: Sofia Sans 400 / 600 / 800, upright, 17 to 19px, line-height 1.45, max 60ch. Smallest text 14px.
- The four lines of the home h1 step along the 12 degree line (each lower line starts further left).

## Grid and rhythm
- 12 columns, 1240px, gap 32. Side margin --gut: 20px phone, 48px tablet, at least 92px from 1100px (the brush lives there).
- Band padding --pad: 34px phone, 68px tablet, 92px desktop. Radii: none. Shadows: none. Rules: 8px (table head), 3px (rows).

## Components
1. Band: full-width colour field. `cut` gives its top edge flat, a 12 degree ramp, flat; --x moves the ramp. `line` adds the 10px orange livery line.
2. Button: slant-ended block; a contrasting panel wipes in at 12 degrees on hover / focus.
3. Slant photo: parallelogram, both sides on the angle (`.para`, needs --h). Optional orange outline set off down-left.
4. Service card: slant photo + spec tag + italic name + description; orange panel slides from the lower-left corner on hover / focus. Phone: spec rows.
5. Spec table: 8px head rule, 3px row rules (checks, details, zones, faq).
6. Steps: oversized numerals climbing a diagonal, joined by an orange stepped line.
7. Figures: huge italic numerals, orange unit.
8. Quote card: parallelogram in a drag rail (scroll-snap; mouse drag; arrow keys by native scroll).
9. Area chips: slant-ended links in a two-row spec table.
10. Power slider: before/after with slanted divider and brush handle.
11. Closing band: orange, black type, phone number as headline, big brush.
12. Dock (phone): brush = back to top, Call, Book. Appears after the first screen.

## Motion
- 180 to 320ms, cubic-bezier(.2,.8,.2,1). A band below the fold is covered by its own colour; as it arrives the cover leaves along the diagonal
  behind an orange edge (620ms, once). Headings lean up to 5 degrees with scroll speed. No fades, no float-ups.
- Reduce motion: no wipes, no lean, no spin from scroll. Slider still works.

## Signature interaction
- Brush at the right page edge (phone: in the dock): angular speed follows scroll speed and coasts to a stop. Press it: back to top.
- Power slider: drag the brush across the duct photo; it rolls with the distance and what it has passed is the after photo. Tap anywhere to send it there,
  arrow keys work (a real range input). Twelve slanted segments show how much is cleaned (no numbers). It makes one short pass by itself when first seen.
- The pan-y touch action keeps vertical page scrolling free over the photo.

## Phone
Service cards become photo rows, steps a stepped list, quotes a swipe rail, areas compact chips. Menu: full cobalt sheet, big italic links.
