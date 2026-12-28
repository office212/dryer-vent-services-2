# 09 · SPLIT: design system

One idea: the business is a line between BEFORE and AFTER, and the visitor holds that line.
Left of any divider is always BEFORE, right of it is always AFTER. Nothing on the site breaks that rule.

## 1. Colour (tokens in `:root`, flipped by `html[data-world="before"]`)

| token | AFTER (default) | BEFORE | role |
|---|---|---|---|
| `--paper` | `#ffffff` | `#d9d4cb` dusty paper | page ground |
| `--tint` | `#e8f1ff` air blue | `#e6e2db` | quiet bands (reviews, questions), plates |
| `--ink` | `#0b1220` | `#2e2b27` | text, strong rules |
| `--soft` | `#4a556b` | `#5e5952` | secondary text |
| `--rule` | ink at 16% | lint at 26% | hairlines |
| `--accent` | `#1463ff` signal blue | `#5e5952` lint | links, markers, AFTER tags, the Call half |
| `--on-accent` | `#ffffff` | `#f3f0ea` | text on accent |
| `--go` | `#f28c1e` | `#f28c1e` | the handle, divider lines you can move, calls to action (ink text on it) |
| `--deep` | `#0b1220` | `#2e2b27` | footer ground; `--on-deep` `#fff` / `#e9e5de` |

Fixed colours that never flip (the two worlds themselves, used by the hero stage, the process band and every tag):
`--b-paper #d9d4cb`, `--b-ink #2e2b27`, `--b-soft #5e5952`, `--b-mid #8b857c`, `--a-paper #fff`, `--a-air #e8f1ff`, `--a-ink #0b1220`, `--a-blue #1463ff`.
BEFORE carries a fine lint grain (`grain.svg`, static, never animated) and a few drawn fibres (`fibres.svg`). AFTER carries nothing: clean means empty.
Orange is the only colour allowed on something you can move or press to book. Nothing else is orange.

## 2. Type

- **Familjen Grotesk** (variable 400..700). Text 500, emphasis 700, headings 700.
- **Fragment Mono** 400: only the words BEFORE / AFTER (tags, the switch) and counters (`1/3`, `Job 3 of 18`). Uppercase, tracking .08em, never under 13px.

| role | size | weight | tracking | leading |
|---|---|---|---|---|
| display (home h1) | `clamp(3rem, min(11.5vw, 19vh), 13.5rem)`; phone 13.1vw in three lines | 700 | -.045em | .9 |
| h1 inner page | `clamp(2.5rem, 6vw, 5.25rem)` | 700 | -.04em | .95 |
| h2 | `clamp(2.2rem, 4.9vw, 4.4rem)` | 700 | -.035em | .98 |
| h3 | `clamp(1.3rem, 1.9vw, 1.65rem)` | 700 | -.02em | 1.12 |
| lead | `clamp(1.13rem, 1.45vw, 1.38rem)` | 500 | -.005em | 1.42 |
| body | `1.0625rem` (16px under 700px wide) | 500 | 0 | 1.55 |
| small | `.9rem` | 500 | 0 | 1.45 |
| figures | `clamp(3.4rem, 8vw, 7.5rem)`, tabular | 700 | -.05em | .9 |

Line length: body max 62ch, lead max 38ch beside a heading.

## 3. Grid and rhythm

- Page margin `--m: clamp(20px, 4vw, 56px)`; content width `min(100% - 2m, 1480px)`; 12 columns, 24px gutter (16px on phones).
- Vertical rhythm on an 8px base. Sections: `--sec: clamp(72px, 9.5vw, 148px)` top and bottom; 46px on phones (the phone homepage must stay within 9 screens).
- Section head = heading left, lead right, a 1px vertical rule between them (the divider motif). On phones it stacks and the rule turns into a short horizontal tick.
- Corners are square everywhere. The only circles on the site are the handle and the step / "or" markers that quote it.
- No shadows, except one small shadow under the handle so it floats above photos.

## 4. Components (the whole site is built from these)

1. **Split figure** `.split` (`split_fig()`): a real before photo over its matching after photo, clipped by `--p` (0..100). 2px orange line, round orange handle with two chevrons (`role="slider"`), mono tags BEFORE (lint plate, bottom left) and AFTER (blue plate, bottom right) that are cut by the line like everything else. Sizes: card (5:6), band (page header, 4:5), viewer (18 jobs with a counter and previous / next), tile.
2. **Stage** `.stage` (home hero): the same mechanism at full bleed. Two complete renderings of one composition (`.world-after` holds the real h1; `.world-before` is an `aria-hidden` copy) plus one shared layer for the things that exist only once (line, handle, buttons).
3. **World switch** `.switch`: BEFORE | AFTER in the header (two `aria-pressed` buttons, a sliding block). Sets `data-world` on `<html>`.
4. **Buttons**: `.btn` orange block with ink text and a drawn arrow; `.btn-line` outlined; `.more` text link with arrow; all square, 52px high (44px small).
5. **Section head** `.head` and **section** `.sec` (`section()`), with `.sec--tint` for the quiet bands.
6. **Service card** `.svc`: split figure, title link with arrow, one paragraph. No box, no shadow.
7. **Line steps** `.steps`: numbered stops on a vertical line (`step_list()`); on the home page the process band puts them on the real divider: 1 in the BEFORE field, 2 on the line (orange), 3 in the AFTER field.
8. **Figures** `.stats`: a label with a big tabular numeral under it, columns separated by vertical rules.
9. **Review** `.review`: quote, five drawn stars, name, time. One featured (large) plus smaller ones.
10. **Area split** `.areas`: New York | New Jersey, one list each side of a vertical rule; big linked names.
11. **Questions** `.faq`: `<details>` rows with a drawn plus that turns into a minus.
12. **Closing split** `.close` (`cta()`): Call | Book, blue | orange, the heading crosses the line and changes colour, an "or" marker sits on the line.
13. **Check list** `.checks`, **definition rows** `.rows`, **embed note** `.embed-note`, **form** `.form`, **breadcrumb** `.crumbs`, **page head** `.page-head` (split band for inner pages), **footer**, **phone menu**, **phone dock**.

Photos: always square-cornered, `object-fit: cover`. Pairs are only ever shown as split figures, never side by side, never relabelled. In BEFORE, non-pair photos (van, article and area pictures) get a mild dust grade (`filter`), the logo never does.

## 5. Motion (one idea: the line)

- **Glide**: every divider eases toward its target with a little inertia (critically damped follow, about 110ms time constant), plus a small throw on release.
- **Intro**: the stage line glides from 20% to its home (55.5%) once on load; other split figures nudge into their home position the first time they are seen.
- **World wipe**: pressing BEFORE or AFTER wipes the whole page along a vertical line that travels with a handle (View Transitions: the new state is clipped in; BEFORE enters from the left, AFTER from the right). Without that API the tokens cross-fade. Every split figure follows: BEFORE sends it to 100, AFTER sends it home.
- **Section wipe**: section heads are clipped in from the left once, when they enter the screen (`data-wipe`). The clip sits on the children, never on the observed element: a fully clipped box counts as off screen and would never open. Photos (`data-wipe` + `.wipe-photo`) are uncovered by a sheet of page colour that slides off behind an orange line. Hidden only under `html.js`.
- Only `clip-path`, `transform` and `opacity` are animated. No loops, so nothing runs off screen. `prefers-reduced-motion`: no intro, no wipes, no glide (the line jumps to the pointer), the switch changes instantly.

## 6. Phone

- Header 60px: logo, the BEFORE | AFTER switch, menu button. The menu is a full-screen sheet that wipes in from the right, with large links.
- A dock fixed at the bottom repeats the closing split in small: Call | Book. It hides while the closing band or footer is on screen. The demo flag is lifted above it.
- Stage: headline in three lines, the photo pair full bleed under it, the line runs through everything; drag horizontally anywhere on the photo (`touch-action: pan-y`, so the page still scrolls), 60px handle.
- Services: the first one large and full bleed, the other five as rows with a thumb-size split (130px, 44px handle, tags flush in the corners) beside the text.
- Steps stack as three bands (BEFORE, orange, AFTER). Figures stay three columns between vertical rules.
- New York | New Jersey and the closing Call | Book stay side by side: the line keeps running down the middle of the page.

## 7. Signature interaction, exactly

`script.js` has one `Split` class for both the stage and every split figure:
- State is one number, `--p` on the element (percentage of the width that is BEFORE). CSS does the rest: `clip-path: inset(0 calc(100% - var(--p) * 1%) 0 0)` on the BEFORE layer, `transform: translateX(calc(var(--p) * 1cqw))` on line and handle.
- Mouse / pen: press on the handle, the line or the photo and drag; a click sends the line there. The stage can be grabbed anywhere except on its two buttons; a figure on its photo. Touch: the same, horizontal moves only. Keyboard: the handle is a slider: arrows 2%, Shift+arrows or Page keys 10%, Home / End.
- Without JavaScript `--p` stays at its CSS value: both halves show, nothing is hidden.
- The switch writes `sessionStorage['dvs-world']` (in try/catch); a tiny inline script in `<head>` restores it before first paint.
