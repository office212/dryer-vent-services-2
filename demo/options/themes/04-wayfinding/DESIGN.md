# 04 · WAYFINDING: design system

One idea: the site is a station. Black enamel signs hang on a tiled wall, the six services are lines with route
bullets, the twelve service areas are stations on a line map, and facts arrive on a split-flap board.
Everything is flush left, square-cornered and set in one signage family. Colour only ever means "a line".

## Colour (roles)

| token | value | role |
|---|---|---|
| `--sign` | #111111 | sign plates, header, board, footer, text on the wall |
| `--white` | #ffffff | type and stripe on signs, enamel plates (inverse signs), map panel |
| `--tile` | #f3f1ea | the station wall = page background, with a faint running-bond tile grid (`--grout` #dfdccf) |
| `--steel` | #a7a9ac | frames, rails, hangers, secondary text on black |
| `--steel-lt` | #dcdddd | the car interior band behind the reviews |
| `--ink-2` | #45474b | secondary text on the wall |
| `--c` orange #ff6319 | line C · Dryer Vent Cleaning (also the New York line on the map) |
| `--r` blue #0039a6 | line R · Repairs & Rerouting (also the New Jersey line on the map) |
| `--n` green #00933c | line N · New Installations |
| `--a` yellow #fccc0a | line A · Airflow Inspection (black letter) |
| `--b` red #ee352e | line B · Bird Nest Removal; also every page-closing exit = booking (exits to a station page are white plates) |
| `--g` purple #b933ad | line G · Bird & Pest Guards |
| `--exit` #d92a23 | the red of the booking buttons: line B, deepened so white button text passes AA at any size |

Rules: route colours appear only as bullets, line strokes, markers and the red exit. Never as text colour, never as
a tint or gradient. White text on red only at 19px bold or larger. Letters come from the service names
(Cleaning, Repairs, New, Airflow, Bird, Guards) and never pair a letter with the colour a real line uses.

## Type

Overpass (variable 400 to 900) for everything; Overpass Mono 500/700 for the board, counters and platform labels.

| use | size | weight | tracking / leading |
|---|---|---|---|
| station sign h1 (home) | clamp(2.5rem, min(8.7vw, 14.4vh), about 7.9rem) | 800 | -0.022em / 0.92 |
| station sign h1 (inner) | clamp(2.1rem, 5vw, 4.25rem) | 800 | -0.018em / 1.0 |
| section sign h2 | clamp(1.75rem, 3vw, 2.75rem) | 800 | -0.01em / 1.02 |
| h3 / row titles | 1.25 to 1.75rem | 800 | -0.005em / 1.15 |
| lead | clamp(1.19rem, 1.6vw, 1.44rem) | 500 | 1.42 |
| body | 1.0625rem (17px), phones 1rem+ | 400 | 1.6 |
| sign buttons | 1.19rem to 1.31rem | 800 | 0 |
| mono label | 0.8125 to 0.875rem, upper case | 500/700 | 0.08em |
| board flap | Overpass Mono 700, cell 24x36 (desktop), 21x32 (phone) | | |

Mixed case on signs, like real station signs. Upper case only on the flap board and on mono labels.
Figures are tabular. Nothing under 13px.

## Grid and rhythm

- Container `--max` 1280px (1440px from 1680px up), gutters clamp(16px, 4vw, 56px), 12 columns, 24px gaps. Everything aligns to the left edge.
- The wall tile is 96x48px. Vertical spacing uses the tile: 24 / 48 / 96 / 144px (`--s1` to `--s4`).
- Square corners everywhere (enamel plates). Only bullets and station dots are round.
- Band sequence on the homepage: wall, wall, black (posters), wall, wall, steel (car), wall, wall, red (exit),
  yellow platform edge, black (footer).

## Components

1. **Sign** `.sign`: black plate, white stripe near the top edge (`--stripe`), bold white type. Variants:
   `.sign--hero` (home h1 + the six lines as a second module row), `.sign--station` (inner page header with crumbs,
   optional bullet), `.sign-head` (section heading plate with an arrow), `.sign--inv` (white plate, black stripe and type).
2. **Route bullet** `.bullet .b-c|r|n|a|b|g`: coloured disc, one letter, always followed by its text label.
   Sizes via `--d`. `.tag` is the rectangular line tag used for the two map lines (New York, New Jersey).
3. **Sign button** `.btn`: a small sign with stripe and arrow. `.btn--exit` red (always the booking action),
   `.btn--plate` white inverse (call, secondary), `.btn--sm`. Arrow nudges 4px on hover/focus. `.more` = text link with arrow.
4. **Split-flap board** `.board`: steel frame, black face, mono flap cells split in the middle. Signature 1.
5. **Lines table** `.lines`: one row per service: bullet, name, description, arrow, with the service photo shown in the
   poster beside the table (desktop) or as a thumbnail in the row (phone).
6. **Poster** `.poster`: the one photo treatment: steel frame, photo cropped to the frame (2:3 portrait, 3:2 landscape),
   black caption plate below. Before/after is two posters that roll like station ad scrollers. Controls: a job line of 18 stops that works as a slider (press, drag, arrow keys, Home/End),
   previous/next keys, click a poster for the next job, swipe sideways on a phone; the job number is a pair of big flaps.
7. **Strip map** `.strip`: a line in the service colour with numbered stops for every process (horizontal, vertical on phones).
8. **Number plates** `.plates`: figures as black square plates with huge numerals and a label.
9. **Car cards** `.cars`: reviews as wide placards in a rail, scrolled sideways (drag, swipe, buttons, keys).
10. **Line map** `.map` + rollsign `.roll`: two lines, twelve stations, an interchange and a station sign. Signature 2.
11. **Customer information** `.info`: questions as enamel rows that open (details/summary).
12. **Exit** `.exit`: the red sign band that closes every page and leads to booking; yellow platform edge above the footer.
Also: `.checks` (check list), `.reasons` (bold lead-in + sentence), `.embed-note` (stand-in panel with a pale line drawing).

## Inner pages (one layout idea each; all start with `station_sign` + `page_top`)

The sign holds crumbs, h1 and an optional module row; the first content hangs directly under it (no empty wall).

| page | idea | classes |
|---|---|---|
| services | line directory: each service drawn as its line with its three real process steps as stops | `.routes .route` |
| service | the line drops out of the bullet in the sign and runs down the page to the exit; reasons, numbered steps and transfers are stops on it | `.trunk`, `.trunk-at`, `.trunk-steps`, `.transfers` |
| areas | the line map, then both lines as rows of picture stations; on phones the vertical lines replace the map | `.stoprow` |
| area | sign with the stations of its line (`.platform`; a phone shows three), places served as local lines | `.locals`, `.local-why`, `.coverage-grid` |
| articles | notice board: one lead, four posters, a two-column list, a field that filters | `.notices .nb`, `.find` |
| article | white sheet hanging from the sign, max 40em measure; the h2s are stops on a line that fills while reading, on phones a line under the header | `.prose`, `.toc`, `.readline`, `.keep-list` |
| about | van poster with figures, story beside the way they work, timetable | `.van`, `.story-grid`, `.timetable` |
| FAQ | the big i and the question rows | `.info-page` |
| gallery | tiled wall with white grout, seven double tiles (4 / 10 / 17 / 22 / 31 / 34 / 41); full-height lightbox with keys, arrows, swipe, Escape | `.gallery .shot`, `.lightbox` |
| reviews | figures in the sign module, ten car cards in columns, stand-in | `.figures`, `.reviews` |
| booking | ticket machine: steel frame, big red key, two white keys | `.machine`, `.mkey` |
| contact | white form sheet, service choices with their bullets, three signs for the other ways | `.sheet`, `.form`, `.way` |
| thanks / 404 | arrival check / flaps and a line that runs into a buffer stop | `.arrived`, `.e404`, `.deadend`, `.lost-stops` |

## Motion (brisk, mechanical, transform/opacity only)

- Flaps flip (70 to 90ms per flap), row after row, left to right.
- Markers slide along lines (map 420ms, job line 300ms, strip map fills once when it enters the screen).
- Posters and the station sign roll vertically (360 to 420ms, `cubic-bezier(.3,0,.15,1)`).
- Arrows nudge 4px (120ms). The phone menu sign drops (240ms).
- Nothing fades up on scroll. Loops (only the board) pause off screen and when the tab is hidden.
- Reduce motion: no flips, no rolls, no auto cycling; every state change is instant and all controls still work.
- No JavaScript: the board is a static list of every fact, the map stations are plain links and all twelve station
  signs are listed above the map; posters show job 1.

## Signature interactions

1. **Split-flap board** (hero). Four slots; each slot holds two or three real facts (trust line, Google figures, hours).
   On load the flaps flip in row after row; every few seconds one slot flips to its next fact. Click or tap a slot to
   flip it; the "Flip" key on the board flips all slots (keyboard). Screen readers get the full list of facts instead.
2. **Line map** (service areas). SVG lines (New York orange, New Jersey blue, a transfer link at Staten Island) under
   HTML stations. On wide screens the station sign is one long platform sign hanging over a full-width map; on tablets
   it stands beside the vertical map. When the map first comes into view the marker runs down the line from Five Towns to
   Staten Island, once, as the invitation. Hover, focus or tap a station: the marker slides along the line and the black station sign rolls to
   that area (name, description, exit link, previous/next station). Arrow keys travel along the line, Home/End jump
   to the ends, Enter opens the area page. Touch: first tap selects, the exit link (or a second tap) opens the page.
   Phones get their own vertical drawing of the same map.

## Phone

- The logo plate hangs below the header band at the top of a page and folds into it on scroll (all sizes).
- Header sign stays on top: logo plate, call, red Book module, Menu. The menu is a full black directory sign that drops
  from the header: eight destinations in big sign type with arrows, the six lines, call and book.
- Hero: sign with the h1 on three lines, lead, Book and Call side by side, rating, then the board (16 cells wide, facts wrap
  onto two rows).
- Lines table becomes stacked rows with a small poster thumbnail; posters stay side by side; the strip map and the line
  map turn vertical; car cards swipe; tap targets are 44px or more; nothing depends on hover.
