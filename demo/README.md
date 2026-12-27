# Redesign demo ("Thermal")

A full redesign of the site, built as a separate set of pages under `/demo/`. **The live site is not changed**: no file outside `demo/` is edited, and every demo page is marked `noindex`.

## How it is built

`python3 demo/build.py` reads the live pages, takes their text, images and links (`src/extract.py`), and writes 58 new pages from new templates. Nothing is copied from the live layout or stylesheets. After a change to the live site, run the command again.

`python3 demo/build.py --standalone <folder>` writes a self-contained copy with relative links and its own images, for previewing outside the repository.

To view: `python3 -m http.server 8000` in the repository root, then open `http://localhost:8000/demo/`.

| File | What it does |
| --- | --- |
| `build.py` | Templates for every page type and the build |
| `src/extract.py` | Reads content from the live pages (read-only) |
| `site.css` | The whole design: tokens, type, layout, components |
| `site.js` | Menu, smooth scroll, text reveals, sliders, page transition, demo safety switches |
| `air.js` | The live background on every page (WebGL) |
| `tunnel.js` | The homepage 3D story (Three.js, loaded only when needed) |
| `vendor/` | Three.js r170, GSAP 3.12.5 + ScrollTrigger, Lenis 1.3.11, unchanged |

## The design

One dark world instead of light pages with sections. Three ideas carry it:

- **Heat to clear air.** The background of every page is moving airflow. It is orange at the top of a page and turns blue as you scroll to the bottom, the way a vent line goes from clogged and hot to clear.
- **Giant condensed type.** Headlines are set in Big Shoulders Display, uppercase, as large as the screen allows. Body text is Hanken Grotesk; small labels are JetBrains Mono.
- **The work is the picture.** Real job photos (inside the duct, before and after) are the imagery; the 3D scene on the homepage flies through a vent line while it is brushed clean.

Skills used: Taste Skill (direction, type, restraint rules), Algorithmic Art (the seeded airflow background, philosophy below), and Meng To's web-design skills (GSAP ScrollTrigger storytelling, Three.js scroll world, horizontal scroll scenes, scroll-scrubbed word reveal, masked reveal, marquee loop, scroll progress timeline, cinematic GSAP + Lenis motion system).

### Thermal Drift (the background)

A stream function: straight flow, bent by slow seeded noise and by one unseen obstruction. Its level lines are drawn as thin streamlines, with short pulses travelling along them, over a faint heat haze. The seed is fixed (20200), so the drawing is the same on every visit.

## Performance budgets

| | Desktop | Tablet | Phone |
| --- | --- | --- | --- |
| Background lines | 64 | 44 | 24 |
| Background resolution (canvas px per CSS px) | 0.75 | 0.75 | 0.5 |
| Background frame rate | display rate | display rate | about 30 |
| 3D lint pieces | 1800 | 1800 | 520 |
| 3D air streaks | 240 | 240 | 70 |
| 3D pixel ratio / antialiasing | up to 2 / on | up to 2 / on | up to 1.5 / off |
| 3D scroll length | 4 screens | 4 screens | 2.6 screens |
| Smooth scroll (Lenis) | mouse only | off on touch | off |
| Sideways services row | pinned | native swipe | native swipe |

Both canvases stop drawing when they are off screen or the tab is hidden. Three.js is downloaded only when the 3D section comes near the screen.

## Reduced motion

With the system setting "reduce motion" on:

- the background is one still frame (it only redraws to follow the scroll colour);
- the 3D section is not pinned or scrubbed: all four steps are shown as a list over one still frame of the clean line;
- no smooth scroll, no text reveals, no counters, no page transition, and the marquees become plain wrapped lists.

## Demo safety

- Booking buttons on the booking page and the contact form show a "Demo" message. Nothing is booked or sent.
- No analytics, no booking widget, no reCAPTCHA and no visitor lookups are loaded.
- The only outside requests are Google Fonts, and two live frames that load when scrolled to: the reviews widget on the reviews page (it brings its own scripts from its provider) and a Google map on each area page.
