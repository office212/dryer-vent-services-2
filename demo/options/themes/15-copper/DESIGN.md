# 15 · COPPER: design system

One idea: **duct metal raised to jewellery.** An espresso room, bone type, and copper that behaves like polished metal:
wherever there is copper on the page, a specular highlight follows the visitor's light. Calm, precise, expensive.
Nothing is boxed, nothing is rounded, nothing bounces.

## 1. Colour (tokens in `:root`)

| token | hex | role |
|---|---|---|
| `--espresso` | #1a1512 | the page |
| `--umber` | #241d19 | surfaces: full-bleed bands (`.sec-surface`), fields, plates bar |
| `--ink` | #120e0c | footer, phone menu |
| `--taupe` | #4a3f37 | quiet lines (rules between rows, field borders). Never text |
| `--bone` | #efe7da | text, headlines, the logo plaque |
| `--sand` | #cdbfae | secondary text |
| `--copper` | #c77b4a | metal: hairlines, keylines, rings. Not for text |
| `--copper-hi` | #e9a877 | copper that must be read as text (labels, N°, links) |
| `--copper-lo` | #a25f36 | the shadow side of a metal gradient |
| `--glint` | #fff1df | the specular highlight only |
| `--verdigris` | #5f9a8d | one tiny accent: the dot on an "After" tag. Nowhere else |

Semantic aliases `--bg --text --text-2 --line --accent` are what components use. `.paper` (bone page, espresso text, copper
`#8a4c22`) flips them for long reading: articles are set on paper between the dark header and footer.

## 2. Type

- **Bodoni Moda** (optical size auto, 400 to 500, roman + italic): headlines only, never under 28px.
- **Jost** 300 to 500: everything else. Labels are Jost 500 caps, 13px, tracking .22em.
- Headlines mix roman and italic: `mix(text, it)` sets one phrase in italic (default: the last word). Only the h1's italic
  word is metal (`.metal`); h2 italics stay bone.

| role | class / element | size (phone → desktop) | weight | tracking | leading |
|---|---|---|---|---|---|
| home h1 | `.hero-title` | 13vw → 7.6vw, max 128px | 400 | -.015em | .96 |
| page h1 | `.page-title` | 40px → 88px | 400 | -.012em | 1.02 |
| section h2 | `.sec-title` | 36px → 76px | 400 | -.012em | 1.03 |
| statement | `.statement` | 29px → 54px | 400, italic part | -.005em | 1.16 |
| quote | `.quote p` | 28px → 44px (three length classes) | 400 | 0 | 1.24 |
| item title h3 | `.index-title`, `.step h3`, `summary` | 28px → 40px | 500 below 34px | 0 | 1.1 |
| numerals | `.step-no` | 104px → 184px italic, metal | 400 | | .8 |
| figures | `.figure dd` | 48px → 84px | 400 | -.01em | 1 |
| lead | `.lead` | 19px → 22px | 300 | 0 | 1.5 |
| body | `p`, `li` | 17px → 18px | 400 | .005em | 1.62 |
| label | `.label` | 13px caps | 500 | .22em | 1.4 |
| button | `.btn` | 14px caps | 500 | .2em | 1 |
| small | `.small`, captions | 14 to 15px | 400 | .02em | 1.5 |

## 3. Grid and rhythm

- `.wrap`: max 1360px, side margin `--m` = clamp(22px, 5.2vw, 84px). Twelve columns, gutter `--g` = clamp(16px, 2.2vw, 32px).
- Asymmetric two-column compositions: text on 1 to 7, the picture or the list on 8/9 to 12, or the reverse. Never centred.
- Section rhythm `--sec` = clamp(76px, 9.6vw, 152px) top and bottom; when two espresso sections follow each other the second keeps
  only 42% of its top padding, so the pause never doubles. Slow. Bands alternate espresso / umber.
- Spacing steps: 4 8 12 16 24 32 48 64 96 128.
- Corners are square. No shadows on content (only the logo plaque and the seal, which are objects lying on the page).
- Background: a faint brushed-metal grain (`--grain`, an inline SVG noise stretched sideways) and static pools of warm light
  (`.pool`) behind the hero, the reviews and the closing statement.

## 4. Components (the whole site is made of these)

1. **Label** `.label`: caps line led by a 36px copper hairline. Section labels carry a real figure ("6 services",
   "18 jobs", "103 Google reviews"), never an invented one.
2. **Headline** `.sec-title` / `.page-title` with `mix()`, revealed by rising lines (`data-rise`).
3. **Rule** `.rule` and every row's top line: a 1px copper hairline that catches the light.
4. **Frame** `.frame`: a photo, square, slightly warm-graded, with a 1px copper keyline set off by 8px (6px on phones);
   revealed by a mask (`data-mask`); caption `.frame-cap` in label style under it. Portrait 3:4 by default,
   `.frame-wide` 3:2, `.frame-tall` 2:3.
5. **Button** `.btn`: copper keyline, caps label, a fine drawn arrow; a copper sheet sweeps in on hover/focus (on touch it
   sweeps in once when the button enters the screen). `.btn-quiet` = taupe keyline, no fill. `.btn-small` for the header.
   Text link `.more` (caps + arrow, hairline underneath). Phone link `.call`.
6. **Index** `.index`: N° / Bodoni title / one line / arrow, between thin rules. Used for services (with the hover
   stage `.index-stage`), areas (`.area-list`), article lists, the 404 links.
7. **Plates** `.plates`: the before/after jobs as a horizontal row of diptych plates, "Job 01" to "Job 18", dragged
   with inertia and snapping. `before_after(ctx, d)` gives it to any page.
8. **Steps** `.steps`: three columns under large italic metal numerals, each column a little lower than the last.
9. **Figures** `.figures`: big Bodoni value over a caps label, rules between.
10. **Quote** `.quotes` (one large review at a time under a copper quotation mark, with controls) and `.review-list`
    (all reviews, two columns of quotes between rules).
11. **Questions** `.faq`: `<details>` between rules, Bodoni question, drawn plus that turns into a minus.
12. **Closing** `.closing`: the page's last statement in large Bodoni, the phone number in metal numerals, Book and WhatsApp.
13. **Seal** `.seal`: a dark disc with real text turning slowly around a small copper sunray dial ("5.0").
14. **Lists** `.checks` (copper lozenge markers), `.details` / `.zones` / `.ways` (definition rows between rules).
15. **Cards** `.cards`: framed photo, Bodoni title, one line. No boxes. (`.cards-wide` for landscape photos.)
16. **Form** `.form`: fields are a label over an underlined input on umber; focus draws the copper line.
17. **Paper** (bone surface): anything read at length or written on. Articles, the article list, the contact form
    `.sheet`, the booking `.calling-card`, the tips on the thank-you page. Everything else stays on espresso.
18. **Stations** (`station_list`): steps as lozenges on one copper line. Horizontal on wide screens, vertical on phones.
19. **Reasons** (`reason_list`): lead-in phrase and text between rules, for the service pages.
20. **Lightbox** `dialog.lightbox`: photo, count, caption, previous / next, close. Arrow keys, Home / End, swipe, Escape;
    focus goes back to the photo it came from.
21. **Shell**: header with the logo on a hanging bone plaque, caps navigation, phone, small Book button; full-screen phone
    menu; footer on ink.

## 5. Motion

- Slow and ease-out: `--ease: cubic-bezier(.16,.84,.3,1)`, 600 to 900ms. Nothing bounces, nothing loops except the seal.
- Three reveals only, each with a meaning: **type rises** (`data-rise`: lines come up from a mask), **photos unmask**
  (`data-mask`: bottom to top), **hairlines draw** (`data-draw`: left to right). Body text does not animate.
- All hiding for reveals hangs on `html.js` (set by a one-line script in the head, removed again if script.js never runs)
  and is skipped completely with reduce motion.
- The seal turns once in 80s; paused off screen, in a hidden tab and with reduce motion.

## 6. The signature: polished metal

Everything copper is marked `data-metal`. Its gradient has two layers: a fixed copper gradient and a warm-white radial
highlight placed at `--gx --gy`, the light's position in the element's own coordinates. `script.js` keeps one light:

- **Mouse / pen:** the light eases after the pointer (lerp .16). Each visible metal element (IntersectionObserver keeps
  the list) gets `--gx/--gy` = light minus its own top-left corner, so one light crosses the headline word, the
  hairlines, the frame edges, the buttons and the numerals at once. The seal's dial turns its sunray (`--ga`) to the light.
  Before the first move the light travels in and comes to rest on the headline's metal word. A very faint `.sheen`
  (a fixed, transform-only pool of warm light) follows it across the brushed surface.
- **Touch:** there is no pointer, so the light sweeps with the scroll: as an element travels up the screen its
  highlight crosses it from lower left to upper right. 
- **Keyboard:** the light jumps to whatever takes focus.
- **Reduce motion:** the light still follows the pointer but without easing; on touch it stays still.
- **No JavaScript:** the CSS defaults (`--gx: 30%; --gy: 20%`) leave a fixed, quiet highlight.

Second: the **plates** row (native scroll-snap for touch and keyboard, pointer drag with inertia for the mouse, a round
"Drag" cursor, arrows, a counter and a thin progress line). Its photos are held back (`data-src`, set by `HOLD_PLATES`) and asked for only
for the plates in view and the next two, as the visitor moves along; plates never reached are never downloaded. A check
that only scrolls down the page therefore reports the later plates as not loaded: step through the row to see them all. Third: the hero **Book button is faintly magnetic** (max 7px).
Fourth: the **services index** swaps the tall photo beside it as rows are hovered or focused.

Photos hidden by a mask or a clip are invisible to native lazy loading: script.js sets them to eager 1.5 screens early.
Any new clipped photo needs `data-mask` (or the same treatment), otherwise its frame arrives empty.

## 7. Phone

- One column, margin 22px. Header 60px: plaque, Book, Menu. The menu is a full-screen ink sheet: eight Bodoni links
  between rules, then Book, Call and the hours.
- Hero: label, h1 at 13vw on three set lines, intro, Book (fills with copper as it arrives) and Call as full-width
  buttons, then the framed photo with the seal sitting on its top edge.
- The Book button in the bar is a keyline on touch, so only one copper-filled button shows at a time.
- Tablet (720 to 899px): figures in three columns, the two area lists side by side.
- Index rows carry their own small framed photo (no hover on a phone). Plates are swiped (84vw each, the next one
  peeks). Steps become rows with the numeral at the left. Reviews are swiped, with the same arrows. Areas: two lists, stacked.
- Every target is at least 44px high. Nothing depends on hover.

- The homepage is tightened below 720px (the block before section 16 in `style.css`): service rows with a small photo,
  the two area lists side by side, shorter section padding, a two-column footer. All content stays.

## 8. The inner pages

| page | its own idea |
|---|---|
| services | `.suite`: six framed photos on two staggered columns |
| service | `.svc-grid`: the photo stays pinned while the headline and reasons pass; stations; the other five |
| areas | `.atlas`: per state one large, two, three; mirrored for New Jersey |
| area | `.panorama` across the page, `.gazetteer` of place names, the map as a framed plate |
| articles | one lead, a row of three, then `.folio`s on paper (one large, five small) |
| article | first photo across the dark / paper edge, pinned contents, drop cap, progress line |
| about | the van with a card laid over it, figures, statement, story in columns |
| FAQ | a large metal numeral follows the open question |
| gallery | `.gallery`: hangings of eleven, one large, four beside it, six narrow; mirrored every second time |
| reviews | the 5.0 at full height, one review as a headline, a wall of the rest |
| booking | `.calling-card` on paper; on phones a `.book-bar` once the card has left the screen |
| contact | the form as a sheet of paper beside the phone number |
| thank you | what happens next as vertical stations, tips on paper |
| 404 | the zero is a dryer vent; its louvres open |

Do not set `decoding="async"` on photos: while the light moves, async photos can wait seconds in an empty frame.

## 9. Helpers

`theme.py` helpers: `mix`, `label`, `frame`, `book_link`, `call_link`, `more_link`, `crumbs`, `page_header`, `section`,
`cta`, `faq_list`, `before_after`, `review_list`, `review_stage`, `stat_list`, `check_list`, `step_list`, `card_grid`,
`index_list`, `area_groups`, `lead_in`, `reason_list`, `station_list`, `metal_title`, `plates_section`, `closing_line`, `seal`, `stars`. Add `data-metal` to anything copper, `data-rise` to a headline,
`data-mask` to a frame, `data-draw` to a rule. Put long reading inside `.paper`.
