# 10 · THE RUN — design system

One idea: **the page is the vent line.** A visitor follows one illustrated duct from a struggling dryer to an open hood,
and a rotary brush travels with them. Everything on the site is either *the duct* (a 2px navy tube that carries the eye),
*a thing on the duct* (a round porthole spot, an outlet, a gauge), or *proof* (a real photo in a rounded frame).

## The drawing rule (strict, never broken)

- Things you can touch have a **2px navy outline** (`vector-effect: non-scaling-stroke`, so it stays 2px at any size), a
  **flat fill**, round caps and joins, and simple geometry: circles, rounded rectangles, arcs.
- Soft matter has **no outline**: lint (grey clumps), air (white dashes on sky, sky fill inside a clean duct), heat
  (three orange waves), clouds.
- White = the object itself (dryer body, duct bore, gauge face, cards). Orange = the tool and the action (brush hub,
  rod, clamp, needle tip, buttons). Sky = air / outside. Lint grey = the problem. Cream-2 = cut structure (walls, slabs).
- No shadows, no gradients, no blur, no faces, no mascots. Gauges read words (RESTRICTED / CLEAR), never numbers.

## Colour tokens (style.css `:root`)

| token | hex | role |
|---|---|---|
| `--cream` | #f6f1e7 | page background |
| `--cream-2` | #ece5d6 | cut structure in drawings, quiet panels, table stripes |
| `--white` | #ffffff | objects, duct bore, cards, inputs |
| `--navy` | #1b3157 | every outline, headings, footer ground |
| `--ink` | #15202e | body text |
| `--slate` | #4a5873 | secondary text (6.4:1 on cream, 5.7:1 on cream-2) |
| `--orange` | #e8891c | fills only: buttons, tool parts, markers. Text on it is navy (4.9:1). Never orange text on cream. |
| `--orange-2` | #f3b25e | hover fill of the primary button |
| `--sky` | #cfe3f5 | air, the outside, the closing band |
| `--lint` | #b9b1a6 | lint clumps; `--lint-2` #ddd6ca = dust lining, dirty bore `--dust` #efe9dc |

## Type

- **Bricolage Grotesque** (variable; `wdth` 84, weight 800/700) for h1, h2, h3, numerals, gauge lettering.
  Tight: h1 `-0.035em`, line-height .92; h2 `-0.03em`, line-height .98; h3 `-0.015em`, 1.1.
- **Rethink Sans** 400/500/700 for text, navigation, buttons, labels.
- Scale (fluid, clamp): h1 home 46→108px · page h1 40→80px · h2 34→64px · h3 22→30px · lead 19→22px ·
  body 17px (16px on phones) / 1.6 · small 15px · label 14px/700, tracking .01em, sentence case (no all-caps eyebrows).
  The only uppercase on the site is instrument lettering (gauge words, BEFORE/AFTER tags): Bricolage 700, tracking .08em, ≥13px.
- Line length: text 34–62ch. Numerals in facts are Bricolage 800 with `font-variant-numeric: tabular-nums`.

## Grid and rhythm

- Content width 1320px, side padding `--pad` = clamp(20px, 5.2vw, 76px). Twelve columns, 24px gutter. Sections are split
  asymmetrically (5/7, 4/8, 7/5): never three equal cards in a row.
- Spacing steps: 8 · 16 · 24 · 40 · 64 · 104 · 168. Section padding block = clamp(72px, 9vw, 152px).
- Radii by rank: photo frames 28px (20px on phones) · cards and panels 20px · inputs 12px · buttons and tags 999px.
- Left-aligned everywhere. Only the closing band's heading may sit large across the page.
- Breakpoints: phone < 700 · tablet 700–1099 · desktop ≥ 1100 (full navigation from 1200).

## Components (the whole site is made of these)

1. **Duct** (`.duct`, CSS-drawn; SVG for elbows, tees): white tube, 2px navy walls. Heights: 10px (header run), 18px
   (branches, manifold), 28px (trunk). Dirty = dust fill with lint dots; clean = white; flowing = sky with white dashes.
   Couplings are 6px bands. It is the site's rule/divider: a section that needs a line gets a duct, not a hairline.
2. **Header run** (`.run`): the 10px duct under the header on every page. A small brush (`.run-brush`) travels it with
   scroll progress; behind the brush the duct is clean (white), ahead it is dusty with lint specks.
3. **Stage** (`.stage`): the pinned cutaway of the laundry room on the homepage (see “Signature”). Contains the world SVG,
   the gauge (`.gauge`), the step buttons (`.stepper`) and the draggable brush.
4. **Spot** (`.spot`): a round porthole (white, 2px navy ring; the dryer door) holding one drawn object. Sizes 56 / 104 /
   168px. Names: brush, clamp, hood, gauge, nest, cage (the six services) and dryer, elbow, manifold, page, speech,
   frame, clipboard, envelope, check, cap (page types). `spot(name)` in theme.py.
5. **Button** (`.button`): pill, orange fill, 2px navy outline, navy text 700, drawn arrow that slides 4px on hover.
   `.button.ghost` = white fill. `.button.small` = 40px high. `.phone-link` = text link with a drawn handset.
   `.more` = text link with the arrow and a 2px underline that thickens.
6. **Frame** (`.frame`): a real photo in a rounded 2px navy outline, object-fit cover. Captions are small tags
   (`.tag`: white pill, 2px outline) pinned to a corner. One treatment for every photo on the site.
7. **Before/after** (`.ba`): a frame with two photos; the divider handle is the brush (it spins as it is dragged); a range
   input underneath it for keys; BEFORE / AFTER tags; a job stepper (“Job 3 of 18”, round arrow buttons). Crop 4:5 (1:1.12 on phones).
8. **Speech card** (`.review`): white card, 2px outline, radius 20, a drawn tail at the bottom-left; five drawn stars;
   name in Bricolage 700. Cards are staggered, never a row of three equal boxes.
9. **Outlet** (`.outlet`): a link that hangs from a duct: stub + round register + label. Areas (manifold), services
   (branch), phone menu, footer lists, the 404 list.
10. **Step** (`.step`): numeral in a porthole ring + h3 + text. Sequences only.
11. **Question** (`.faq details`): row with a hinged flap marker that swings open; 2px rules between rows.
12. **Fact** (`.stats`): Bricolage numeral + label, separated by couplings. **Checklist** (`.checks`): ring-and-tick
    marker drawn in orange. **Page header** (`.page-header`): crumbs, spot, h1, lead, actions, optional frame.
    **Closing band** (`.cta`): sky ground, the hood with the open flap, air lines. **Footer**: navy, logo on a cream plate.
    **Form field** (`.field`): white, 2px outline, radius 12, label above. **Embed note** (`.embed-note`): sits on `map.svg`, a drawn street plan.
13. **Markers**: crumbs, small labels and captions start with a closed piece of pipe; lists of places are separated by
    orange rings. Never two bare lines (they read as an equals sign).
14. **Stations** (`.stations`): short reasons on a dusty riser, one orange outlet each. **Step run** (`.steprun`):
    numbered steps on one duct; the brush cleans it with scroll. **Rail** (`.rail`): an article's contents on the same riser.
15. **Branch row** (`.branchrow`): the other services as portholes hanging from a branch.
16. **Gallery** (`.gallery`, `.filters`, `.lightbox`): one large and several small frames, photo groups set in `SHOTS`
    (theme.py), a native dialog with arrows, swipe, Escape and a counter.

## Motion

- Scroll-linked and precise. The story is scrubbed by scroll position (eased toward the target, about .25s lag);
  the header brush follows page progress. Nothing else moves because the page scrolled: no fade-up reveals.
- Answers to actions: 160ms (hover, focus, press) and 240ms (open, close, swap) with `cubic-bezier(.2,.7,.2,1)`.
- Only these move on their own, slowly, and only while on screen: the heat waves and drum above the struggling dryer,
  the air lines once the vent is clear (story finale, closing band), and the brush in the wrong-turn drawing (404). All pause off screen and when the tab hides.
- Reduce motion: no loops, no scrubbing, no smooth scrolling. The stage shows one still per chapter (it switches when a
  chapter becomes current). Before/after, menu and questions still work, without transitions.
- No JavaScript: the stage shows the struggling dryer, chapters are plain text at natural height, the navigation is a
  wrapped list under the header, everything is visible.

## Phone

- Header 56px: logo, call button (handset in a ring), Book pill, menu button (a louvred vent cover; the louvres open).
  The menu is a full-screen cream sheet: a vertical duct with eight outlets (the navigation), then Book and Call.
- Story: h1 first, then the stage as a full-bleed strip (40svh, max 340px) that pins under the header while the text
  chapters scroll beneath it. The gauge (152px) sits in the strip's bottom-right corner; the drawn window
  is scaled to .7 on phones so the two never overlap. The brush can be dragged by thumb.
- Services (phone and tablet): the branch duct runs sideways; six portholes hang from it and the row is swiped. Each
  porthole shows the real photo with the drawn spot as a badge (no hover on phones). Reviews are a swipe row too.
  Areas: the two state branches stand side by side, outlets are 48px rows. Before/after is full width.
- The homepage stays at or under nine 844px screens: section padding is 44px, the footer is compact.
- Every target ≥ 44px. Body 16px. Nothing depends on hover.

## Signature: the scroll story (`.runstory`, script.js `story()`)

- Markup: `.hero-copy` (h1 + `.hero-rest`), `.stage`, `.chapters` (intro + three `.chapter` steps taken from
  `d['services'][0]['process']`). Desktop: the step list is one sticky panel beside the drawing (`.chapters` has
  `min-height: 330vh`, which is the length of the story; `measure()` places the anchors along it). Two-column grid, stage `position: sticky` in the right column (no JS pinning,
  so the scroll is never trapped). Phone: flex column, order h1 → stage (sticky) → rest → chapters.
- The world is one inline SVG, 2200×640 units, scaled to the stage height. The camera is a CSS `translate3d` of that
  SVG (compositor only). Geometry is generated in theme.py (`scene()`): centreline → walls, bore, offsets.
- Timeline `p` 0→4 from scroll: 0 hero · 1 Assessment & Testing · 2 Deep Brushing & Vacuuming · 3 Final Verification · 4 done.
  0–1 the dryer struggles (heat, lint, slow drum). 1–2 the needle swings and settles on RESTRICTED, three clogs
  are ringed. 2–3 the brush enters at the dryer, spins, travels riser → elbow → run; lint is pulled back and fades, the
  bore turns white behind it, the camera follows. 3–4 the brush withdraws, the flap swings open, the bore fills with sky,
  air dashes run and leave the hood, the needle sweeps to CLEAR.
- The brush waits, ringed with orange dashes, at the dryer from the first screen, and the gauge already reads RESTRICTED.
- Scroll anchors: chapter n starts when its numeral enters the lower third of the reading zone; `measure()` recomputes them.
- Ways in: scroll (wheel, touch, keys); drag the brush: it chases the pointer along the duct and the camera follows, so
  holding the pointer ahead keeps it running, and reaching the hood plays the finale; the page scrolls along with it.
  A tap on the brush runs it to the next moment. The brush is a `role="slider"` (arrows, PageUp/PageDown, Home/End).
  Step buttons 1·2·3 (desktop). A wheel or touch always cancels an automatic glide.

## Inner pages: one duct idea each

| page | how the duct shapes it |
|---|---|
| Services | one serpentine duct; each bend holds a service, its porthole sits on the bend. Phone: a straight riser |
| Service | photo with the drawn part on it; reasons on stations beside a real before/after; step run; branch row |
| Areas | the header porthole feeds a trunk with two legs, New York and New Jersey. Phone: two risers |
| Area | wide photo with the county tag; towns as large type; stations beside the map; the other areas on the manifold |
| Articles | 28 articles in four topics (`TOPICS` in theme.py) with a jump row |
| Article | contents rail that the brush cleans while reading; text column 34-62ch, photos wider than the text |
| Gallery | the before/after sits on the duct, then filters and frames |
| Reviews | rating first, then a staggered wall of speech cards |
| About | the van photo, the story, the checklist |
| FAQ | questions with hinged flaps |
| Booking | clipboard of facts beside the booking button, step run, a row of reviews |
| Contact | the ways to reach us, and a form whose top edge is a duct that clears as fields are filled |
| Thanks | sky ground (the air is outside), a large tick, the step run, tips on stations |
| 404 | the number drawn in ductwork: two clogged, capped 4s and a clean loop the brush circles; popular pages below |

Overlap rule for drawn joints: a tube is 32px outside and 28px inside, walls 2px. Where two tubes meet, share one wall
line exactly (`--t: 32px`, `--in: 30px`); never leave a step or a gap in the outline.
