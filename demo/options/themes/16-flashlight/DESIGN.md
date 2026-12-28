# 16 · FLASHLIGHT: design system

One idea: **the site is a house at inspection time, and light is the only ornament.**
Dark rooms hold what is *found* (the duct, the proof, the checklist, the coverage). Lit rooms hold what is *said*
(what we do, who we are, reviews, answers). Orange is the lamp: it marks only things that act (book, call, ticks, beacons).
Nothing slides, bounces or scales in. Things get lit.

## 1. Colour tokens (roles)

| token | value | role |
|---|---|---|
| `--night` | #0b1730 | ground of dark rooms, the header bar |
| `--deep` | #071022 | footer, wells, the darkness laid over photos |
| `--navy` | #1b3157 | panels (on dark and on cream); ink on cream |
| `--navy-hi` | #27457a | panel edge and hover |
| `--beam` | #fff4d6 | light itself: beam, pools, lit edges, focus ring on dark |
| `--cream` | #f1ead9 | text on dark |
| `--steel` | #8ea0b8 | secondary text on night (6.6:1) |
| `--steel-hi` | #b6c3d6 | secondary text on navy panels (8:1) |
| `--orange` | #e8891c | buttons (always with night text, 6.8:1), beacons, ticks, the lit switch |
| `--orange-hi` | #f5a03a | hover of orange |
| `--paper` | #f6f0e2 | ground of lit rooms |
| `--paper-2` | #ede4cf | second lit ground (reviews), wells on paper |
| `--lit` | #fffaf0 | lit cards and the logo plate |
| `--ink` | #1b3157 | text on paper (11:1) |
| `--ink-2` | #4b5c7c | secondary text on paper (5.8:1) |
| `--rust` | #9c5200 | the orange for small text on paper (5.1:1). Orange itself is never text on paper. |

Hairlines: `--line-d` rgba(142,160,184,.2) on dark, `--line-l` rgba(27,49,87,.16) on paper.

## 2. Type

Three Red Hat families, one variable file each.

- **Red Hat Display** 900 (h1), 800 (h2, numerals), 700 (h3, buttons, names). Tracking −0.03em at h1, −0.02em at h2, −0.01em at h3. Line-height 0.96 to 1.15. `text-wrap: balance`.
- **Red Hat Text** 400 / 500 / 700 for running text. 17px on phones, 18px from 1024px. Line-height 1.6. Measure 34 to 62ch.
- **Red Hat Mono** 500 for the things an inspector would write or read off: phone numbers, counters, tags on photos, the checklist header, captions, the footer base line. 13.5 to 15px, tracking .01em, sentence case (never tracked-out capitals).

| step | size | use |
|---|---|---|
| h1 hero | clamp(2.7rem, 1.1rem + 5.9vw, 5.9rem) / .96 / 900 | homepage |
| h1 inner | clamp(2.4rem, 1.4rem + 3.7vw, 4.4rem) / 1 / 900 | page headers |
| h2 | clamp(2rem, 1.25rem + 2.8vw, 3.6rem) / 1.02 / 800 | room heads |
| numeral | clamp(2.9rem, 1.6rem + 5vw, 5.6rem) / .9 / 800, tabular | readouts, the closing phone number (mono) |
| h3 | clamp(1.22rem, 1.1rem + .5vw, 1.5rem) / 1.2 / 700 | panels, checklist, group titles |
| lead | clamp(1.125rem, 1.05rem + .35vw, 1.32rem) / 1.5 | intro lines |
| body | 1.0625rem → 1.125rem / 1.6 | |
| small | .9375rem | card text, captions |
| mono | .875rem (never under .84rem = 13.5px) | labels |

## 3. Grid and rhythm

- No wrap element: every room pads itself with `--side` (1240px measure, gutter `--gut: clamp(20px, 5vw, 72px)`), so children sit straight on the grid.
- 12 columns, 24px gap from 900px. Rooms are asymmetric: 4/8, 5/7 or 7/5; no two neighbouring rooms share a composition.
- 8px unit. Room padding `--room: clamp(40px, 8.4vw, 132px)`. Stacks: 8 / 16 / 24 / 40 / 64.
- Two shapes only: **3px corners** for surfaces (panels, photos, sheets: crisp, like sheet metal) and **full round** for controls and lamps (buttons, switch, dots, the beam). No soft grey drop shadows: on dark, depth is a lit top edge; on paper, a navy hairline.

## 4. Light (the vocabulary)

1. **Beam**: the hero flashlight (section 8).
2. **Pool** `.pool`: a wide soft radial of `--beam` (7 to 10%) behind the head of a dark room. It fades in once when the room arrives. Text never depends on it.
3. **Shade and torch** `.shade` inside a `.wall`: every photo in a dark place waits under `--deep` at `--dim` (0.1 to 0.52). The pointer is a torch: one circle of light (`--torch`, `--mx`, `--my`) crosses all photos of a wall, neighbours included, and warms what it touches. The first photo of a wall is already lit. "Found" photos and header photos (`.torch`) keep a lit circle at rest. Without hover, shades lift when the photo comes into view. In lit rooms photos are practically lit (0.12).
   **Ray** `.ray`: a narrow 16 degree cone from the left edge (page titles, Coverage, closing band). It turns toward the pointer (`--aim`), at most 38 degrees.
   **Window light** (`.room--lit::before`): two slanted panes of daylight on paper.
4. **Spot**: inside every `.panel`, a 340px radial of `--beam` follows the pointer (`--mx`, `--my`, moved by transform). Hover devices only.
5. **Beacon** `.dot`: 8px orange core with a 4px ring at 22%. Index dot of a panel, marker of an area, current page in the menu. `.dot--off` is the hollow, unlit version ("Found").
6. **Sill**: where a lit room meets a dark one, a 1px line of `--beam` and a soft glow leak onto the dark side, like light under a door.
7. **Lit edge**: panels on dark carry a 1px top edge of `--beam` at 10%.

## 5. Components

1. **Header** `.masthead`: night bar, sticky, 80px (62px on phones). The real logo sits on the **plate** `.plate`: a `--lit` tab that hangs from the top edge and drops 12px below the bar, rounded only at the bottom, softly glowing. Navigation in Red Hat Text 500; the current page has a beacon under it. Right: phone number in mono, small orange Book Now.
2. **Phone menu**: below 1120px the navigation becomes a full-screen *lit* sheet (paper, navy Display 800 links at 1.7rem, hairlines, beacon on the current page) with Book Online, the phone number and WhatsApp at the bottom. It fades on like a light; the bar stays above it and Menu becomes Close.
3. **Buttons** `.button`: orange pill, 54px (44px `.small`), night text in Display 700, a drawn arrow, warm glow underneath. `.button--ghost`: 1.5px outline in the text colour. `.phone-link`: the number in mono with a drawn handset.
4. **Tag** `.tag`: a mono label with a dot. Only on objects: photos (Found / Fixed), counters (Job 3 of 18), the checklist header and status.
5. **Room** `.room` + `.room--dark` | `.room--lit` | `.room--lit2`: a full-width band. `.room-head` holds the h2 and lead. Dark and lit rooms alternate; never more than two of a kind in a row.
6. **Panel** `.panel`: the card. Navy, 3px corners, lit edge, pointer spot. As an *inspection point* (`.point`): photo left under shade, beacon, title, text, round arrow. Stacked variant `.card` for areas and articles.
7. **Pair** `.ba`: Found / Fixed, two 2:3 prints side by side; Found under shade and set lower, Fixed lit with a pool behind. Stepper: "Job 1 of 18" in mono with two round buttons. Changing job dips the light and brings it back.
8. **Checklist** `.sheet` + `.steps`: a navy sheet. Header in mono with a status word (Restricted → Clear). Each item: box, title, text, "1 of 3". Boxes tick in orange as the visitor scrolls; when all three are ticked the status turns Clear.
9. **Readout** `.stats`: large tabular numerals with mono labels, divided by hairlines. No boxes.
10. **Quote** `.review`: text in Red Hat Text, name in Display 700, date and "Google" in mono, five drawn stars. The first one on the homepage is set large.
11. **Coverage** `.area-groups`: two columns (New York, New Jersey); each row is a beacon, the name in Display 700 and an arrow, divided by hairlines.
12. **Questions** `.faq`: `details` rows; the marker is a small round lamp that fills orange when the answer is open.
13. **Closing** `.cta`: dark band with a pool; h2 at left, the phone number very large in mono, glowing orange button, WhatsApp as a text link.
14. **Footer**: `--deep`; plate with the logo, three link columns, base line in mono.
15. Small parts: `.checks` (drawn orange ticks), `.crumbs` (mono), `.more` (text link with round arrow), `.embed-note` (an unlit window: dashed navy frame, mono note), `.form` fields (paper wells with a navy bottom rule that turns orange on focus), `.gallery` (a dark wall of shaded photos), `.prose` (articles on paper).

## 6. Motion

- Made of light: only `opacity` on light layers (pool, shade, spot, tick) and `transform` for positions. Text is never hidden for an effect.
- 200ms for answers to the pointer, 600ms for lights on, 1100ms for a pool arriving. Ease `cubic-bezier(.2,.7,.2,1)`.
- Two loops only: the beam's idle drift and the slow breathing of the Coverage beacons. Both stop off screen, when the tab is hidden, and under reduce motion.
- Inner pages: the ray swings down once onto the title (a finite CSS animation) and stays there.
- Reduce motion: no drift, no easing, no sweep, no breathing; pools are on, boxes are ticked, the switch and the pointer still work.
- No JavaScript: everything is visible. The hero shows the photo with a fixed pool of light; the switch still works (a real checkbox and a sibling selector); the navigation is laid out open under the bar.

## 7. Phone

- Bar: plate, Book Now, round Menu button. Everything tappable is at least 44px.
- Hero: the scene comes first, full width under the bar (the light is the first thing seen), then the headline, intro, buttons, and the four trust facts as a 2 × 2 readout.
- Inspection points become rows: square photo left, text right; photos light up as they scroll into view.
- Found / Fixed stays side by side. Checklist, questions and quotes stack. Coverage keeps its two columns.
- No hover is needed anywhere: shades lift on arrival, the spot is simply absent.

## 8. The signature: the visitor holds the flashlight

Markup (homepage hero): `.scene > input.lights[role=switch] + .stage + .halo + .prompt + .scene-bar`.
Inside `.stage`: the *before* photo, `.st-shade` (deep at 86%), `.beam` (a round, soft-edged window holding a second, fully bright copy of the same photo), the *after* photo, `.st-fade` (melts the scene into the page).

- The beam is positioned by two CSS variables on the stage, `--bx` and `--by` (px). The window moves by `translate3d(var(--bx), var(--by))` and its photo moves by the opposite amount, so the bright copy stays registered with the dark one. Only transforms change: no repaint per frame.
- **Mouse**: the beam follows the pointer anywhere in the hero with a little weight (exponential easing, about 90ms). Over the stage the system cursor is hidden: the beam is the cursor. Its warm spill (`.halo`) reaches softly beyond the photo.
- **Touch**: the beam goes to the finger and follows it; `touch-action: pan-y` keeps vertical scrolling.
- **Keyboard**: the stage is focusable; arrow keys move the light, Home centres it.
- **Idle**: after 3.5s without input the beam drifts in a slow figure of eight (16s) around the mouth of the duct. A small "Move the light" tag rides on its upper edge until the visitor first moves it.
- **Lights on**: the switch (a real checkbox, `role="switch"`) fades in the matching *after* photo, fully lit, with one soft flicker; the tag changes from Found to Fixed. Off returns to the dark.
- The loop runs only while the hero is on screen, the tab is visible and the lights are off.
- Reduce motion: the beam rests on the mouth of the duct and moves only with the pointer, finger or keys, without easing; no flicker.

The light then continues down the page: pools on arrival, shades that lift, panel spots, ticks, beacons.

## 9. Inner pages: one layout idea each

| page | idea |
|---|---|
| services | a sticky photo window; the row at hand (pointer, focus or scroll) is the photo that is lit |
| service | lit: reasons as large headings `.finds`; dark: process on a line of light `.stops`, ending in an edge to edge Found / Fixed `.proof`; the other five |
| areas | a facade of windows `.windows`: New York at night, New Jersey by day |
| area | place names set large `.zones`; reasons beside an unlit map pane `.map-pane`; the other eleven |
| articles | five shelves `.shelf` (one lead story, rows beside it), alternating lit and dark, with jump links |
| article | first photo bridges dark and paper; sticky outline `.toc`; 35em measure at 20px (18px on phones); progress line `.read` |
| about | the van bleeds off the header; a statement; the checklist `.way` with the numbers |
| faq | lit; the open answer is a strip of light; sticky "Still have a question?" panel |
| gallery | one dark wall, one torch; `<dialog>` lightbox: buttons, arrow keys, swipe, Escape |
| reviews | numbers in the header, one large quote, the rest in columns |
| booking | the only page with the lights on from the first screen; button, steps and assurances together |
| contact | a door left open: dark half with the ways to call, lit half with the form |
| thanks | a large tick, then the line of light |
| 404 | the number on a duct wall; the visitor finds it with the light |

## 10. Helpers in theme.py (use these on every page)

`layout` · `page_header(ctx, trail, h1, sub, photo, actions, btn, extra, cls, pre, after)` · `room(body, tone, cls, sid, pool)` ·
`room_head(title, lead, extra)` · `point_grid` · `before_after` · `step_list` (checklist sheet) · `check_list` · `findings` · `stops` · `proof` ·
`other_services` · `windows` · `shelf` · `stat_list` · `review` · `area_groups` · `faq_list` · `cta` · `book_link`, `call_link`, `more_link`, `stars()`, `tag()`.
Tones: `'dark'`, `'lit'`, `'lit2'`. `flashlight` builds the hero scene. The homepage must stay at 9 phone screens (390 x 844) or fewer.
