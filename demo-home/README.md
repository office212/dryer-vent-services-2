# Homepage demo

A redesign demo of the homepage only, in the visual language of the full-site demo in `demo/`.
The live site is not changed: nothing outside `demo-home/` is written.

    python3 demo-home/build.py                  # writes demo-home/index.html
    python3 demo-home/build.py --standalone DIR # self-contained copy for a preview

- Text, links, title, description, canonical, Open Graph tags and structured data are read from the live `index.html`.
- Review figures come from `reviews/`, the three quotes from `booking/`, the area list from `areas/`.
- Photos are the site's own, saved smaller under `demo-home/img/`.
- The page carries `noindex, nofollow` because it is a demo copy. The live page keeps `index, follow`.
- Every booking button goes to https://www.dryer-ventservices.com/booking/.
- `air.js` is the airflow background: 64 lines on desktop, 44 on tablet, 24 on phone; one still frame with reduced motion.
