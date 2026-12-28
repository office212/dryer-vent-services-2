/* FLASHLIGHT. Everything on the page is readable without this file; it only moves the light. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var img = doc.body.getAttribute('data-img') || '../img/';
  var calmQ = window.matchMedia('(prefers-reduced-motion: reduce)');
  var each = function (sel, fn, el) { Array.prototype.forEach.call((el || doc).querySelectorAll(sel), fn); };

  /* ---------- phone menu: a lit sheet under the bar ---------- */
  var btn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  if (btn && nav) {
    var wide = window.matchMedia('(min-width: 1180px)');
    var setMenu = function (open, focus) {
      btn.setAttribute('aria-expanded', String(open));
      btn.querySelector('.menu-word').textContent = open ? 'Close' : 'Menu';
      root.classList.toggle('menu-open', open);
      each('main, .site-footer', function (el) { el.inert = open; });
      if (focus) btn.focus();
    };
    btn.addEventListener('click', function () { setMenu(btn.getAttribute('aria-expanded') !== 'true'); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && root.classList.contains('menu-open')) setMenu(false, true); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a') && root.classList.contains('menu-open')) setMenu(false); });
    wide.addEventListener('change', function () { if (wide.matches) setMenu(false); });
  }

  /* ---------- the flashlight ---------- */
  var hero = doc.querySelector('.hero'), scene = doc.querySelector('.scene');
  if (hero && scene) (function () {
    var stage = scene.querySelector('.stage'), lights = scene.querySelector('.lights');
    var W = 1, H = 1, x = 0, y = 0, tx = 0, ty = 0, phase = 0;
    var last = 0, touched = -1e9, raf = 0, seen = true, finger = false;
    var IDLE = 3500, LAP = 16000;
    function measure() { W = stage.clientWidth || 1; H = stage.clientHeight || 1; }
    function put() {
      scene.style.setProperty('--bx', x.toFixed(1) + 'px');
      scene.style.setProperty('--by', y.toFixed(1) + 'px');
    }
    function rest() { tx = W * 0.54; ty = H * 0.56; }
    function frame(now) {
      raf = 0;
      var dt = Math.min(64, now - (last || now)); last = now;
      var idle = now - touched > IDLE && !finger;
      if (idle) {                                     // a slow figure of eight around the mouth of the duct
        phase += dt / LAP * Math.PI * 2;
        tx = W * (0.57 + 0.19 * Math.sin(phase));
        ty = H * (0.56 + 0.11 * Math.sin(phase * 2));
      }
      var k = 1 - Math.exp(-dt / (idle ? 420 : 90));  // the lamp has a little weight
      x += (tx - x) * k; y += (ty - y) * k;
      put(); run();
    }
    function run() {
      if (!raf && seen && !doc.hidden && !lights.checked && !calmQ.matches) raf = requestAnimationFrame(frame);
    }
    function halt() { if (raf) cancelAnimationFrame(raf); raf = 0; last = 0; }
    function aim(nx, ny) {
      tx = Math.max(-W, Math.min(W, nx)); ty = Math.max(0, Math.min(H, ny));
      touched = performance.now();
      scene.classList.add('held');
      if (calmQ.matches) { x = tx; y = ty; put(); } else run();
    }
    function point(e) { var r = stage.getBoundingClientRect(); aim(e.clientX - r.left, e.clientY - r.top); }

    hero.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse' || finger) point(e); });
    stage.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') { finger = true; point(e); } });
    ['pointerup', 'pointercancel'].forEach(function (t) {
      window.addEventListener(t, function () { if (finger) { finger = false; touched = performance.now(); } });
    });
    stage.addEventListener('keydown', function (e) {
      var s = e.shiftKey ? 90 : 36, d = { ArrowLeft: [-s, 0], ArrowRight: [s, 0], ArrowUp: [0, -s], ArrowDown: [0, s] }[e.key];
      if (e.key === 'Home') { e.preventDefault(); aim(W * 0.54, H * 0.56); return; }
      if (!d) return;
      e.preventDefault();
      if (performance.now() - touched > IDLE) { tx = x; ty = y; }
      aim(Math.max(0, tx + d[0]), ty + d[1]);
    });
    lights.addEventListener('change', function () { if (lights.checked) halt(); else run(); });
    new IntersectionObserver(function (en) { seen = en[0].isIntersecting; if (seen) run(); else halt(); }).observe(scene);
    doc.addEventListener('visibilitychange', function () { if (doc.hidden) halt(); else run(); });
    calmQ.addEventListener('change', function () { halt(); rest(); x = tx; y = ty; put(); run(); });
    window.addEventListener('resize', function () {
      var ow = W, oh = H; measure();
      x *= W / ow; y *= H / oh; tx *= W / ow; ty *= H / oh; put();
    });
    measure(); rest(); x = tx; y = ty; put(); run();
  })();

  /* ---------- light arriving: pools, shades, beacons, ticks ---------- */
  var lit = new IntersectionObserver(function (en) {
    en.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('on'); lit.unobserve(e.target); } });
  }, { rootMargin: '0px 0px -22% 0px', threshold: 0.15 });
  each('.pool, .shade, .stops', function (el) { lit.observe(el); });
  var live = new IntersectionObserver(function (en) {   // the beacons breathe only while they are on screen
    en.forEach(function (e) { e.target.classList.toggle('live', e.isIntersecting); });
  });
  each('.area-groups', function (el) { live.observe(el); });

  each('.sheet, .way', function (sheet) {
    var items = sheet.querySelectorAll('li'), queue = [], busy = false, done = 0;
    function next() {                                   // one box at a time, the way an inspector works
      var li = queue.shift(); busy = !!li; if (!li) return;
      li.classList.add('ticked');
      if (++done === items.length) sheet.classList.add('clear');
      setTimeout(next, calmQ.matches ? 0 : 340);
    }
    var io = new IntersectionObserver(function (en) {
      en.forEach(function (e) {
        // ticked when it has risen past the lower third, or was already scrolled past
        if (e.isIntersecting || e.boundingClientRect.top < 0) { io.unobserve(e.target); queue.push(e.target); }
      });
      if (!busy) next();
    }, { rootMargin: '0px 0px -34% 0px', threshold: 0.5 });
    Array.prototype.forEach.call(items, function (li) { io.observe(li); });
  });

  /* ---------- the small spot inside a panel ---------- */
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) each('.panel', function (p) {
    var spot = p.querySelector('.spot');
    if (spot) p.addEventListener('pointermove', function (e) {
      var r = p.getBoundingClientRect();
      spot.style.transform = 'translate3d(' + (e.clientX - r.left) + 'px,' + (e.clientY - r.top) + 'px,0)';
    });
  });

  /* ---------- Found / Fixed: step through the jobs ---------- */
  each('.ba', function (ba) {
    var pairs = (ba.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var b = ba.querySelector('.ba-before'), a = ba.querySelector('.ba-after'), count = ba.querySelector('.ba-count');
    var prints = ba.querySelector('.ba-prints'), i = 0, turn = 0, sx = null, sy = 0;
    var alts = [b.alt, a.alt];
    function load(src) { return new Promise(function (ok) { var m = new Image(); m.onload = m.onerror = ok; m.src = src; }); }
    function show(n) {
      i = (n + pairs.length) % pairs.length;
      var mine = ++turn, sb = img + pairs[i] + '-before.webp', sa = img + pairs[i] + '-after.webp';
      count.textContent = 'Job ' + (i + 1) + ' of ' + pairs.length;
      ba.classList.add('dip');
      Promise.all([load(sb), load(sa), new Promise(function (ok) { setTimeout(ok, calmQ.matches ? 0 : 190); })]).then(function () {
        if (mine !== turn) return;
        b.src = sb; a.src = sa;
        b.alt = i ? 'Job ' + (i + 1) + ', before' : alts[0];
        a.alt = i ? 'Job ' + (i + 1) + ', after' : alts[1];
        ba.classList.remove('dip');
      });
    }
    ba.querySelector('.ba-prev').addEventListener('click', function () { show(i - 1); });
    ba.querySelector('.ba-next').addEventListener('click', function () { show(i + 1); });
    ba.querySelector('.ba-step').addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); show(i + 1); }
      if (e.key === 'ArrowLeft') { e.preventDefault(); show(i - 1); }
    });
    prints.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
    prints.addEventListener('touchend', function (e) {
      if (sx === null) return;
      var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy; sx = null;
      if (Math.abs(dx) > 44 && Math.abs(dx) > Math.abs(dy) * 1.5) show(i + (dx < 0 ? 1 : -1));
    }, { passive: true });
  });

  /* ---------- the torch: one light crosses every photo of a .wall ---------- */
  each('.wall', function (wall) {
    var shades = wall.classList.contains('lost-art') ? [wall] : Array.prototype.slice.call(wall.querySelectorAll('.shade'));
    var lone = shades.length === 1, raf = 0, px = 0, py = 0;
    var R = lone ? 0 : wall.classList.contains('gallery') ? 330 : 240;    // a lone photo keeps its own circle
    function paint() {
      raf = 0;
      var rects = shades.map(function (s) { return s.getBoundingClientRect(); });
      shades.forEach(function (s, i) {
        var b = rects[i], near = px > b.left - R && px < b.right + R && py > b.top - R && py < b.bottom + R;
        if (near || lone) {
          s.style.setProperty('--mx', (px - b.left).toFixed(0) + 'px'); s.style.setProperty('--my', (py - b.top).toFixed(0) + 'px');
          if (R) s.style.setProperty('--torch', R + 'px');
        } else if (s.style.getPropertyValue('--torch')) s.style.removeProperty('--torch');
      });
    }
    function at(e) { px = e.clientX; py = e.clientY; if (!raf) raf = requestAnimationFrame(paint); wall.classList.add('held'); }
    wall.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse' || lone) at(e); });
    wall.addEventListener('pointerdown', function (e) { if (lone) at(e); });
    wall.addEventListener('pointerleave', function () {
      if (raf) { cancelAnimationFrame(raf); raf = 0; }
      shades.forEach(function (s) { if (lone) { if (s !== wall) { s.style.removeProperty('--mx'); s.style.removeProperty('--my'); } } else if (s.style.getPropertyValue('--torch')) s.style.removeProperty('--torch'); });
    });
  });

  /* ---------- the ray: in a dark room the lamp turns toward the pointer ---------- */
  if (window.matchMedia('(hover: hover) and (pointer: fine)').matches) each('.ray', function (ray) {
    var room = ray.closest('section, .contact-dark');
    room.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var r = room.getBoundingClientRect(), y = r.top;
      for (var n = ray, t = 0; n && n !== room; n = n.offsetParent) t += n.offsetTop;   // the pivot, free of the rotation
      var a = Math.atan2(e.clientY - (y + t + ray.offsetHeight / 2), Math.max(140, e.clientX - r.left)) * 180 / Math.PI;
      ray.style.setProperty('--aim', Math.max(-38, Math.min(38, a)).toFixed(1) + 'deg');
    });
    room.addEventListener('pointerleave', function () { ray.style.removeProperty('--aim'); });
  });

  /* ---------- services: the photo of the row at hand ---------- */
  var viewer = doc.querySelector('.viewer');
  if (viewer) (function () {
    var pics = viewer.querySelectorAll('img'), rows = doc.querySelectorAll('.insp li');
    function light(n) {
      each('.insp li', function (li, k) { li.classList.toggle('here', k === n); });
      Array.prototype.forEach.call(pics, function (p, k) { if (k === n) p.loading = 'eager'; p.classList.toggle('on', k === n); });
    }
    Array.prototype.forEach.call(rows, function (li, n) {
      li.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') light(n); });
      li.addEventListener('focusin', function () { light(n); });
    });
    var raf = 0, now = -1;
    function mid() {                                    // while scrolling: the last row above the middle of the screen
      raf = 0; var n = 0;
      Array.prototype.forEach.call(rows, function (li, k) { if (li.getBoundingClientRect().top < window.innerHeight * 0.55) n = k; });
      if (n !== now) light(now = n);
    }
    window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(mid); }, { passive: true });
    mid();
  })();

  /* ---------- article: progress and place ---------- */
  var bar = doc.querySelector('.read i'), prose = doc.querySelector('.prose');
  if (bar && prose) (function () {
    var links = doc.querySelectorAll('.toc a'), heads = doc.querySelectorAll('.prose h2[id]'), raf = 0;
    function mark() {
      raf = 0;
      var r = prose.getBoundingClientRect(), vh = window.innerHeight, here = 0;
      bar.style.transform = 'scaleX(' + Math.max(0, Math.min(1, (vh * 0.6 - r.top) / r.height)).toFixed(4) + ')';
      Array.prototype.forEach.call(heads, function (h, i) { if (h.getBoundingClientRect().top < vh * 0.42) here = i; });
      Array.prototype.forEach.call(links, function (a, i) { a.classList.toggle('here', i === here); });
    }
    window.addEventListener('scroll', function () { if (!raf) raf = requestAnimationFrame(mark); }, { passive: true });
    window.addEventListener('resize', mark); mark();
  })();

  /* ---------- gallery: open a photo large; buttons, arrow keys and swipe step, Escape closes ---------- */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) (function () {
    var shots = doc.querySelectorAll('.gallery .shot'), big = box.querySelector('img'), stage = box.querySelector('.lb-stage'), at = 0, turn = 0, sx = null, sy = 0;
    function show(n) {
      at = (n + shots.length) % shots.length;
      var im = shots[at].querySelector('img'), mine = ++turn, next = new Image();
      box.querySelector('.lb-cap').textContent = shots[at].querySelector('.cap').textContent;
      box.querySelector('.lb-count').textContent = (at + 1) + ' of ' + shots.length;
      big.classList.add('dip');
      next.onload = next.onerror = function () { if (mine !== turn) return; big.src = next.src; big.alt = im.alt; big.classList.remove('dip'); };
      next.src = im.src;
    }
    Array.prototype.forEach.call(shots, function (b, n) { b.addEventListener('click', function () { show(n); box.showModal(); root.style.overflow = 'hidden'; box.querySelector('.lb-next').focus(); }); });
    box.addEventListener('close', function () { root.style.overflow = ''; shots[at].focus(); });
    box.querySelector('.lb-prev').addEventListener('click', function () { show(at - 1); });
    box.querySelector('.lb-next').addEventListener('click', function () { show(at + 1); });
    box.addEventListener('keydown', function (e) { if (e.key === 'ArrowRight') show(at + 1); if (e.key === 'ArrowLeft') show(at - 1); });
    stage.addEventListener('click', function (e) { if (e.target === stage) box.close(); });
    stage.addEventListener('touchstart', function (e) { sx = e.touches[0].clientX; sy = e.touches[0].clientY; }, { passive: true });
    stage.addEventListener('touchend', function (e) {
      if (sx === null) return;
      var dx = e.changedTouches[0].clientX - sx, dy = e.changedTouches[0].clientY - sy; sx = null;
      if (Math.abs(dx) > 44 && Math.abs(dx) > Math.abs(dy) * 1.5) show(at + (dx < 0 ? 1 : -1));
    }, { passive: true });
  })();
})();
