# Redesign demo

A separate copy of the whole site (58 pages) with a new design layer, for review. The live pages,
`styles.css` and `script.js` are only read, never changed, and every demo page is marked `noindex`.

Open it by serving the repository root and visiting `/demo/`:

```sh
python3 demo/build.py         # rebuilds every demo page from the live pages
python3 -m http.server 8000   # then http://localhost:8000/demo/
```

Links inside the demo stay inside the demo. Google Analytics and the online booking widget are
removed, the booking buttons and the contact form do nothing except show a short notice
(`demo-guard.js`).

## What is in it

| Part | File | Source skill |
|---|---|---|
| Design layer for every page | `redesign.css` | Taste Skill (Leonxlnx/taste-skill) |
| Airflow background in every page opening | `hero-flow.js` | Algorithmic Art (anthropics/skills) |
| Homepage "How a cleaning works" 3D section | `vent-story.js`, `demo.css` | Three.js, GSAP and GSAP ScrollTrigger Storytelling (MengTo/Skills) |
| Page generator | `build.py` | |

`vendor/` holds Three.js r170 (MIT) and GSAP 3.12.5 with ScrollTrigger (GreenSock standard licence),
unchanged. The generated `index.html` files are build output: edit `build.py` or the stylesheets,
not the pages.

### The design layer

`build.py` adds marker classes (`rd-hero`, `rd-closing`, `rd-card`, `rd-call`, `rd-btn`, `rd-eyebrow`)
to parts that each page names differently, so one stylesheet restyles all of them.

- Headings move from Playfair Display to Instrument Sans, large and tight. Body text stays Inter.
  The heading face is one variable, `--rd-display`, at the top of `redesign.css`.
- Every page opens the same way: one large left-aligned headline over the airflow drawing, one
  orange button, the phone number as a text link.
- Small uppercase labels, the italic orange accent words, row numbers, shadows and the pulsing
  button are removed.
- One header on every page: a single row, translucent, with a dark "Contact Us" button. Between
  761px and 1139px the menu wraps to a second row (the live header runs off the edge there).
- Cards are flat white with a hairline border and one radius. Buttons are one pill shape.
- Every page ends on the same night-navy closing section with a large line and the booking action.
- Colours are the brand's: navy ink, one orange, warm paper ground.

### Homepage

The homepage adds the pinned 3D section and a closing booking step. The copy in the 3D section is
the "Our Process" text from the cleaning page, word for word.

### Hero background: "Laminar Drift"

Air has no shape of its own. It is only seen by what it carries and by what stands in its way. This
piece draws that: a field of thin lines moving left to right, each one a path a single thread of air
would take.

The field is the textbook flow of an ideal fluid past a round body, with a slow layer of seeded noise
laid over it so no two lines agree exactly. Nothing is drawn where the body is. The lines part before
it, crowd and speed up beside it, and close again behind it. The eye reads a blockage that is never
shown, which is the whole trade in one picture: the lint is inside the wall, and what you notice is
what the air does.

Every line is a particle with a short memory. It leaves a trail that fades, runs out of life, and
starts again at the left edge. Most lines are the navy of the brand, kept faint; about one in ten is
the orange, like warmth carried out of the machine. Behind the headline the lines are held back so
the words stay first.

The seed is fixed, so the picture is the same on every visit and on every device of the same width.
Line count, speed, turbulence, fade and the share of orange lines are the only settings, at the top
of `hero-flow.js`. The values were tuned by eye over many passes until the field reads as calm air
and not as decoration.

### Performance and motion settings

| | Desktop | Tablet | Phone |
|---|---|---|---|
| Hero lines | 420 | 230 | 90 |
| Hero pixel ratio | up to 2 | up to 2 | 1 |
| Lint pieces in the 3D scene | 320 | 320 | 110 |
| Air streaks in the 3D scene | 220 | 220 | 70 |
| 3D pixel ratio, antialiasing | up to 2, on | up to 2, on | up to 1.5, off |
| Pinned scroll length | 220% | 220% | 140% |

Both canvases stop drawing when they are off screen or the tab is hidden. Three.js is only fetched
when the 3D section comes near the screen.

With the system setting "Reduce motion" on: the hero is one finished still frame with no animation
loop; the 3D section does not pin or scrub, shows all three steps as a plain list, and renders one
still frame of the clear vent line; scroll reveals and transitions are off.

Without WebGL or without JavaScript the three steps remain as plain text.
