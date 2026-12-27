# Redesign demo

A demo of a new design for the whole site. The live site is not changed: nothing outside `demo/` is written.

    python3 demo/build.py                  # writes the 58 demo pages under demo/
    python3 demo/build.py --standalone DIR # self-contained copy for a preview

## How it is made

- `src/extract.py` reads text, links and photos from the live pages (read only).
- `build.py` writes every page from its own templates.
- `site.css` and `site.js` are the whole front end. There are no libraries.

## Design

- Light and plain. The navy comes from the logo, and the real logo sits in the header.
- One typeface (Archivo), wider and heavier for headings.
- Sections are ruled like a ledger: heading on the left, content on the right.
- Real job photos only. The homepage opens on the before and after slider.
- Under the slider a small airflow drawing follows it: lines squeeze around a blockage on the "before" side and run straight on the "after" side. The same drawing sits quietly in the navy band above the footer.

## What the visitor can do

- Drag the before and after slider, and step through 18 real jobs.
- Scroll or point at the steps in "Our Process": the airflow drawing clears step by step.
- Point at an area in the service-area list to see its photo.
- Switch between the light theme and a calm dark-and-orange theme (top right). The choice is remembered on that device.
- Review figures count up once when they come on screen.

## Phones and reduced motion

| | Desktop | Tablet | Phone |
|---|---|---|---|
| Airflow lines under the slider | 9 | 7 | 5 |
| Airflow lines in the navy band | 14 | 11 | 8 |
| Frame rate | screen rate | screen rate | about 30 |

The drawing stops when it is off screen. With "reduce motion" on, it is a still picture that only changes when the slider moves, and sections do not fade in.

## Demo safety

- Every page is `noindex, nofollow` and its title starts with "Demo:".
- The booking button on the booking page and every form show a notice and send nothing.
- No analytics, booking widget or reCAPTCHA is loaded.
