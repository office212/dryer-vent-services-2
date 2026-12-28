/* 17 INDUSTRIAL: menu, brush that spins with the scroll, diagonal wipes, power slider, quote rail, lightbox. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement, body = doc.body;
  root.classList.add('js');
  var img = body.getAttribute('data-img') || '../img/';
  var mq = window.matchMedia('(prefers-reduced-motion: reduce)');
  function calm() { return mq.matches; }
  function all(s, el) { return [].slice.call((el || doc).querySelectorAll(s)); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  /* ---- menu */
  var header = doc.querySelector('.site-header'), btn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  function menu(open) {
    btn.setAttribute('aria-expanded', String(open));
    btn.querySelector('span').textContent = open ? 'Close' : 'Menu';
    nav.classList.toggle('open', open);
    root.classList.toggle('menu-open', open);
    all('main, footer, .dock').forEach(function (el) { el.inert = open; });
  }
  btn.addEventListener('click', function () { menu(btn.getAttribute('aria-expanded') !== 'true'); });
  doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { menu(false); btn.focus(); } });
  window.matchMedia('(min-width: 1100px)').addEventListener('change', function () { menu(false); });

  /* ---- spinning brushes and leaning headlines: one loop, asleep when nothing moves */
  var spinners = [], heads = [], seen = new Set();
  var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) seen.add(e.target); else { seen.delete(e.target); if (e.target.tagName === 'H2') e.target.style.transform = ''; } }); });
  all('.spin').forEach(function (s) { spinners.push(s); io.observe(s); });
  all('.band h2').forEach(function (h) { heads.push(h); io.observe(h); });
  var lastY = window.scrollY, vel = 0, ang = 0, lean = 0, raf = 0, prev = 0;
  function tick(t) {
    var dt = clamp(t - prev, 8, 40); prev = t;
    ang = (ang + vel * dt) % 360;
    vel *= Math.pow(0.9966, dt);                     // coasts for about a second
    lean += (clamp(vel * -5.5, -5, 5) - lean) * 0.2;
    spinners.forEach(function (s) { if (seen.has(s)) s.style.transform = 'rotate(' + ang.toFixed(1) + 'deg)'; });
    heads.forEach(function (h) { if (seen.has(h)) h.style.transform = Math.abs(lean) < 0.05 ? '' : 'skewX(' + lean.toFixed(2) + 'deg)'; });
    if (Math.abs(vel) > 0.004 || Math.abs(lean) > 0.05) raf = requestAnimationFrame(tick); else { raf = 0; vel = 0; }
  }
  function wake() { if (!raf && !calm()) { prev = performance.now(); raf = requestAnimationFrame(tick); } }
  function kick(v) { vel = clamp(vel + v, -1.5, 1.5); wake(); }

  var dock = doc.querySelector('.dock'), edge = doc.querySelector('.edge-brush'), turn = lastY;
  function onScroll() {
    var y = window.scrollY, d = y - lastY; lastY = y;
    if (!calm()) kick(clamp(d, -160, 160) * 0.006);
    if (dock) dock.classList.toggle('on', y > 420);
    if ((d > 0) !== (y > turn)) turn = y - d;
    if (y < 80 || y < turn - 30) header.classList.remove('away');
    else if (d > 0 && y > 300 && !nav.classList.contains('open') && !header.contains(doc.activeElement)) header.classList.add('away');
    if (d > 0 && y > turn + 30) turn = y - 30; else if (d < 0 && y < turn - 30) turn = y + 31;
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  header.addEventListener('focusin', function () { header.classList.remove('away'); });
  onScroll();
  all('[data-top]').forEach(function (b) { b.addEventListener('click', function () { kick(-1.5); window.scrollTo({ top: 0, behavior: calm() ? 'auto' : 'smooth' }); }); });
  if (edge) edge.addEventListener('pointerenter', function () { kick(0.5); });
  var close = doc.querySelector('.cta');
  if (edge && close) new IntersectionObserver(function (es) { edge.classList.toggle('off', es[0].isIntersecting || es[0].boundingClientRect.top < 0); }, { rootMargin: '0px 0px -30% 0px' }).observe(close);

  /* ---- each band below the fold wipes in along the diagonal, once */
  if (!calm() && body.classList.contains('page-home')) {
    var wipe = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting || e.boundingClientRect.top < 0) open(e.target); });
    }, { rootMargin: '0px 0px -16% 0px' });
    var open = function (b) {
      wipe.unobserve(b); if (b.classList.contains('in')) return;
      b.classList.add('in'); setTimeout(function () { b.classList.remove('wipe', 'in'); }, 760);
    };
    all('.band').forEach(function (b) {
      if (b.getBoundingClientRect().top < innerHeight * 0.8) return;
      b.classList.add('wipe'); wipe.observe(b);
      b.addEventListener('focusin', function () { if (b.classList.contains('wipe')) open(b); });
    });
  }

  /* ---- power slider */
  all('.power').forEach(function (pw) {
    var pairs = pw.getAttribute('data-pairs').split(','), stage = pw.querySelector('.power-stage'), range = pw.querySelector('input');
    var before = pw.querySelector('.ba-before'), after = pw.querySelector('.ba-after'), num = pw.querySelector('.ba-count b');
    var br = pw.querySelector('.power-handle .brush'), segs = all('.meter i', pw);
    var i = 0, p = 0.42, rot = 0, anim = 0, touched = false, W = stage.offsetWidth, H = stage.offsetHeight;
    function set(v, quiet) {
      v = clamp(v, 0, 1); var run = W - H * 0.2126;
      rot += (v - p) * run / 62 * 57.3; p = v;       // rolls exactly as far as it travels
      pw.style.setProperty('--p', v.toFixed(4));
      br.style.transform = 'rotate(' + rot.toFixed(1) + 'deg)';
      segs.forEach(function (s, k) { s.classList.toggle('on', (k + 0.5) / segs.length > v); });
      pw.classList.toggle('full', v < 0.14); pw.classList.toggle('none', v > 0.86);
      if (!quiet) range.value = Math.round(v * 100);
    }
    function go(to, ms) {
      cancelAnimationFrame(anim); if (calm()) return set(to);
      var a = p, t0 = performance.now();
      (function step(t) { var k = clamp((t - t0) / ms, 0, 1); k = k < 0.5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2; set(a + (to - a) * k); if (t - t0 < ms) anim = requestAnimationFrame(step); })(t0);
    }
    function at(e) { var r = stage.getBoundingClientRect(), s = r.height * 0.2126; var y = (e.clientY - r.top) / r.height; return (e.clientX - r.left - s * (1 - y)) / (r.width - s); }
    addEventListener('resize', function () { W = stage.offsetWidth; H = stage.offsetHeight; });
    range.addEventListener('input', function () { touched = true; cancelAnimationFrame(anim); set(range.value / 100, true); });

    var down = null;
    stage.addEventListener('pointerdown', function (e) {
      if (e.button) return; touched = true; cancelAnimationFrame(anim);
      down = { x: e.clientX, off: p - at(e), moved: false };
      if (Math.abs(down.off) > 0.2) down.off = 0;
    });
    stage.addEventListener('mousedown', function (e) { e.preventDefault(); range.focus({ preventScroll: true }); });
    stage.addEventListener('pointermove', function (e) {
      if (!down) return;
      if (!down.moved) { if (Math.abs(e.clientX - down.x) < 5) return; down.moved = true; try { stage.setPointerCapture(e.pointerId); } catch (x) {} }
      set(at(e) + down.off);
    });
    stage.addEventListener('pointerup', function (e) { if (down && !down.moved) go(clamp(at(e), 0.02, 0.98), 280); down = null; });
    stage.addEventListener('pointercancel', function () { down = null; });

    function src(n, k) { return img + pairs[(n + pairs.length) % pairs.length] + '-' + k + '.webp'; }
    function warm(n) { ['before', 'after'].forEach(function (k) { new Image().src = src(n, k); }); }
    function show(n) {
      touched = true; i = (n + pairs.length) % pairs.length;
      before.src = src(i, 'before'); after.src = src(i, 'after'); num.textContent = i + 1;
      before.alt = 'Job ' + (i + 1) + ', before'; after.alt = 'Job ' + (i + 1) + ', after';
      cancelAnimationFrame(anim); set(0.94); go(0.42, 520); warm(i + 1);
    }
    pw.querySelector('.ba-prev').addEventListener('click', function () { show(i - 1); });
    pw.querySelector('.ba-next').addEventListener('click', function () { show(i + 1); });
    // one short pass when first seen: shows what the brush does
    var once = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return; once.disconnect(); warm(1);
      if (touched || calm()) return;
      set(0.8); setTimeout(function () { if (!touched) go(0.42, 900); }, 620);
    }, { threshold: 0.55 });
    once.observe(stage);
    set(p);
  });

  /* ---- quote rail: drag with the mouse, swipe by touch, arrow keys when focused */
  all('.rail').forEach(function (r) {
    var d = null;
    r.addEventListener('mousedown', function (e) { e.preventDefault(); r.focus({ preventScroll: true }); });
    r.addEventListener('pointerdown', function (e) { if (e.pointerType === 'mouse' && !e.button) d = { x: e.clientX, s: r.scrollLeft, v: 0, l: e.clientX }; });
    addEventListener('pointermove', function (e) { if (!d) return; r.classList.add('drag'); d.v = e.clientX - d.l; d.l = e.clientX; r.scrollLeft = d.s - (e.clientX - d.x); e.preventDefault(); });
    addEventListener('pointerup', function () { if (!d) return; var v = d.v; d = null; r.classList.remove('drag'); if (Math.abs(v) > 3) r.scrollBy({ left: clamp(-v * 8, -320, 320), behavior: calm() ? 'auto' : 'smooth' }); });
  });

  /* ---- gallery lightbox */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) {
    all('.gallery .shot').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = b.querySelector('img'), big = box.querySelector('img');
        big.src = im.currentSrc || im.src; big.alt = im.alt; box.querySelector('p').textContent = im.alt; box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }
})();
