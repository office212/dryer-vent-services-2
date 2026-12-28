# 19 · TICKET: design system

One idea: **the site is the tradesman's paperwork, lying on a desk.** Every page is a document (job ticket, work order,
route sheet, letter, comment card, notes pad, booking slip). The visitor does what you do with paperwork: tick boxes, tear off
a stub, flip through attached photos. Print quality, never grunge: thin blue rules, flat paper, clean ink.

## Colour (tokens in `:root`)

| token | hex | role |
|---|---|---|
| `--desk` | #e4d9c2 | the surface behind all paper (page background, with a faint grain) |
| `--desk-2` | #cfc2a3 | desk seen through paper: punched holes, perforation dots |
| `--paper` | #f5efe0 | ticket paper: every top sheet |
| `--paper-2` | #ebe2cc | paper in shade: resting index tabs, the back of a pile |
| `--white` | #fdfbf4 | photo-print border only |
| `--yellow` | #f7e7a6 | carbon yellow: second copies, the notes pad |
| `--pink` | #f3c9c4 | carbon pink: third copies |
| `--blue` | #1d3c8f | form blue: every rule, heading, field label, link, the footer folder |
| `--red` | #c8321f | stamp red: stamps, the Book button, hand-drawn circles. Never small text on yellow/pink/desk |
| `--green` | #1f7a4d | stamp green: CLEARED / RECEIVED, the After tab |
| `--pencil` | #3b3b3b | handwriting, ticks, secondary text |
| `--ink` | #171512 | typed entries and body text |

Blue is print, red and green are rubber stamps, pencil is the human hand. An element never mixes the roles.

## Type

- **Zilla Slab** 500 / 600 / 700: everything printed. Body 18px/1.55 (17px on phones), weight 500.
  h1 home `clamp(2.6rem, 6.1vw, 5.5rem)`/0.94, 700, tracking -0.015em. h1 inner `clamp(2.2rem, 4.6vw, 4rem)`.
  h2 `clamp(2rem, 3.9vw, 3.4rem)`/1.0, 700. h3 1.5rem/1.1, 700. Headings are form blue.
- **Spline Sans Mono** 400 / 500 / 600: what a typewriter or the printer's small type would set. Never under 14px.
  `.field-label` 14px/500, uppercase, tracking .08em, blue. `.typed` 16px/1.6 (15px in tight places), ink.
- **Kalam** 400: short handwritten entries only (the services written on the stub, a name on a comment card, a margin note).
  20 to 26px, pencil. Never for a sentence that must be read to understand the page.
- Numerals in fields are tabular. No italics.

## Grid and rhythm

- The desk has a gutter `--gutter: clamp(10px, 3.2vw, 60px)`. Sheets are at most `--sheet: 1320px` wide and centred.
- Inside a sheet: 12 columns on desktop, padding `--pad: clamp(16px, 2.2vw, 30px)`. Field padding 32px top (room for the
  label) and 20px elsewhere.
- Between documents on the desk: `--gap: clamp(42px, 7.6vw, 112px)`. Things that belong together overlap or touch.
- Rules: 1px blue inside a form, 2px blue for a frame, a 3px + 1px double rule under a letterhead. Radius is 0 on paper,
  2px on boxes, 6px on stamps and index tabs. Rotation only on stamps, prints and loose small sheets (under 1 degree for
  sheets, 2 to 8 degrees for stamps and prints).

## Components (the whole site is made of these)

1. **Sheet** `.sheet` (+ `--yellow`, `--pink`): flat paper with a tight contact shadow. `.carbons` adds the yellow and pink
   copies offset behind it.
2. **Form and field** `.form` > `.field` > `.field-label`: a ruled box with its label in the top-left corner. The grid gap is
   the blue rule. Entries are `.typed` (mono) or a heading.
3. **Doc strip** `.doc-strip` + `.doc-label`: the first line of every document says what kind of paper it is, reversed out
   of blue (Job ticket, Work order, Route sheet, Letter, Notes, Photos attached, Booking slip ...). Crumbs sit beside it.
4. **Stamp** `.stamp` (`--red`, `--green`, `--blue`): double frame, Zilla 700 caps, 4 to 8 degrees off, broken ink from an SVG
   noise mask, multiply blend. Real words only: 5-STAR GOOGLE RATED, SINCE 2020, CLEARED, RECEIVED, VOID.
5. **Hand marks**: `.tick` (SVG stroke drawn into a `.cb-box`), `.ring` (a hand-drawn circle around a figure or the current
   item), `.arrow` (pencil arrow on links), `.hand` (Kalam note).
6. **Checkbox** `.cb`: a real `<input type="checkbox">` with a 30px printed box. With `data-svc` it is part of the ticket.
7. **Perforation and stubs** `.perf-x` / `.perf-y` (dots and edge notches), `.ticket-stub` ("Your ticket"), `.tear`
   (the phone strip that tears off) and `.pocket` (the same strip, settled at the bottom of the screen).
8. **Print** `.print`: a photo with a white border; `.print-tab` index tab (Before red, After green); `.clip` drawn paper clip.
   All job photos are shown this way, cropped 2:3 or 3:4 with `object-fit: cover`.
9. **Buttons and links**: `.btn--book` is the stamp button (solid red, inner frame, presses down); `.btn--line` is a ruled
   form button (blue frame, mono caps); `.more` is a text link with the pencil arrow. Text links are blue, underlined.
10. **Index tabs** `.tabs .tab`: the navigation, as file tabs standing on the top edge of the letterhead; the Book tab is red.
    On phones the tabs become the menu sheet `.menu` (a ruled list on paper that slides down).
11. **Document kinds built from the above**: work order `.wo`, three-part form `.parts`, letter `.letter`, comment card
    `.comment`, route sheet `.route`, notes pad `.notes`, booking slip `.slip`, folder footer `.folder`.

## Motion

Small and physical, and almost always an answer to the visitor: ticks draw (0.32s stroke), handwriting is written
left to right (steps), stamps thump (0.26s, scale 1.8 to 1 with a small overshoot) when their document arrives, paper
slides (prints swap, the menu sheet drops, the stub tears and falls). No fade-up on sections, no parallax, no loops.
Reveal states are only ever hidden from `html.js` and only inside `prefers-reduced-motion: no-preference`; with reduce
motion everything is simply there and state changes are instant.

## Phone

One column of documents, 10px of desk left and right; the homepage stays under 9 screens (390 x 844).
- Letterhead: logo, Call, Book, Menu. The job ticket stacks Job, Description, Rating, then the six boxes two across, so
  they start on the first screen; the stub follows below a horizontal perforation, then the tear-off strip.
- Work orders and comment cards are strips to swipe (scroll snap, the next sheet peeks in, focusable for arrow keys).
- Prints lie side by side; the arrows sit beside the count and the job numbers become one row that slides.
- The document label of a sheet becomes an index tab on its top edge; on the desk it shares a line with the "view all" link.
- The route sheet keeps its two columns (New York, New Jersey). Process steps set number, heading and tick on one line.
- Left out on phones because the same facts stand elsewhere on the page: the stub's hours and second phone number, the
  third paragraph of the letter, the three figures under the van.
- The pocket strip appears once you scroll past the ticket. While you are still on the ticket it is one slim line
  (`.is-slim`: the newest service, Book) so it does not cover the boxes. No hover needed; targets are 44px or more.

## Signature interaction: build your ticket

- Every `input[data-svc]` (the six boxes in the hero ticket, and the "Add to your ticket" box on each work order) is one
  shared state, kept in `sessionStorage` (`dvs-ticket`), so it survives page changes.
- Ticking draws the tick by hand and writes the service in Kalam onto the stub list `[data-ticket-list]` ("Your ticket",
  beside the form on desktop, below it on phones). Unticking erases the line. The stub's button leads to the booking page.
- When the stub is out of sight and something is ticked, the pocket strip at the bottom carries the ticket
  (`[data-ticket-summary]`, newest entry first) with Call and Book. `[data-ticket-out]` on the booking page lists the ticked services again.
- Keyboard: Tab to a box, Space ticks. Screen readers hear the list change (`aria-live`). Without JavaScript the boxes
  still tick (CSS) and the Book button still works. With reduce motion the tick and the writing appear at once.

Second interaction: **the tear-off strip** `.tear` under the ticket. Click, tap or press Enter: the strip rips at the
perforation, falls and settles as the pocket strip fixed to the bottom of the screen (the yellow carbon copy with the
number stays behind on the ticket). The cross on the pocket puts it back. State is kept in `sessionStorage` (`dvs-stub`).
Without JavaScript the strip is a plain `tel:` link.

Third: **Photos attached** `.prints`. Two prints in a pile with Before / After tabs; click or tap the one behind to bring
it forward. Eighteen numbered jobs: the current number is circled by hand; arrows, the numbers, or the left/right keys
change the job, and CLEARED is stamped on each After print.

## Build notes

- `layout(ctx, meta, body, current)` is the shell. Page functions are wrapped at the bottom of `theme.py` so the shell can
  read the real opening hours from `d`: keep that block last.
- Shared helpers: `page_header`, `section`, `cta` (booking slip), `faq_list` (notes pad), `before_after` (prints),
  `review_list` (comment cards), `stat_list`, `check_list` (hand-ticked list), `step_list` (three-part form),
  `card_grid`, `area_groups` (route sheet), `stamp`, `checkbox`, `field`, `more_link`, `book_link`, `call_link`.
- No invented entries: no dates, ticket numbers, technician names, signatures or barcodes in any field.
