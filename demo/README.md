# Homepage demo

A separate copy of the homepage for review. The live site does not load anything from this folder,
and the page is marked `noindex`. Analytics and the booking widget are left out on purpose.

Open it by serving the repository root and visiting `/demo/`:

```sh
python3 -m http.server 8000   # then http://localhost:8000/demo/
```

## What is in it

| Part | File | Source skill |
|---|---|---|
| Direction and type | `demo.css` | Taste Skill (Leonxlnx/taste-skill) |
| Hero background | `hero-flow.js` | Algorithmic Art (anthropics/skills) |
| "How a cleaning works" 3D section | `vent-story.js` | Three.js, GSAP and GSAP ScrollTrigger Storytelling (MengTo/Skills) |

`vendor/` holds Three.js r170 (MIT) and GSAP 3.12.5 with ScrollTrigger (GreenSock standard licence),
unchanged. `index.html` is the live `index.html` with the three parts added; shared files
(`styles.css`, `script.js`, images) are read from the site root and are not modified.

### Direction and type

The brand's own faces and colours stay (Playfair Display, Inter, navy, orange, ivory). One large
headline leads the opening and the photo behind it is replaced by the drawn airflow. Small uppercase
labels, row numbers, the pulsing button and text shadows are removed. Section headings are larger,
tighter and start from the left edge. The phone number is a text link beside one button. A closing
section repeats the booking step. The copy in the 3D section is the "Our Process" text from the
cleaning page, word for word.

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
