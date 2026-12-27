# Redesign demo

A demo of a new design for the whole site. The live site is not changed: nothing outside `demo/` is written.

    python3 demo/build.py                  # writes the 58 demo pages under demo/
    python3 demo/build.py --standalone DIR # self-contained copy for a preview

## How it is made

- `src/extract.py` reads text, links and photos from the live pages (read only).
- `build.py` writes every page from its own templates.
- `site.css` and `site.js` are the whole front end. There are no libraries.

## Design

- Colour blocks: deep navy, cream and orange, as inset rounded panels stacked down the page.
- Display face Bricolage Grotesque, with the last word of a heading in Instrument Serif italic; body in Instrument Sans.
- Real job photos, large, with rounded corners. The real logo sits in a floating cream header bar.

## What the visitor can do

- Homepage hero: a round before and after slider (a duct seen end-on) with a turning caption. Airflow lines cross the whole hero, bend around the pointer, and calm down as the slider moves to "after".
- Step through 18 real jobs in the slider.
- "Our Process": scrolling or pointing at a step lights it and clears the airflow drawing step by step.
- A moving band of service-area links (pauses on hover), a review rail that drags sideways, an area list that swaps its photo, and figures that count up once.

## Phones and reduced motion

| | Desktop | Tablet | Phone |
|---|---|---|---|
| Airflow lines across the hero | 24 | 16 | 10 |
| Airflow lines in a strip | 9 to 14 | 7 to 11 | 5 to 8 |
| Frame rate | screen rate | screen rate | about 30 |

Drawings stop when off screen. With "reduce motion" on: the drawings are still pictures that change only when the slider moves, the caption ring and the moving band stand still (the band scrolls by hand), and nothing fades in.

## Demo safety

- Every page is `noindex, nofollow` and its title starts with "Demo:".
- The booking button on the booking page and every form show a notice and send nothing.
- No analytics, booking widget or reCAPTCHA is loaded.
