/* ISOBAR: phone menu, the live chart of the homepage, before and after, services, gallery. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var img = doc.body.getAttribute('data-img') || '../img/';
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---- menu ---- */
  var btn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  if (btn && nav) {
    var menu = function (open) {
      btn.setAttribute('aria-expanded', String(open));
      btn.querySelector('.menu-word').textContent = open ? 'Close' : 'Menu';
      nav.classList.toggle('open', open);
      root.style.overflow = open ? 'hidden' : '';
    };
    btn.addEventListener('click', function () { menu(btn.getAttribute('aria-expanded') !== 'true'); });
    doc.addEventListener('keydown', function (e) {
      if (btn.getAttribute('aria-expanded') !== 'true') return;
      if (e.key === 'Escape') { menu(false); btn.focus(); }
      if (e.key === 'Tab') {                                   // the open sheet keeps the focus: button, then its links
        var stops = [].slice.call(nav.querySelectorAll('a')), at = stops.indexOf(doc.activeElement);
        if (!e.shiftKey && doc.activeElement === btn) { e.preventDefault(); stops[0].focus(); }
        else if (!e.shiftKey && at === stops.length - 1) { e.preventDefault(); btn.focus(); }
        else if (e.shiftKey && at === 0) { e.preventDefault(); btn.focus(); }
        else if (e.shiftKey && doc.activeElement === btn) { e.preventDefault(); stops[stops.length - 1].focus(); }
      }
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) menu(false); });
    window.matchMedia('(min-width: 1240px)').addEventListener('change', function () { menu(false); });
  }

  /* ---- services: on the wide chart one station is always open ---- */
  var wide = window.matchMedia('(min-width: 900px)');
  doc.querySelectorAll('.stations summary').forEach(function (s) {
    s.addEventListener('click', function (e) { if (wide.matches && s.parentNode.open) e.preventDefault(); });
  });

  /* ---- before and after ---- */
  doc.querySelectorAll('.ba').forEach(function (ba) {
    var pairs = ba.getAttribute('data-pairs').split(','), i = 0, turn = 0;
    var before = ba.querySelector('.ba-before'), after = ba.querySelector('.ba-after'), count = ba.querySelector('.ba-count');
    var states = ba.querySelectorAll('small'), covers = ['ba04', 'ba05', 'ba08'];     // new covers, not blockages
    function load(src) { var im = new Image(); im.src = src; return im.decode ? im.decode().catch(function () {}) : Promise.resolve(); }
    function show(n) {
      i = (n + pairs.length) % pairs.length;
      var b = img + pairs[i] + '-before.webp', a = img + pairs[i] + '-after.webp', mine = ++turn;
      count.textContent = 'Job ' + (i + 1) + ' of ' + pairs.length;
      Promise.all([load(b), load(a)]).then(function () { if (mine === turn) { before.src = b; after.src = a; states.forEach(function (s) { s.hidden = covers.indexOf(pairs[i]) >= 0; }); } });   // both photos change together
    }
    ba.querySelector('.ba-prev').addEventListener('click', function () { show(i - 1); });
    ba.querySelector('.ba-next').addEventListener('click', function () { show(i + 1); });
    ba.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') show(i - 1); else if (e.key === 'ArrowRight') show(i + 1); else return;
      e.preventDefault();
    });
    var x0 = null, y0 = 0;
    ba.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; y0 = e.touches[0].clientY; }, { passive: true });
    ba.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
      if (Math.abs(dx) > 44 && Math.abs(dx) > 1.5 * Math.abs(dy)) show(i + (dx < 0 ? 1 : -1));
      x0 = null;
    });
  });

  /* ---- gallery ---- */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) {
    doc.querySelectorAll('.gallery .shot').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = b.querySelector('img'), big = box.querySelector('img');
        big.src = im.currentSrc || im.src; big.alt = im.alt;
        box.querySelector('p').textContent = im.alt;
        box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }

  /* ---- the live chart ----
     v(x, y) is a height field; its whole-number contours are the isobars. `y / gap` alone gives even, parallel lines.
     The blockage is a steep hill on top of it, so its contours close up and crowd. Clearing the air flattens the hill. */
  var hero = doc.querySelector('[data-hero]');
  if (!hero) return;
  var cv = hero.querySelector('canvas'), g = cv.getContext('2d');
  if (!g) return;
  var knot = hero.querySelector('.knot'), word = hero.querySelector('[data-state]'), hint = hero.querySelector('[data-hint]');
  hero.classList.add('live');

  var W, H, dpr, cell, nx, ny, small, kx, ky, S, gap;
  var F, PX, PY, A, B, touched = [], bucket = [];
  var raw = calm.matches ? 0 : .7, clear = 0, held = false, latch = 0, t = 0;
  var ptr = { x: 0, y: 0, tx: 0, ty: 0, a: 0, on: false };

  function size() {
    W = hero.clientWidth; H = hero.clientHeight; small = W < 900;
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
    cell = small ? 12 : Math.max(13, W / 112);
    nx = Math.ceil(W / cell) + 3; ny = Math.ceil(H / cell) + 3;
    F = new Float32Array(nx * ny); PX = new Float32Array(2 * nx * ny); PY = new Float32Array(2 * nx * ny);
    A = new Int32Array(2 * nx * ny).fill(-1); B = new Int32Array(2 * nx * ny).fill(-1);
    kx = knot.offsetLeft; ky = knot.offsetTop;                 // the marker's centre: CSS decides where the knot is
    S = small ? Math.min(.92, Math.max(.62, W / 860)) : Math.min(1.12, Math.max(.8, W / 1440)); gap = small ? 44 * S + 3 : 46 * S;
  }

  function field() {
    var on = 1 - clear, i, j, k = 0, wob = .45 + .55 * on;
    var s1 = 1 / (2 * 98 * 98 * S * S), hill = 17.5 * on, s2 = 1 / (2 * 130 * 130 * S * S), s3 = 1 / (2 * 160 * 160 * S * S), sp = 1 / (2 * 62 * 62 * (small ? .7 : 1));
    var push = ptr.a * (3.4 * on + 1.7 * clear);
    var lx = kx + 270 * S + 26 * Math.sin(t * .21), ly = ky + 215 * S, hx = kx - 330 * S, hy = ky + 300 * S + 24 * Math.sin(t * .17);
    for (j = 0; j < ny; j++) {
      var y = (j - 1) * cell, w1 = 13 * S * Math.sin(y / (46 * S) + t * .5);
      for (i = 0; i < nx; i++) {
        var x = (i - 1) * cell;
        var v = y / gap + wob * (.85 * Math.sin(x / (225 * S) + .6 + t * .16) + .42 * Math.sin(x / (125 * S) - y / (165 * S) - t * .13));
        if (on > .002) {
          var dx = x - kx + w1, dy = (y - ky) * 1.14 + 12 * S * Math.sin(x / (52 * S) - t * .4);
          v += hill * Math.exp(-(dx * dx + dy * dy) * s1);
          dx = x - lx; dy = y - ly; v -= 5.2 * on * Math.exp(-(dx * dx + dy * dy) * s2);
          dx = x - hx; dy = y - hy; v += 3.6 * on * Math.exp(-(dx * dx + dy * dy) * s3);
        }
        if (push > .01) { var px = x - ptr.x, py = y - ptr.y; v += push * Math.exp(-(px * px + py * py) * sp); }
        F[k++] = v;
      }
    }
  }

  function link(a, b) {
    if (A[a] < 0) { A[a] = b; touched.push(a); } else B[a] = b;
    if (A[b] < 0) { A[b] = a; touched.push(b); } else B[b] = a;
  }
  function cut(o, i, j, lv) {                                  // crossing point on a grid edge; o = 0 across, 1 down
    var n = j * nx + i, id = 2 * n + o, v0 = F[n], v1 = F[o ? n + nx : n + 1], f = (lv - v0) / (v1 - v0);
    PX[id] = (i - 1 + (o ? 0 : f)) * cell; PY[id] = (j - 1 + (o ? f : 0)) * cell;
    return id;
  }
  function trace(p, start) {                                   // walk one contour and add it as a smooth curve
    var prev = -1, cur = start, xs = [], ys = [], next, closed = false;
    for (;;) {
      xs.push(PX[cur]); ys.push(PY[cur]);
      next = A[cur] >= 0 && A[cur] !== prev ? A[cur] : (B[cur] !== prev ? B[cur] : -1);
      A[cur] = -2; prev = cur;                                 // visited
      if (next === start) { closed = true; break; }
      if (next < 0 || A[next] === -2) break;
      cur = next;
    }
    var n = xs.length, i;
    if (n < 3) return null;
    var ox = xs[0], oy = ys[0], fx = ox, fy = oy;              // one light smoothing pass takes the grid out of the line
    for (i = closed ? 0 : 1; i < (closed ? n : n - 1); i++) {
      var pv = i ? ox : xs[n - 1], pw = i ? oy : ys[n - 1], nx1 = i === n - 1 ? fx : xs[i + 1], ny1 = i === n - 1 ? fy : ys[i + 1];
      ox = xs[i]; oy = ys[i]; xs[i] = (pv + 2 * ox + nx1) / 4; ys[i] = (pw + 2 * oy + ny1) / 4;
    }
    if (closed) {
      if (n < 6) return null;
      p.moveTo((xs[n - 1] + xs[0]) / 2, (ys[n - 1] + ys[0]) / 2);
      for (i = 0; i < n; i++) { var m = (i + 1) % n; p.quadraticCurveTo(xs[i], ys[i], (xs[i] + xs[m]) / 2, (ys[i] + ys[m]) / 2); }
      p.closePath();
    } else {
      p.moveTo(xs[0], ys[0]);
      for (i = 1; i < n - 1; i++) p.quadraticCurveTo(xs[i], ys[i], i === n - 2 ? xs[n - 1] : (xs[i] + xs[i + 1]) / 2, i === n - 2 ? ys[n - 1] : (ys[i] + ys[i + 1]) / 2);
    }
    return closed ? [xs[0], ys[0]] : null;
  }

  var INK = [15, 47, 58], WARM = [228, 87, 46], COLD = [42, 125, 225];
  function mix(a, b, f, o) { return 'rgba(' + a.map(function (v, i) { return Math.round(v + (b[i] - v) * f); }).join(',') + ',' + (o === undefined ? 1 : o) + ')'; }

  function draw() {
    field();
    g.setTransform(dpr, 0, 0, dpr, 0, 0);
    g.clearRect(0, 0, W, H);
    var i, j, lv, lo = Infinity, hi = -Infinity;
    for (j = 0; j < ny - 1; j++) for (i = 0; i < nx - 1; i++) {
      var n = j * nx + i, a = F[n], b = F[n + 1], c = F[n + nx + 1], d = F[n + nx];
      var l0 = Math.ceil(Math.min(a, b, c, d)), l1 = Math.floor(Math.max(a, b, c, d));
      if (l0 < lo) lo = l0; if (l1 > hi) hi = l1;
      for (lv = l0; lv <= l1; lv++) (bucket[lv + 40] = bucket[lv + 40] || []).push(n);
    }
    var tint = g.createRadialGradient(kx, ky, 0, kx, ky, 330 * S);
    var near = mix(WARM, COLD, clear), far = mix(INK, COLD, clear * .9);
    tint.addColorStop(0, near); tint.addColorStop(.52, near); tint.addColorStop(1, far);
    var flow = [];
    g.lineCap = 'round'; g.lineJoin = 'round';
    for (lv = lo; lv <= hi; lv++) {
      var cells = bucket[lv + 40]; if (!cells || !cells.length) continue;
      touched.length = 0;
      for (var q = 0; q < cells.length; q++) {
        n = cells[q]; i = n % nx; j = (n - i) / nx;
        a = F[n] >= lv; b = F[n + 1] >= lv; c = F[n + nx + 1] >= lv; d = F[n + nx] >= lv;
        var k = a | b << 1 | c << 2 | d << 3;
        if (k === 0 || k === 15) continue;
        var T = a !== b ? cut(0, i, j, lv) : -1, R = b !== c ? cut(1, i + 1, j, lv) : -1, Bo = c !== d ? cut(0, i, j + 1, lv) : -1, L = a !== d ? cut(1, i, j, lv) : -1;
        if (k === 5 || k === 10) {
          var up = (F[n] + F[n + 1] + F[n + nx + 1] + F[n + nx]) / 4 >= lv;
          if (up === (k === 5)) { link(L, Bo); link(T, R); } else { link(L, T); link(R, Bo); }
        } else {
          var e = [T, R, Bo, L].filter(function (v) { return v >= 0; });
          link(e[0], e[1]);
        }
      }
      cells.length = 0;
      var open = new Path2D(), loops = new Path2D(), hot = false, id;
      for (q = 0; q < touched.length; q++) { id = touched[q]; if (A[id] >= 0 && B[id] < 0) trace(open, id); }
      for (q = 0; q < touched.length; q++) { id = touched[q]; if (A[id] >= 0) { var at = trace(loops, id); if (at && Math.hypot(at[0] - kx, at[1] - ky) < 260 * S) hot = true; } }
      for (q = 0; q < touched.length; q++) { A[touched[q]] = -1; B[touched[q]] = -1; }
      if (hot && clear < .98) { g.fillStyle = mix(WARM, COLD, clear, .046 * (1 - clear)); g.fill(loops); }
      g.strokeStyle = tint;
      g.lineWidth = lv % 5 === 0 ? 2.1 - .8 * clear : 1.05 + .25 * clear;
      g.stroke(open); g.stroke(loops);
      flow.push(open);
    }
    if (clear > .35) {                                         // air on the move: short pulses run along the open lines
      g.strokeStyle = mix(COLD, COLD, 0, Math.min(1, (clear - .35) * 1.7));
      g.lineWidth = small ? 3 : 3.6;
      g.setLineDash([small ? 26 : 46, small ? 190 : 330]);
      flow.forEach(function (p, n) { g.lineDashOffset = -t * (small ? 90 : 150) - n * 131; g.stroke(p); });
      g.setLineDash([]);
    }
  }

  var isClear = null, isHeld = null;
  function label() {
    var on = clear > .6;
    knot.style.setProperty('--c', clear.toFixed(3));
    if (on === isClear && held === isHeld) return;
    isClear = on; isHeld = held;
    hero.classList.toggle('clear', on);
    word.textContent = on ? 'Clear' : 'Restricted';
    hint.textContent = calm.matches ? (on ? 'Press to restrict' : 'Press to clear') : held ? (on ? 'Let go to restrict' : 'Keep holding') : on ? 'Air moves freely' : small ? 'Tap or hold to clear' : 'Press and hold to clear';
  }
  function ease(v) { return v * v * (3 - 2 * v); }

  /* the loop: about 30 frames a second, 22 on phones, only while the chart is on screen */
  var seen = true, last = 0, id = 0;
  function frame(now) {
    id = requestAnimationFrame(frame);
    var dt = now - last;
    if (dt < (small ? 44 : 31)) return;
    last = now; dt = Math.min(dt, 90) / 1000;
    t += dt * (1 + clear);
    var want = held || now < latch;
    raw = Math.max(0, Math.min(1, raw + (want ? dt / 1.05 : -dt / (raw > .69 && !latch ? 1.8 : 3)))); clear = ease(raw);
    var f = 1 - Math.pow(.001, dt);
    ptr.x += (ptr.tx - ptr.x) * f; ptr.y += (ptr.ty - ptr.y) * f; ptr.a += ((ptr.on ? 1 : 0) - ptr.a) * f * .7;
    draw(); label();
  }
  function run() {
    cancelAnimationFrame(id); id = 0;
    if (calm.matches) { draw(); label(); return; }
    if (seen && !doc.hidden) { last = performance.now(); id = requestAnimationFrame(frame); }
  }

  var down = 0;
  function press() {
    if (calm.matches) { clear = raw = raw ? 0 : 1; draw(); label(); return; }
    held = true; down = performance.now();
  }
  function release() {
    if (!held) return;
    held = false;
    var now = performance.now();
    latch = now + (now - down < 450 ? 4200 : 500);             // a tap clears the air for a few seconds
  }
  function move(e) {
    var r = cv.getBoundingClientRect(); ptr.tx = e.clientX - r.left; ptr.ty = e.clientY - r.top;
    if (!ptr.on && ptr.a < .05) { ptr.x = ptr.tx; ptr.y = ptr.ty; }
    ptr.on = true;
  }
  hero.addEventListener('pointermove', function (e) { if (!calm.matches) move(e); });
  hero.addEventListener('pointerleave', function () { ptr.on = false; });
  [cv, knot].forEach(function (el) {
    el.addEventListener('pointerdown', function (e) { if (e.button) return; if (!calm.matches) move(e); press(); });
    el.addEventListener('contextmenu', function (e) { e.preventDefault(); });
  });
  window.addEventListener('pointerup', function (e) { release(); if (e.pointerType !== 'mouse') ptr.on = false; });
  window.addEventListener('pointercancel', function () { held = false; ptr.on = false; });
  window.addEventListener('blur', release);
  knot.addEventListener('keydown', function (e) { if ((e.key === ' ' || e.key === 'Enter')) { e.preventDefault(); if (!e.repeat) press(); } });
  knot.addEventListener('keyup', function (e) { if (e.key === ' ' || e.key === 'Enter') { e.preventDefault(); release(); } });
  knot.addEventListener('blur', release);
  knot.addEventListener('click', function (e) { if (e.detail === 0) { press(); release(); } });     // assistive technology

  new IntersectionObserver(function (es) { seen = es[es.length - 1].isIntersecting; run(); }).observe(hero);
  doc.addEventListener('visibilitychange', run);
  calm.addEventListener('change', run);
  new ResizeObserver(function () { size(); draw(); label(); }).observe(hero);
  size(); clear = ease(raw); draw(); label();
})();
