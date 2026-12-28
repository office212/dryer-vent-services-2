# ISOBAR: design system

One idea: air pressure drawn as contour lines. **Crowded lines = air is restricted. Even lines = air is clear.**
The homepage tells it once from top to bottom: it opens on a tight warm knot and closes on wide, even, cold lines.

## Colour (tokens in style.css :root)
- `--paper #eef0ea` page ground, chart paper · `--white` panels laid on the chart
- `--ink #0f2f3a` text, neatlines, one dark section (process) and the footer · `--mid #456570` secondary text
- `--line #b9c7c4` rules · `--contour #9db1af` quiet contours
- `--warm #e4572e` graphics only: the blocked state · `--warm-fill #c2401b` button fill (AA with white) · `--warm-text #ad3714`
- `--cold #2a7de1` graphics only: flow, the clear state · `--cold-fill #1a5fb8` closing band, links, focus ring
Warm and cold always carry meaning (blocked / clear). Never use either as plain decoration.

## Type
- Epilogue: h1 800, clamp 40 to 74px, line 0.98, tracking -0.04em. h2 800, clamp 34 to 62px. h3 700, 21 to 26px. Lead 18 to 21px. Body 17px (16 on phones), line 1.55.
- DM Mono 400/500: legends, tags, captions, dates; 14 to 15px, sentence case, no tracking. Never for sentences longer than two lines.
- No caps labels, no eyebrow above every heading.

## Grid and rhythm
Page margin `--gut` clamp(16px, 4vw, 56px), content max 1328px, 12 columns, 24px gap. Section space `--sec` clamp(56px, 9vw, 128px).
Left aligned throughout. Full-bleed chart bands alternate with ruled paper sections.

## Shape
- Panels are sheets: square corners, white, 1px ink border. No shadows.
- Buttons are closed contours: full round; on hover or focus a second, concentric line opens around them.
- Lines are 1px; every fifth contour is heavier (an index contour), as on a real chart.

## Components (helpers in theme.py)
- `chart()` / isobar_contour.py: contour drawings computed at build time from a height field. Text never sits on lines: use a panel or a paper plate.
- `page_header()`: chart band seeded from the page's path, white panel with breadcrumb, h1, lead, actions; photo in a thin frame at the right.
- `section()`: heading and lead in the left columns, body right or below. `cta()`: cold band with even lines, always the last thing on a page.
- `sym(name)`: plotting symbols. Circle family = air (cleaning, inspection), square family = duct work (repairs, installations), triangle family = birds (nest, guard).
- `stations()`: the six services as stations on a chart; `<details name>` so it works without JS. The contours round the open station turn warm.
- `before_after()`: two photos on one band. Closed contours crowd round the Before photo, even lines pass behind After. Stepper for 18 jobs.
- `step_list()`: weather fronts. Warm front (half discs), stationary front (alternating), cold front (triangles), then a clear-sky circle.
- `review_list()`: an observation log, ruled rows: name and date in mono at the left, quote at the right.
- `area_groups()`: New York = circles, New Jersey = squares. The homepage plots them on a schematic chart (`area_chart()`).
- `faq_list()`: ruled questions with a plus that becomes a minus. `check_list()`: rows marked with a small clear circle. `stat_list()`: figures, 800 weight.
- `card_grid()`: photo, title, line, separated by rules, no boxes.

## Motion
Slow drift in the hero chart only. State changes ease over about a second. Hover answers only on things you can press.
Reduce motion: the hero is a still chart; pressing it switches between two finished drawings.

## Signature interaction (hero)
Marching squares over a height field (cells about 13px, 30fps; phones 12px, 22fps), pixel ratio capped at 2, paused off screen or when the tab is hidden.
- The pointer is a moving pressure source: contours bulge round it.
- Press and hold anywhere on the chart, or the tag on the knot: the knot relaxes into parallel flow lines, warm turns cold, short pulses run along the lines, the tag changes from Restricted to Clear. Release: it slowly tightens.
- A tap (or Enter / Space) clears it, holds for a few seconds, then it tightens. With reduce motion a press toggles and stays.
- Without JavaScript a build-time drawing of the restricted state stands in and the tag is hidden.

## Phone
Header: logo, Book, Menu. Chart on top with the knot and its tag, white panel below, all in the first screen. Services become a ruled list that opens in place.
Before and After stay side by side; below 1240px the job stepper sits under the chart, not between the photos.  Fronts run down the left edge. Areas become two columns. Menu: full-screen sheet with the eight pages, Book and Call at the bottom.
