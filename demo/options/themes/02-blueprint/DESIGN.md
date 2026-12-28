# 02 · BLUEPRINT — design system

One idea: **the site is an engineer's drawing set.** Every page is a sheet (frame, fine grid, title block). Every section
is a drawing on that sheet: a section, a legend, a schedule, details, notes. Nothing is a "card". Things are ruled,
keyed and dimensioned. Sheets alternate between a blueprint print (blue, light lines) and drafting paper (cream, blue ink).

## Colour tokens (style.css `:root`)

| token | value | role |
|---|---|---|
| `--blue` | `#0b3a82` | blueprint sheet (page background) |
| `--deep` | `#082b63` | panels on blue: header, footer, title blocks, legend card |
| `--line` | `#eaf2ff` | drawing lines and text on blue |
| `--line-2` | `#b9cdf0` | secondary text on blue (captions, descriptions) |
| `--yellow` | `#ffd84d` | marker: callout balloons and leaders, the selected part, calls to action. Never body text. |
| `--red` | `#ff6b57` | red pencil: problem markings only (lint, crushed hose, nest, "as found"). Lines and plates, never small text. |
| `--paper` | `#f4f1e8` | drafting paper sheet |
| `--paper-2` | `#e9e4d4` | panel on paper (table head, print mat) |
| `--ink` | `#0b3a82` | lines and text on paper |
| `--ink-2` | `#3f5889` | secondary text on paper |

Each sheet sets tone variables (`--bg --fg --fg2 --rule --rule-2 --panel --focus`), and every component reads only those,
so any component works on `.sheet` (blue) and `.sheet.paper`. Yellow on paper is used as a highlighter fill behind ink text
and as the button fill with an ink border. Grid: 16px minor / 96px major lines, very faint, centred on the sheet.

## Type

| role | face | size / leading | notes |
|---|---|---|---|
| h1 (sheet title) | Barlow Condensed 600, caps | home: 116/1344 of the sheet width (15.4vw on phones); inner pages clamp(44px, 6.4vw, 96px) / .92 | tracking .005em |
| h2 (drawing title) | Barlow Condensed 600, caps | clamp(40px, 5vw, 72px) / .95 | always sits on a 2px rule; note line under the rule |
| h3 (item, detail title) | Barlow Condensed 600, caps | 26–34px / 1.02 | tracking .015em |
| figures | Barlow Condensed 600 | clamp(56px, 7vw, 104px) | only inside a dimension line |
| lead | IBM Plex Sans 400 | 20px / 1.5 (17px phones) | max 34em |
| body | IBM Plex Sans 400 (600 for strong) | 17px / 1.6 (16px phones) | max 68ch |
| label / sheet data | IBM Plex Mono 500, caps | 13px / 1.35, tracking .08em | never smaller than 13px |
| buttons, nav | Barlow Condensed 700 / 600, caps | 20px / 17px, tracking .06em | |

Three families only. No italics. Numerals in tables are tabular.

## Grid and rhythm

- Sheet frame: a 1px line inset `--frame` (8px phone → 24px desktop) on the left and right of every sheet; content inset `--pad` (20px → 48px).
  Max content width 1344px (1600px cap for the home sheet).
- 12 columns, 24px gutter (4 columns, 16px on phones). Compositions are asymmetric: 4/8, 5/7, 7/5. Never three equal cards.
- Spacing steps: 4 8 12 16 24 32 48 64 96 128. Sheet padding top/bottom clamp(38px, 7vw, 100px), 34px on phones.
- Corners are square everywhere. Only balloons and detail marks are round. No shadows, no gradients, no blur.

## Components (the whole site is built from these)

1. **Sheet** `.sheet` / `.sheet.paper` — a full-width band with grid and frame. `section(title, body, sid, lead, cls, kind, note)`.
2. **Drawing title** `.dt` — h2 in caps on a 2px rule; under the rule a mono note line: drawing type at the left ("Legend",
   "As found / As left", "Details A–C", "Title block", "Field notes", "Schedule", "General notes"), a true count at the right.
3. **Title block** `.titleblock` — ruled cells, each a mono caption over a value. Corner of the home sheet, the top of every
   inner page (`page_header`), the About panel, the footer.
4. **Balloon** `.balloon` / `.no` — a numbered circle keyed to a legend. Yellow ring on blue; filled yellow when selected. Ink ring on paper.
5. **Legend table / schedule** `.schedule` — ruled rows: No. · Item · Description · arrow. Whole row is the link; hover lays
   a yellow marker stroke behind the item. Services (with a framed reference photo), service areas, 404 links, related articles.
6. **Print** `.print` — every photo is a print pinned on the sheet: square crop box, 1px frame set 8px off the photo, corner
   ticks that overshoot the frame, a mono caption under it, optional tag plate (As found = red plate, As left = yellow plate).
   Photos are shown in natural colour, slightly desaturated. One treatment, everywhere (`card_grid`, gallery, page photo).
7. **As found / As left** `.ba` — the pair of prints for one job plus the job register (18 numbered cells, prev/next, arrow keys).
8. **Detail** `.detail` — a framed drawing cell with a lettered mark (A, B, C) and a title rule. Process steps (`step_list`).
9. **Dimension** `.dim` — a real figure set between extension lines and arrowheads, label under it (`stat_list`). Also carries the phone number in the closing sheet.
10. **Field note** `.note` — a review on ruled paper: mono header (source, date, stars drawn as ticks), text, name (`review_list`).
11. **General notes** `.gnotes` — numbered notes; on the home sheet all open, on the FAQ page as a ruled accordion (`faq_list`).
12. **Check list** `.checks` — drawn square with a tick. **Button** `.button` (yellow, square, arrow = dimension arrowhead),
    `.button.line` (outlined), **link** `.more` (underline + arrowhead). **Form field**: mono caption over a ruled box.
13. **Closing sheet** `.closing` (`cta`) — h2, the phone number as a full-width dimension, book / call / WhatsApp.
14. **Header strip** and **footer title block** — see Shell.

## Shell

- Header: a sticky title strip on deep blue, 72px (60px phones), cells divided by 1px rules: the real logo on a paper plate,
  the eight navigation entries (Barlow Condensed caps, current page marked with a yellow tick line), the phone number, a yellow Book cell.
- Phone menu (below 1100px): Call · Book · Menu cells stay in the strip. Menu opens a full sheet under the strip: the eight entries
  as a numbered index in 34px caps on ruled lines, then the phone number and a full-width Book button. Rules draw in, focus is
  trapped, Esc closes. Without JavaScript the navigation is a plain wrapped list under the strip.
- Footer: a title block across the sheet: logo plate and address, Explore, Services, Get in touch, then the base line.

## Signature interaction — the keyed section drawing (home, first screen)

Drawn in SVG by `drawings.py` (pure geometry; all lettering and balloons are HTML laid over it, so text never scales below 13px).

- What is drawn: a section through the vent line: dryer (elevation, drum and blower hidden lines), crushed transition hose inside a
  red revision cloud, rigid elbow, the run under the joists with lint in red pencil, the hatched outside wall on its footing, the
  hood, an airflow meter in the exhaust. A dashed circle at the hood is enlarged as **Detail A**: hood, damper flap (open, closed
  position in phantom lines), a nest in red pencil, the pest guard as a wire cage in section.
- Line discipline: three weights only (2.4 cut and ground / 1.5 visible object / 0.8 hatch, ribs, hidden, leaders). Hidden = dashed,
  alternate position = phantom. 45° hatch at 9 units. Red pencil only for problems. Yellow only for callouts and the selected part.
- Six balloons, one per service (1 run = cleaning, 2 crushed hose = repairs, 3 hood = installations, 4 meter = inspection,
  5 nest = bird nest removal, 6 cage = bird and pest guards).
- On load the sheet draws itself in about two seconds (heavy lines, then objects, hatch stroke by stroke, red pencil, leaders,
  balloons), small chevrons then travel along the duct, and the key steps once through 1 to 6 so the visitor sees what it does.
- Hover, focus or tap a balloon or the part itself: the part turns marker yellow and the legend card shows the service's real
  name, description and link. Arrow keys (and Home/End) move between balloons; the card has previous/next buttons. Over the drawing
  the cursor is a drafting crosshair (two short hairlines that follow the pointer).
- Three layouts from two drawings: ≥1280px one sheet in proportion (container units: headline top left, detail top right, section along
  the floor line that runs to the frame, legend standing on the floor); 760–1279px headline above, drawing full width with the legend
  in its upper left; phones a compact drawing (section above, detail below) at 1:1, and the legend is a swipeable row of six cards
  that stays in sync with the balloons in both directions.
- Reduce motion: no draw-in, no travelling chevrons (they are placed still), no tour; selecting works, instantly. No JavaScript: the
  drawing is complete and the legend is a plain list of the six services with their links.

## Motion rules

- One idea: **lines draw in.** Drawing-title rules, schedule rules, dimension lines and print frames extend when they enter the
  screen (transform only, 500–700ms, `cubic-bezier(.6,.1,.3,1)`). Text and photos are never hidden for a reveal.
- Hover = a marker stroke or an arrow that advances 4px. No scale, no lift, no fade-up, no parallax.
- Loops (the chevrons) pause when the drawing is off screen or the tab is hidden.
- `prefers-reduced-motion`: everything is in its final state; transitions under 1ms.

## Phone behaviour

- Frame 8px, content 20px, body 16px, labels 13px, tap targets at least 44px.
- Headline in three lines (15.4vw), intro, Book and Call side by side, then the drawing edge to edge inside the frame.
- The home sheet stays at nine screens or fewer: the service rows drop their description (it stands in the legend just above), the
  areas sit side by side as two name columns, the field notes are a swipeable row, process drawings show their telling part beside the text. The two prints of a job stay side by side.
  The job register is a 6 × 3 grid of 44px cells; the prints can be swiped. Title blocks fold to two columns. Nothing depends on hover.

## Files

- `theme.py` — FONTS, `layout()`, shared helpers, the fifteen page functions. `drawings.py` — the SVG drawings (loaded by theme.py; not published).
- `style.css`, `script.js` — plain CSS and JavaScript, no library.
