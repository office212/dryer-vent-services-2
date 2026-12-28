/* GAZETTE behaviour: menu, ticker, developing halftone photos, before/after, gallery box.
   Everything is readable without this file: photos are plain colour, the ticker still shows its facts. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var folder = doc.body.getAttribute('data-img') || '../img/';
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  var hovers = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var each = function (sel, fn, from) { Array.prototype.forEach.call((from || doc).querySelectorAll(sel), fn); };
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };

  /* ---- menu ---- */
  var btn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav'), bar = doc.querySelector('.bar');
  function menu(open) {
    btn.setAttribute('aria-expanded', String(open));
    btn.querySelector('.mb-text').textContent = open ? 'Close' : 'Menu';
    if (open) nav.style.height = (window.innerHeight - bar.getBoundingClientRect().bottom) + 'px';
    nav.classList.toggle('open', open);
    root.classList.toggle('menu-open', open);
  }
  if (btn && nav) {
    btn.addEventListener('click', function () { menu(btn.getAttribute('aria-expanded') !== 'true'); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { menu(false); btn.focus(); } });
    window.addEventListener('resize', function () { if (window.innerWidth > 1099 && nav.classList.contains('open')) menu(false); });
  }
  var plateTop = doc.querySelector('.nameplate');
  if (plateTop && window.IntersectionObserver) new IntersectionObserver(function (es) { root.classList.toggle('stuck', !es[0].isIntersecting); }).observe(plateTop);

  /* ---- ticker ---- */
  each('.ticker', function (t) {
    var b = t.querySelector('.ticker-pause');
    b.addEventListener('click', function () {
      var p = b.getAttribute('aria-pressed') !== 'true';
      b.setAttribute('aria-pressed', String(p));
      if (p) t.setAttribute('data-paused', ''); else t.removeAttribute('data-paused');
    });
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { t.classList.toggle('off', !es[0].isIntersecting); }).observe(t);
  });

  /* ---- developing photos ----
     print   the finished halftone (ink dots on paper), drawn once per size
     canvas  what is on screen: the print with holes punched in it, so the colour photo below shows through
     v[]     how far each hole is open, 0 to 1. A wave grows from the pointer and opens them. */
  var PAPER = '#f2ede3', INK = '#16130f';
  function Plate(el) {
    var frame = el.querySelector('.plate-frame'), img = frame.querySelector('img'), link = el.closest('a');
    var button = el.querySelector('.develop');
    var canvas = doc.createElement('canvas'), ctx = canvas.getContext('2d'), print = doc.createElement('canvas');
    var spot = (el.getAttribute('data-spot') || '').split(',').map(Number);
    var W = 0, H = 0, dpr = 1, cells = [], v, floor, noise, size = 8;
    var on = false, kept = false, px = 0, py = 0, reach = 0, raf = 0, last = 0, ready = false;
    canvas.setAttribute('aria-hidden', 'true');

    function draw() {
      W = frame.clientWidth; H = frame.clientHeight;
      if (!W || !H || !img.naturalWidth) return;
      dpr = Math.min(window.devicePixelRatio || 1, 2);
      canvas.width = print.width = Math.round(W * dpr); canvas.height = print.height = Math.round(H * dpr);
      var c = clamp(W / 165, 2.7, 4.6), a = Math.SQRT1_2 * c;          // dot pitch; the grid is turned 45 degrees
      var sw = Math.ceil(W / a) + 2, sh = Math.ceil(H / a) + 2;
      // sample the photo exactly as object-fit: cover shows it
      var s = doc.createElement('canvas'); s.width = sw; s.height = sh;
      var sx = s.getContext('2d', { willReadFrequently: true });
      var k = Math.max(W / img.naturalWidth, H / img.naturalHeight), pos = getComputedStyle(img).objectPosition.split(' ').map(parseFloat);
      var dw = img.naturalWidth * k, dh = img.naturalHeight * k;
      sx.imageSmoothingQuality = 'high';
      sx.drawImage(img, (W - dw) * pos[0] / 100 / a, (H - dh) * pos[1] / 100 / a, dw / a, dh / a);
      var data = sx.getImageData(0, 0, sw, sh).data, n = sw * sh, L = new Float32Array(n), hist = new Uint32Array(256), i;
      // past the photo's edge the sample is empty: repeat the last tone
      for (i = 0; i < n; i++) {
        if (data[i * 4 + 3] < 250) { L[i] = i % sw > 1 ? L[i - 1] : i >= sw ? L[i - sw] : 255; if (i >= 2 * sw && data[(i - i % sw + 2) * 4 + 3] < 250) L[i] = L[i - sw]; continue; }
        L[i] = data[i * 4] * 0.3 + data[i * 4 + 1] * 0.59 + data[i * 4 + 2] * 0.11; hist[L[i] | 0]++; }
      var lo = 0, hi = 255, sum = 0;
      while (lo < 254 && (sum += hist[lo]) < n * 0.03) lo++;
      sum = 0; while (hi > lo + 1 && (sum += hist[hi]) < n * 0.04) hi--;
      var p = print.getContext('2d');
      p.setTransform(dpr, 0, 0, dpr, 0, 0); p.fillStyle = PAPER; p.fillRect(0, 0, W, H); p.fillStyle = INK; p.beginPath();
      for (var y = 0; y < sh; y++) for (var x = y % 2; x < sw; x += 2) {
        i = y * sw + x;
        // a light unsharp mask keeps edges crisp at this coarse screen
        var near = x > 1 && x < sw - 2 && y > 1 && y < sh - 2 ? (L[i - 2] + L[i + 2] + L[i - 2 * sw] + L[i + 2 * sw]) / 4 : L[i];
        var t = clamp((L[i] + (L[i] - near) * 0.7 - lo) / (hi - lo), 0, 1), r = c * 0.76 * Math.sqrt(1 - Math.pow(t, 0.92));
        if (r > 0.25) { p.moveTo(x * a + r, y * a); p.arc(x * a, y * a, r, 0, 6.2832); }
      }
      p.fill();
      // the coarser grid that develops
      size = clamp(W / 80, 5, 9);
      var cols = Math.ceil(W / size) + 1, rows = Math.ceil(H / size) + 1, old = v && v.length === cols * rows ? v : null;
      cells = []; v = old || new Float32Array(cols * rows); floor = new Float32Array(cols * rows); noise = new Float32Array(cols * rows);
      for (i = 0; i < cols * rows; i++) {
        var X = (i % cols) * size, Y = Math.floor(i / cols) * size; cells.push(X, Y);
        noise[i] = Math.abs(Math.sin(i * 12.9898) * 43758.5453) % 1;
        if (spot.length === 3) floor[i] = clamp((spot[2] * W - Math.hypot(X - spot[0] * W, Y - spot[1] * H)) / 34 + 0.5, 0, 1);
        v[i] = Math.max(on ? 1 : old ? v[i] : 0, floor[i]);
      }
      ready = true; paint();
      if (!canvas.parentNode) frame.appendChild(canvas);
      el.classList.add('printed'); el.setAttribute('data-live', '');
    }

    function paint() {
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalCompositeOperation = 'source-over';
      ctx.clearRect(0, 0, canvas.width, canvas.height); ctx.drawImage(print, 0, 0);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.globalCompositeOperation = 'destination-out'; ctx.beginPath();
      var h = size / 2 + 0.3;
      for (var i = 0; i < v.length; i++) if (v[i] > 0.02) {
        var x = cells[i * 2], y = cells[i * 2 + 1];
        if (v[i] >= 1) ctx.rect(x - h, y - h, h * 2, h * 2);
        else { var r = v[i] * size * 0.72; ctx.moveTo(x + r, y); ctx.arc(x, y, r, 0, 6.2832); }
      }
      ctx.fill();
    }

    function frameStep(now) {
      raf = 0;
      var dt = Math.min(0.05, (now - last) / 1000 || 0.016), moving = false; last = now;
      if (on) reach += dt * (110 + reach * 2.6);                       // starts under the pointer, then floods
      for (var i = 0; i < v.length; i++) {
        var goal = on ? clamp((reach - Math.hypot(cells[i * 2] - px, cells[i * 2 + 1] - py)) / 80 + noise[i] * 0.35 - 0.2, 0, 1) : floor[i];
        if (on) { if (goal > v[i]) v[i] = Math.min(goal, v[i] + dt * 5); if (v[i] < 1) moving = true; }
        else if (v[i] > goal) { v[i] = Math.max(goal, v[i] - dt * (1.4 + noise[i] * 2.4)); moving = true; }
      }
      paint();
      if (moving && !doc.hidden) raf = requestAnimationFrame(frameStep);
    }
    function set(state, x, y) {
      if (state && !on) reach = 24;
      if (x !== undefined) { px = x; py = y; }
      on = state;
      if (button) { button.setAttribute('aria-pressed', String(on)); button.textContent = on ? 'Print again' : 'Show in color'; }
      if (!ready) return;
      if (calm.matches) { for (var i = 0; i < v.length; i++) v[i] = on ? 1 : floor[i]; paint(); return; }
      if (!raf) { last = performance.now(); raf = requestAnimationFrame(frameStep); }
    }
    function at(e) { var r = frame.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; }
    var mid = function () { return spot.length === 3 ? [spot[0] * W, spot[1] * H] : [W / 2, H / 2]; };

    this.arrive = function () { if (!on && !this.touched) { var m = mid(); set(true, m[0], m[1]); } };
    var self = this, host = link || frame;
    host.addEventListener('pointerenter', function (e) {
      if (e.pointerType !== 'mouse' || kept) return;
      var r = at(e); set(true, clamp(r[0], 0, W), clamp(r[1], 0, H));
    });
    host.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse' && on && raf) { var r = at(e); px = clamp(r[0], 0, W); py = clamp(r[1], 0, H); } });
    host.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse' && !kept) set(false); });
    if (link) {
      link.addEventListener('focus', function () { if (link.matches(':focus-visible')) { var m = mid(); set(true, m[0], m[1]); } });
      link.addEventListener('blur', function () { if (hovers) set(false); });
    } else {
      frame.addEventListener('click', function (e) {
        var r = at(e); self.touched = true;
        if (e.pointerType ? e.pointerType === 'mouse' : hovers) { kept = !kept; set(kept, r[0], r[1]); } else set(!on, r[0], r[1]);
      });
      if (button) button.addEventListener('click', function () { self.touched = true; var m = mid(); kept = !on; set(!on, m[0], m[1]); });
    }

    function start() { try { draw(); } catch (e) { el.classList.add('plain'); return; }
      if (window.ResizeObserver) { var w = W, wait; new ResizeObserver(function () { if (frame.clientWidth === w) return; w = frame.clientWidth; clearTimeout(wait); wait = setTimeout(draw, 120); }).observe(frame); } }
    if (img.complete && img.naturalWidth) start(); else { img.addEventListener('load', start, { once: true }); img.addEventListener('error', function () { el.classList.add('plain'); }); }
  }

  var plates = doc.querySelectorAll('[data-plate]');
  if (!window.IntersectionObserver || !window.CanvasRenderingContext2D) each('[data-plate]', function (p) { p.classList.add('plain'); });
  else {
    var made = new Map();
    var near = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { near.unobserve(e.target); made.set(e.target, new Plate(e.target)); if (!hovers) waiting ? waiting.push(e.target) : watch(e.target); } }); }, { rootMargin: '500px 0px' });
    // touch screens: a photo develops once it reaches reading height
    var read = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { read.unobserve(e.target); made.get(e.target.parentNode).arrive(); } }); }, { rootMargin: '0px 0px -38% 0px', threshold: 0.45 });
    // nothing develops before the visitor has moved, so the first screen is seen in print
    var waiting = [], watch = function (p) { read.observe(p.querySelector('.plate-frame')); };
    var begin = function () { if (window.scrollY < 70) return; window.removeEventListener('scroll', begin); var w = waiting; waiting = null; w.forEach(watch); };
    window.addEventListener('scroll', begin, { passive: true });
    Array.prototype.forEach.call(plates, function (p) { near.observe(p); });
  }

  /* ---- before / after ---- */
  each('.ba', function (ba) {
    var pairs = ba.getAttribute('data-pairs').split(','), i = +ba.getAttribute('data-start') || 0, ticket = 0;
    var view = ba.querySelector('.ba-view'), range = ba.querySelector('input[type="range"]'), count = ba.querySelector('.ba-count');
    var before = ba.querySelector('.ba-before'), after = ba.querySelector('.ba-after'), touched = false;
    function set(x) { view.style.setProperty('--pos', x + '%'); }
    function show(n) {
      i = (n + pairs.length) % pairs.length; touched = true;
      var my = ++ticket, a = new Image(), b = new Image(), left = 2;
      count.textContent = 'Job ' + (i + 1) + ' of ' + pairs.length;
      each('.ba-pick', function (p) { if (+p.getAttribute('data-job') === i) p.setAttribute('aria-current', 'true'); else p.removeAttribute('aria-current'); }, ba);
      a.onload = b.onload = function () { if (--left || my !== ticket) return; before.src = a.src; after.src = b.src; range.value = 50; set(50); };   // both sides change together
      a.src = folder + pairs[i] + '-before.webp'; b.src = folder + pairs[i] + '-after.webp';
    }
    range.addEventListener('input', function () { touched = true; set(range.value); });
    range.addEventListener('pointerdown', function () { touched = true; });
    set(range.value);
    ba.querySelector('.ba-prev').addEventListener('click', function () { show(i - 1); });
    ba.querySelector('.ba-next').addEventListener('click', function () { show(i + 1); });
    each('.ba-pick', function (p) { p.addEventListener('click', function () { show(+p.getAttribute('data-job')); }); }, ba);
    // one short sweep when first seen, to show that the divider moves
    if (window.IntersectionObserver && !calm.matches) {
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return;
        io.disconnect(); var t0 = performance.now();
        requestAnimationFrame(function step(now) {
          var t = (now - t0) / 1900; if (touched) return;
          if (t >= 1) { set(50); return; }
          set(50 + Math.sin(t * Math.PI * 2) * 16 * (1 - t * 0.4)); requestAnimationFrame(step);
        });
      }, { threshold: 0.6 });
      io.observe(view);
    }
  });

  /* ---- gallery ---- */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) {
    each('.gallery .shot', function (b) {
      b.addEventListener('click', function () {
        var im = b.querySelector('img'), big = box.querySelector('img');
        big.src = im.currentSrc || im.src; big.alt = im.alt; box.querySelector('p').textContent = im.alt; box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }
})();
