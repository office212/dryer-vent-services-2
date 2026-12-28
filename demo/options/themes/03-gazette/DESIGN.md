# GAZETTE: design system

One idea: the site is a newspaper front page. Photos are printed in real halftone dots; the reader develops them into colour.

## Colour (style.css :root)
--paper #f2ede3 page · --paper-2 #e9e2d4 tinted boxes · --ink #16130f text, ticker, facts box, footer · --rule #1a1714 rules
--grey #5f584f captions and secondary text (halftone grey darkened until it passes AA) · --red #c8281e the only spot colour:
edition band, drop caps, Book. Never add a second accent. The photos and the logo bring all other colour.

## Type
Gloock (400 only): headlines. Case and size do the work, never bold. Line height .92 to 1.05, tracking -.015em when large.
Newsreader: text 18px/1.5 (17px phone); italics for decks, captions, standfirsts.
Libre Franklin 600-800: navigation, buttons, small labels, 13 to 15px, caps with .06em tracking. Use sparingly.
Scale: banner 11.4vw (two full-width lines) · nameplate 5.6vw · section 40-76 · story 26-52 · small story 22-26 · text 18 · caption 15-16 · label 13-14.

## Grid
12 columns, container up to 1560px, gutter --pad (16 to 48px), column gap --g (24 to 40px) with a hairline in the middle of the
gap (`.col` children). Section rhythm --s (48 to 96px). No rounded corners, no shadows. Rule vocabulary: hairline between items,
double rule (thick + thin) opens a section, dashed border only for coupons.

## Components
- edition band (red), nameplate with ears (home only), sticky bar with navigation, ticker (ink, can be paused)
- `flag()` section opening: double rule, large h2 left, italic standfirst right
- `plate()` halftone photo with italic caption and, when it stands alone, a "Show in color" button
- `story` linked item: plate, headline, text; the headline underline draws on hover; hover develops its photo
- `before_after()` photo with a draggable divider, job counter, previous/next, six thumbnails on desktop
- `step_list()` large numerals with hairlines (a real sequence) · `stat_list()` facts box, ink
- `review_list()` letters: red initial, name in small caps style · `.notice` classified box, one reversed in ink
- `faq_list()` details with a plus that becomes a minus · `cta()` coupon with dashed border and drawn scissors
- `.button` red with an inner keyline, `.button.line` ink outline · `check_list()` hairline list with a square bullet
- form fields: underlined, no boxes

## Signature: developing photos (script.js, Plate)
A canvas over each `[data-plate]` photo is drawn as a true 45 degree halftone: ink dots on newsprint, sized by the photo's own tone
(levels stretched per photo). The colour photo lies underneath. Developing punches a second dot grid out of the canvas, growing
outward from the pointer and following it, so colour arrives dot by dot.
- Mouse: entering starts it at the entry point; leaving prints it again; a click keeps the color.
- Touch: after the first scroll a photo develops as it reaches reading height; a tap prints or develops it from the finger.
- Keyboard: the caption button (aria-pressed); inside links, focus develops the photo.
- Invitation: the lead photo (the van: its orange and blue make the strongest contrast with print) has one spot already in colour (`data-spot`), and the button beside its caption.
- Reduce motion: the same states, switched at once. No JavaScript or a blocked canvas: plain colour photo.
Before/after photos are always in full colour, so the proof stays readable.

## Motion
Ticker, developing photos, underlines that draw, one short sweep of the before/after divider when first seen. Nothing else.
Plates are drawn only near the screen and only loop while changing. The ticker stops off screen and in a hidden tab.

## Phone (under 1080px the menu; under 760px one column)
Sticky bar: logo, Book, Menu. The menu is an index page: eight large headlines on rules, call and book below.
The first story runs large; the other services become rows with a small photo. Notices are two columns of names,
the four short letters scroll sideways.
Aim: homepage under 9 screens.
The van leads the front page, so Who We Are uses the airflow inspection photo instead of repeating it.
