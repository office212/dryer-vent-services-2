# 12 · PANEL: design system

The dryer is an appliance, so the site is its ideal control panel: a warm grey face, black lettering, one orange signal.
Everything a visitor can do is a physical control (a dial, a key, a switch, a stepper), and everything the site says back
is printed on the panel or shown on a display. Flat, with a hint of relief. Never glossy.

Three rules that keep it honest:

1. **A lamp always reports a state** (selected, on, this step, this page). It is never a bullet or decoration.
2. **Orange is the signal, not a text colour.** It appears only on what is active or primary: the dial pointer, a lit lamp,
   the active tick, the Book key. Lettering is always ink (or light on ink).
3. **Legends label controls; headings are headings.** The small engraved capitals sit next to a control or name a module
   of the control cluster. They are never stacked above a heading as an eyebrow.

## Colour tokens

| token | value | role |
|---|---|---|
| `--panel` | `#e8e5de` | the face of the device: page background, things printed straight on it |
| `--raised` | `#f4f2ed` | plates (modules), keys, the knob, switch thumbs |
| `--recess` | `#d6d2c9` | trays, wells, switch tracks, unlit lamps |
| `--ink` | `#1b1b1b` | all lettering; also the instrument material: dial scale ring, display and window bezels, the base (footer) |
| `--label` | `#5b5a56` | secondary text and legends on panel/raised (5.5:1). On `--recess` use `--ink` |
| `--orange` | `#f0591b` | the one signal. Text on orange is always `--ink` (5.0:1) |
| `--orange-deep` | `#c2440c` | the side of the orange key (its travel) |
| `--lcd` / `--lcd-ink` | `#c9d3c0` / `#25302a` | displays; `--lcd-dim` `#4b5a4f` for the quiet line on a display |
| `--base-text` / `--base-dim` | `#e8e5de` / `#a8a59d` | lettering on ink (footer) |
| `--groove` | `rgba(27,27,27,.16)` + `0 1px 0 rgba(255,255,255,.7)` | engraved rules |

## Type

Geist (variable 200 to 700) and Geist Mono (400 to 600), from Google Fonts. Nothing else.

| role | desktop / phone | setting |
|---|---|---|
| Nameplate (home h1) | 76 / 40px | Geist 500, -0.04em, line 0.98 |
| Page h1 (inner) | 60 / 36px | Geist 500, -0.035em, line 1.0 |
| Module heading (h2) | 48 / 30px | Geist 500, -0.03em, line 1.04 |
| h3 | 22 / 19px | Geist 600, -0.01em |
| Lead | 19 / 17px | Geist 400, line 1.5, max 46ch |
| Body | 17 / 16px | Geist 400, line 1.55, max 68ch |
| Legend (engraved) | 13px | Geist 500, capitals, +0.08em, `--label`; 1px light text-shadow below |
| Readout | 15px (13px counters) | Geist Mono 400/500 on `--lcd`; display title Geist Mono 500 26 / 22px |
| Figure | 96 / 47px on the rating plate, 128 / 72px for step numbers | Geist 200, -0.05em, tabular: the very large light numerals (2020, 2,000+, 5.0, 103, step 1 2 3, the phone number) |

Real content keeps its own capitalisation (service names, headings). Only interface legends are set in capitals.

## Grid and rhythm

- Strict 8px unit. Spacing steps: 8, 16, 24, 32, 48, 64, 96, 128. Seams between plates in a tray are one unit (8px).
- Container: 1392px max, 24px side margin (16px on phones). Twelve columns in the head; modules snap to 4 / 6 / 8 columns.
- Sections are 112px apart on desktop, 88 on tablet, 64 on phone. Modules in a tray and sections printed straight on the panel alternate.
- Radii: plate 12, tray 20, key 8, well and display 8, bezel 10. Lamps and the dial are the only circles.

## Components (the whole site is built from these)

1. **Nameplate**: headline and intro printed straight on the panel, left aligned, no box. Ends in an engraved fact table
   (hairline grooves, small square index marks) and, where there is room, a vent field. Inner pages: the same, with the
   breadcrumb as a path on a small display chip above the h1 (`.crumbs`).
2. **Tray and plate**: a tray is a recessed field (`--recess`, inset shadow); plates are the raised modules inside it or
   straight on the panel (`--raised`, 1px highlight above, 1px shadow below, 12px radius). `.tray`, `.plate`.
3. **Dial** (home only, the signature): ink scale ring with ticks, a raised knurled knob with one orange pointer,
   six labels with lamps joined to their ticks by hairline leaders.
4. **Display**: an LCD in an ink bezel. Geist Mono, real words only. A counter line on top (`Service 01 / 06`), then the
   text. Small version: the chip (`.chip`) for counters, the breadcrumb path, the rating line.
5. **Key**: a raised key with real travel (2px down on press, its side disappears). Variants: `.key` (light),
   `.key-book` (orange, the primary action, ink lettering), `.key-sq` (square stepper key), `.key-wide`.
   Every key label is a legend; an arrow glyph is drawn, never typed.
6. **Lamp**: 8px. Off = recess with an inner shadow. On = orange with a soft glow that fades in.
7. **Switches**: slide switch (Before / After), segmented switch (New York / New Jersey), rocker (opens an answer).
   All are native inputs or `<details>`, so they work without JavaScript and from the keyboard.
8. **Stepper**: two square keys and a counter chip (`Job 01 / 18`, `Review 01 / 10`).
9. **Window**: every photo sits behind an ink bezel like a viewing window: 6px bezel, 10px radius, cover crop, no filters.
   Job photos are cropped square, 5:4 or 4:5, the van 3:2. In a before/after window the after photo lies
   underneath and the before photo is wiped off it. A caption or state tag sits on a solid plate, never on the photo.
10. **Rating plate**: a riveted plate of fields, legend above and a very large light figure below, divided by grooves.
11. **Rail**: the process. A recessed channel with three lamp sockets; the lamps light in order, each beside its step.
12. **Vent**: the perforated dot field (3px holes on the 8px grid). The only ornament. Used at the foot of the nameplate,
    on the closing module and as the grille of the base (footer).

13. **Keypad**: a tray of large keys that are links: the service areas (name, one line, arrow). Three across on desktop, two on
   tablet and phone; on a phone the keys carry the name only (`.keypad`).
14. **Review display**: one wide LCD, reviewer in a narrow column, the quote large beside it (`review_list(wide=True)`).

Plain pieces: engraved list (`.checks`, square index marks), groove (`hr`-like rule), text link (`.text-link`, underlined
with a drawn arrow), embed note (a blank display with a legend).

## Motion

- 120 to 200ms, mechanical: `--travel: cubic-bezier(.3,.7,.2,1)` for things that move from A to B,
  `--settle: cubic-bezier(.3,1.5,.5,1)` for the small overshoot of the dial and switch thumbs.
- Only state changes move: a key travels, a thumb slides, a lamp fades up, a display refreshes (one 120ms blink),
  the photo window wipes in the direction of the switch.
- No scroll reveals. The single timed sequence is the three process lamps lighting once when the rail comes into view.
- Reduce motion: no nudge, no wipe, no overshoot, lamps simply on. Everything still works.
- Nothing loops, so nothing needs pausing; the lamp sequence waits for the rail to be on screen.

## Signature interaction: the service selector

Six detents, 60 degrees apart, service 1 at twelve o'clock.

- **State** lives in six native radio inputs (`.sel-in`, one group). CSS reads `:checked` to turn the knob, light the lamp
  and tick, and show the matching readout on the display. So without JavaScript the labels still select, and the arrow
  keys still step through the services (native radio behaviour); focus draws a ring round the dial.
- **Mouse and touch**: grab the knob and turn; the knob follows the change in the pointer's angle around the centre (not
  its position, so it never jumps). A soft pull towards each detent makes the positions felt; the lamp and the display
  change the moment a detent is passed; on release the knob settles on the nearest detent with a small overshoot.
  A tap or click on the knob steps one detent on. A click on the scale ring jumps to that detent. `touch-action: none` is set
  on the knob only, so the page still scrolls from everywhere else. A short vibration marks each detent where supported.
- **Labels**: each is the `<label>` of its radio: click or tap selects it; the knob takes the short way round.
- **Invitation**: the knurled edge, the grab cursor, and one small nudge of the knob after load (skipped with reduce motion).
- **Display**: `Service 01 / 06`, the real title and description, and the Open page key (a real link to that service).

## Phone behaviour

- One column. The tray becomes a stack of plates in this order: dial, display, Book key, before/after window.
  The name of the selected service is on the display directly under the dial, so both are in view while turning.
- The homepage stays under 9 screens at 390 x 844.
- The dial is sized from the width (about 244px at 390): labels sit three above and three below, at least 48px tall.
- Header: logo plate, Book key, Menu key (60px, sticky). The menu is a keypad sheet under the header: eight keys in two
  columns, the current page latched with its lamp lit, then the Book key and the number.
- The rating plate is two by two. The process rail turns vertical.
- Every target is at least 44px. Nothing depends on hover.

## Helpers in theme.py (use these, do not re-invent)

`layout` · `page_header` (nameplate + crumbs chip + optional window) · `section` (heading left, body) · `plate` ·
`window` (photo in a bezel) · `key` / `book_link` / `call_link` / `more_link` · `cta` (closing module) ·
`faq_list` (rockers) · `before_after` (window + slide switch + stepper) · `review_list` (display + stepper) ·
`stat_list` (rating plate) · `check_list` · `step_list` (rail with lamps) · `card_grid` · `area_groups` (segmented switch) ·
`lamp()` · `chip()` · `vent()` · `ARROW`.
