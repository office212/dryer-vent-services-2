// Rebuilds the README graphics in this folder from the site itself.
//
//   node .github/readme/build.js        (needs: npm i playwright)
//
// It opens the local pages in headless Chromium, takes fresh screenshots,
// lays them out with the site's own fonts and colors, and writes
// hero.webp, screens.webp, before-after.webp, palette.webp and type.webp.
// It also writes the plain, unedited screenshots the README shows
// (shot-*.webp). Run it after a visible change to the homepage, gallery,
// booking page, inspection page, service areas page, the "burning smell"
// article, the colors or the fonts.
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const ROOT = path.resolve(__dirname, '..', '..');
const ORIGIN = 'https://www.dryer-ventservices.com';
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.png': 'image/png', '.ico': 'image/x-icon' };

// name, path, viewport width, viewport height, scroll offset
const SHOTS = [
  ['home-d2', '/', 1440, 900, 0],
  ['home-m2', '/', 390, 844, 0],
  ['gallery-m2', '/gallery/', 390, 844, 430],
  ['art-m2', '/articles/burning-smell/', 390, 844, 0],
  ['booking-m2', '/booking/', 390, 844, 0],
];
// card id in the layout, output file, WebP quality
const CARDS = [
  ['hero', 'hero.webp', 0.84],
  ['screens', 'screens.webp', 0.84],
  ['ba', 'before-after.webp', 0.82],
  ['palette', 'palette.webp', 0.92],
  ['type', 'type.webp', 0.92],
];
// Plain screenshots, saved as they are: output file, path, viewport width
// and height, heading to scroll to (null = top of the page), space kept
// above that heading, output width in pixels, WebP quality.
const PLAIN = [
  ['shot-home.webp', '/', 1280, 760, null, 0, 2200, 0.82],
  ['shot-booking.webp', '/booking/', 1280, 760, null, 0, 1800, 0.82],
  ['shot-included.webp', '/booking/', 1280, 470, 'Included', 150, 1800, 0.84],
  ['shot-airflow-test.webp', '/services/inspection/', 1280, 505, 'How We Test Your System', 120, 1800, 0.84],
  ['shot-areas.webp', '/areas/', 1280, 675, 'New York Service Zones', 130, 1800, 0.8],
  ['shot-phone-home.webp', '/', 390, 844, null, 0, 640, 0.82],
  ['shot-phone-gallery.webp', '/gallery/', 390, 844, 'Before', 150, 640, 0.82],
  ['shot-phone-article.webp', '/articles/burning-smell/', 390, 844, null, 0, 640, 0.82],
  ['shot-phone-booking.webp', '/booking/', 390, 844, null, 0, 640, 0.82],
];

// Answer requests for the live domain from the working tree, so the
// graphics always show the checked-out version of the site.
async function serveLocal(context, layout) {
  await context.route(ORIGIN + '/**', (route) => {
    const rel = decodeURIComponent(new URL(route.request().url()).pathname);
    if (rel === '/__blank__') return route.fulfill({ status: 200, contentType: 'text/html', body: '<!doctype html><title>blank</title>' });
    if (rel === '/__readme__') return route.fulfill({ status: 200, contentType: 'text/html', body: layout() });
    let file = path.join(ROOT, rel);
    if (fs.existsSync(file) && fs.statSync(file).isDirectory()) file = path.join(file, 'index.html');
    if (!fs.existsSync(file)) return route.fulfill({ status: 404, body: '' });
    route.fulfill({ status: 200, contentType: TYPES[path.extname(file)] || 'application/octet-stream', body: fs.readFileSync(file) });
  });
}

(async () => {
  const browser = await chromium.launch();
  const shot = {};

  for (const [name, url, width, height, scrollY] of SHOTS) {
    const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2, isMobile: width < 500, hasTouch: width < 500 });
    await serveLocal(context);
    const page = await context.newPage();
    await page.goto(ORIGIN + url, { waitUntil: 'load' });
    await page.waitForTimeout(1500);
    if (scrollY) { await page.evaluate((y) => window.scrollTo(0, y), scrollY); await page.waitForTimeout(800); }
    shot[name] = 'data:image/png;base64,' + (await page.screenshot()).toString('base64');
    await context.close();
  }

  const context = await browser.newContext({ viewport: { width: 1200, height: 900 }, deviceScaleFactor: 2 });
  await serveLocal(context, () => layout(shot));
  const page = await context.newPage();
  await page.goto(ORIGIN + '/__readme__', { waitUntil: 'networkidle' });
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(500);

  for (const [id, file, quality] of CARDS) {
    const png = await page.locator('#' + id).screenshot({ omitBackground: true });
    const webp = await page.evaluate(async ([src, q]) => {
      const img = new Image();
      img.src = src;
      await img.decode();
      const canvas = document.createElement('canvas');
      canvas.width = img.naturalWidth;
      canvas.height = img.naturalHeight;
      canvas.getContext('2d').drawImage(img, 0, 0);
      return canvas.toDataURL('image/webp', q).split(',')[1];
    }, ['data:image/png;base64,' + png.toString('base64'), quality]);
    fs.writeFileSync(path.join(__dirname, file), Buffer.from(webp, 'base64'));
    console.log('wrote', file);
  }
  await context.close();

  for (const [file, url, width, height, heading, above, outWidth, quality] of PLAIN) {
    const ctx = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 2, isMobile: width < 500, hasTouch: width < 500 });
    await serveLocal(ctx);
    const shotPage = await ctx.newPage();
    await shotPage.goto(ORIGIN + url, { waitUntil: 'load' });
    await shotPage.evaluate(() => document.fonts.ready);
    await shotPage.waitForTimeout(1200);
    if (heading) {
      const found = await shotPage.evaluate(([text, gap]) => {
        const el = [...document.querySelectorAll('h1,h2,h3')].find((h) => h.textContent.replace(/\s+/g, ' ').includes(text));
        if (!el) return false;
        window.scrollTo(0, el.getBoundingClientRect().top + window.scrollY - gap);
        return true;
      }, [heading, above]);
      if (!found) throw new Error(`${file}: no heading containing "${heading}" on ${url}`);
      await shotPage.waitForTimeout(1500);
    }
    const png = await shotPage.screenshot();
    // The canvas has to live on a page of the site's own origin, so the
    // screenshot is scaled and encoded on a blank page of that origin.
    await shotPage.goto(ORIGIN + '/__blank__');
    const webp = await shotPage.evaluate(async ([src, w, q]) => {
      const img = new Image();
      img.src = src;
      await img.decode();
      const canvas = document.createElement('canvas');
      canvas.width = w;
      canvas.height = Math.round(img.naturalHeight * w / img.naturalWidth);
      const g = canvas.getContext('2d');
      g.imageSmoothingQuality = 'high';
      g.drawImage(img, 0, 0, canvas.width, canvas.height);
      return canvas.toDataURL('image/webp', q).split(',')[1];
    }, ['data:image/png;base64,' + png.toString('base64'), outWidth, quality]);
    fs.writeFileSync(path.join(__dirname, file), Buffer.from(webp, 'base64'));
    console.log('wrote', file);
    await ctx.close();
  }
  await browser.close();
})();

function layout(shot) {
  return `<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=Manrope:wght@600;700;800&family=Playfair+Display:ital,wght@0,500;0,600;0,700;1,500;1,600;1,700&display=swap" rel="stylesheet">
<style>
  :root { --navy:#1B365D; --orange:#C2570B; --orange-dark:#9A4B00; --ivory:#FAF7F1; --cream:#FDF8F0; --line:#E5DCC9; --grey:#5D574D; }
  * { box-sizing: border-box; margin: 0; padding: 0; }
  body { background: transparent; font-family: Inter, sans-serif; color: var(--navy); padding: 40px; display: grid; gap: 60px; width: 1080px; }
  .card { width: 1000px; border-radius: 28px; position: relative; overflow: hidden; }
  .label { font: 800 12px/1 Manrope, sans-serif; letter-spacing: .22em; text-transform: uppercase; color: var(--orange); }
  .serif { font-family: "Playfair Display", serif; }

  /* ---------- hero ---------- */
  #hero { height: 540px; background: radial-gradient(900px 500px at 85% 10%, #fff 0%, rgba(255,255,255,0) 60%), linear-gradient(135deg, #FDF8F0 0%, #F6EEDF 100%); border: 1px solid var(--line); }
  #hero::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 5px; background: var(--orange); z-index: 5; }
  #hero .copy { position: absolute; left: 56px; top: 74px; width: 400px; }
  #hero .logo { width: 84px; height: 84px; border-radius: 18px; overflow: hidden; border: 1px solid var(--line); box-shadow: 0 10px 24px rgba(27,54,93,.08); }
  #hero .logo img { width: 100%; height: 100%; object-fit: contain; display: block; }
  #hero .label { margin-top: 34px; }
  #hero h1 { font: 700 62px/1.04 "Playfair Display", serif; letter-spacing: -.01em; margin-top: 18px; }
  #hero h1 em { font-style: italic; font-weight: 600; color: var(--orange); }
  #hero p { margin-top: 18px; font-size: 18.4px; line-height: 1.6; color: var(--grey); }
  #hero .url { display: inline-flex; align-items: center; gap: 10px; margin-top: 30px; padding: 13px 22px; border-radius: 999px; background: var(--navy); color: #fff; font-weight: 600; font-size: 15px; box-shadow: 0 12px 26px rgba(27,54,93,.25); }
  #hero .url i { width: 8px; height: 8px; border-radius: 50%; background: #F4A261; box-shadow: 0 0 0 4px rgba(244,162,97,.25); }

  .browser { position: absolute; left: 500px; top: 70px; width: 640px; border-radius: 14px; background: #fff; box-shadow: 0 40px 80px rgba(27,54,93,.22), 0 0 0 1px rgba(27,54,93,.10); overflow: hidden; }
  .browser .bar { height: 34px; background: #F1EBDF; display: flex; align-items: center; gap: 7px; padding: 0 14px; border-bottom: 1px solid var(--line); }
  .browser .bar b { width: 10px; height: 10px; border-radius: 50%; background: #D9CDB6; }
  .browser .bar span { margin-left: 14px; flex: 0 0 300px; height: 20px; border-radius: 999px; background: #fff; font: 500 10.5px/20px Inter; color: #8a8273; padding: 0 12px; }
  .browser img { display: block; width: 100%; }

  .phone { border-radius: 30px; background: #0f1b2d; padding: 7px; box-shadow: 0 30px 60px rgba(10,22,40,.35), 0 0 0 1px rgba(255,255,255,.08) inset; }
  .phone img { display: block; width: 100%; border-radius: 24px; }
  #hero .phone { position: absolute; left: 432px; top: 170px; width: 172px; z-index: 3; }

  /* ---------- screens ---------- */
  #screens { height: 584px; background: linear-gradient(160deg,#0c1a33 0%,#0f2347 50%,#0a1628 100%); color: #fff; }
  #screens::after { content: ""; position: absolute; inset: auto 0 0 0; height: 5px; background: var(--orange); }
  #screens .row { position: absolute; left: 0; right: 0; top: 56px; display: flex; justify-content: center; gap: 34px; }
  #screens figure { width: 196px; text-align: center; }
  #screens figure:nth-child(even) { margin-top: 28px; }
  #screens figcaption { margin-top: 18px; }
  #screens figcaption b { display: block; font: 600 19px/1.2 "Playfair Display", serif; }
  #screens figcaption span { display: block; margin-top: 7px; font: 700 10px/1 Manrope; letter-spacing: .2em; text-transform: uppercase; color: #F4A261; }
  #screens .phone { box-shadow: 0 30px 60px rgba(0,0,0,.5), 0 0 0 1px rgba(255,255,255,.14); }

  /* ---------- before / after ---------- */
  #ba { height: 400px; background: linear-gradient(160deg,#0c1a33 0%,#0f2347 50%,#0a1628 100%); padding: 34px; display: grid; grid-template-columns: 250px 1fr 1fr 1fr; gap: 20px; color: #fff; }
  #ba .txt { align-self: center; padding-right: 10px; }
  #ba .txt .label { color: #F4A261; }
  #ba .txt h2 { font: 700 38px/1.08 "Playfair Display", serif; margin-top: 16px; }
  #ba .txt h2 em { font-weight: 600; color: #F4A261; }
  #ba .txt p { margin-top: 14px; font-size: 14.5px; line-height: 1.6; color: #B9C4D6; }
  .pair { position: relative; border-radius: 18px; overflow: hidden; display: grid; grid-template-columns: 1fr 1fr; box-shadow: 0 20px 40px rgba(0,0,0,.4); }
  .pair div { background-size: auto 100%; background-repeat: no-repeat; }
  .pair div:first-child { background-position: left center; }
  .pair div:last-child { background-position: right center; }
  .pair::after { content: ""; position: absolute; left: 50%; top: 0; bottom: 0; width: 3px; margin-left: -1.5px; background: #fff; }
  .pair i { position: absolute; top: 12px; font: 800 9.5px/1 Inter; font-style: normal; letter-spacing: .06em; background: rgba(15,27,45,.82); color: #fff; padding: 6px 9px; border-radius: 999px; z-index: 2; }
  .pair i.b { left: 12px; } .pair i.a { right: 12px; }
  .pair u { position: absolute; left: 50%; top: 50%; width: 34px; height: 34px; margin: -17px 0 0 -17px; border-radius: 50%; background: #fff; z-index: 2; color: var(--navy); font: 700 15px/34px Inter; text-align: center; text-decoration: none; box-shadow: 0 6px 14px rgba(0,0,0,.3); }

  /* ---------- palette ---------- */
  #palette { background: var(--ivory); border: 1px solid var(--line); padding: 30px; display: grid; grid-template-columns: 1.35fr 1.35fr 1fr 1fr 1fr 1.1fr; gap: 14px; }
  .sw { border-radius: 16px; height: 190px; padding: 18px; display: flex; flex-direction: column; justify-content: flex-end; border: 1px solid transparent; }
  .sw b { font: 700 20px/1.1 "Playfair Display", serif; white-space: nowrap; }
  .sw code { font: 600 12.5px/1 ui-monospace, "SF Mono", Menlo, monospace; margin-top: 8px; letter-spacing: .02em; }
  .sw span { font: 700 9.5px/1.3 Manrope; letter-spacing: .16em; text-transform: uppercase; margin-top: 10px; opacity: .78; }
  .sw.dark { color: #fff; } .sw.light { color: var(--navy); border-color: var(--line); }

  /* ---------- type ---------- */
  #type { background: var(--ivory); border: 1px solid var(--line); display: grid; grid-template-columns: 1.25fr 1fr 1fr; }
  #type > div { padding: 34px 32px 30px; border-left: 1px solid var(--line); display: flex; flex-direction: column; }
  #type > div:first-child { border-left: 0; }
  #type .spec { flex: 1; min-height: 120px; display: flex; align-items: center; }
  #type .name { font: 700 15px/1 Inter; margin-top: 18px; }
  #type .role { font: 400 13px/1.5 Inter; color: var(--grey); margin-top: 7px; min-height: 40px; }
  #type .a { font: 700 56px/1.08 "Playfair Display", serif; }
  #type .a em { font-weight: 600; }
  #type .b { font: 400 18.4px/1.6 Inter; color: var(--grey); }
  #type .c { font: 800 12px/1 Manrope; letter-spacing: .22em; text-transform: uppercase; color: var(--orange); display: flex; align-items: center; gap: 14px; }
  #type .c::before, #type .c::after { content: ""; width: 34px; height: 1px; background: #D8CCB4; }
</style>
</head>
<body>

<section class="card" id="hero">
  <div class="copy">
    <div class="logo"><img src="https://www.dryer-ventservices.com/logo.png" alt=""></div>
    <div class="label">Staten Island · NY &amp; NJ</div>
    <h1>Dryer Vent <em>Services</em></h1>
    <p>Cleaning · Repairs · Installations</p>
    <div class="url"><i></i>dryer-ventservices.com</div>
  </div>
  <div class="browser">
    <div class="bar"><b></b><b></b><b></b><span>www.dryer-ventservices.com</span></div>
    <img src="${shot["home-d2"]}" alt="">
  </div>
  <div class="phone"><img src="${shot["home-m2"]}" alt=""></div>
</section>

<section class="card" id="screens">
  <div class="row">
    <figure><div class="phone"><img src="${shot["home-m2"]}" alt=""></div><figcaption><b>Homepage</b><span>/ home</span></figcaption></figure>
    <figure><div class="phone"><img src="${shot["gallery-m2"]}" alt=""></div><figcaption><b>Gallery</b><span>/gallery/</span></figcaption></figure>
    <figure><div class="phone"><img src="${shot["art-m2"]}" alt=""></div><figcaption><b>Articles</b><span>/articles/…/</span></figcaption></figure>
    <figure><div class="phone"><img src="${shot["booking-m2"]}" alt=""></div><figcaption><b>Booking</b><span>/booking/</span></figcaption></figure>
  </div>
</section>

<section class="card" id="ba">
  <div class="txt">
    <div class="label">The difference</div>
    <h2>Before <em class="serif">&amp;</em> After</h2>
    <p>Real jobs from the site's slider: 18 photo pairs, straight from the field.</p>
  </div>
  <div class="pair" data-n="01"></div>
  <div class="pair" data-n="02"></div>
  <div class="pair" data-n="03"></div>
</section>

<section class="card" id="palette">
  <div class="sw dark" style="background:#1B365D"><b>Navy</b><code>#1B365D</code><span>Headings · links</span></div>
  <div class="sw dark" style="background:#C2570B"><b>Orange</b><code>#C2570B</code><span>Buttons · accents</span></div>
  <div class="sw light" style="background:#FAF7F1"><b>Ivory</b><code>#FAF7F1</code><span>Heroes</span></div>
  <div class="sw light" style="background:#FDF8F0"><b>Cream</b><code>#FDF8F0</code><span>Header</span></div>
  <div class="sw light" style="background:#E5DCC9"><b>Hairline</b><code>#E5DCC9</code><span>Borders</span></div>
  <div class="sw dark" style="background:#5D574D"><b>Warm grey</b><code>#5D574D</code><span>Body copy</span></div>
</section>

<section class="card" id="type">
  <div><div class="spec"><div class="a">Who <em>We Are</em></div></div><div class="name">Playfair Display</div><div class="role">Titles, brand name, mobile menu. Real italic for the accent word.</div></div>
  <div><div class="spec"><div class="b">Prevent fires, save energy, and dry clothes faster.</div></div><div class="name">Inter</div><div class="role">Body text, navigation, buttons and forms.</div></div>
  <div><div class="spec"><div class="c">About us</div></div><div class="name">Manrope</div><div class="role">Small uppercase labels above titles.</div></div>
</section>

<script>
  document.querySelectorAll('.pair').forEach((p) => {
    const n = p.dataset.n, base = 'https://www.dryer-ventservices.com/assets/img/before-after/ba' + n;
    p.innerHTML = '<div style="background-image:url(' + base + '-before.webp)"></div><div style="background-image:url(' + base + '-after.webp)"></div><i class="b">BEFORE</i><i class="a">AFTER</i><u>↔</u>';
  });
</script>
</body>
</html>
`;
}
