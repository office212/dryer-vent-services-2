/* LINT: behaviour. Everything on the page stays readable when this file does not run.
   1 shell (menu, header)   2 lint (the signature)   3 airflow indicator   4 before/after   5 scroll moments   6 gallery */
(function () {
  'use strict';
  var doc = document, win = window, root = doc.documentElement;
  var reduce = !!(win.matchMedia && win.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var imgBase = doc.body.getAttribute('data-img') || '../img/';
  root.classList.add('js');

  /* ------------------------------------------------------------ 1 shell */
  var header = doc.querySelector('.site-header');
  var menuBtn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  var wide = win.matchMedia('(min-width: 1040px)');

  function setMenu(open, silent) {
    if (!menuBtn || !nav) return;
    root.classList.toggle('menu-open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
    var word = menuBtn.querySelector('.menu-word');
    if (word) word.textContent = open ? 'Close' : 'Menu';
    if (open) { var first = nav.querySelector('a'); if (first && !silent) first.focus({ preventScroll: true }); }
    else if (!silent) menuBtn.focus({ preventScroll: true });
  }
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () { setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'); });
    doc.addEventListener('keydown', function (e) {
      if (!root.classList.contains('menu-open')) return;
      if (e.key === 'Escape') { setMenu(false); return; }
      if (e.key !== 'Tab') return;                       // keep the focus inside the open sheet
      var f = [menuBtn].concat([].slice.call(nav.querySelectorAll('a[href]')));
      var i = f.indexOf(doc.activeElement);
      if (e.shiftKey && i <= 0) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && i === f.length - 1) { e.preventDefault(); f[0].focus(); }
    });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false, true); });
    var onWide = function () { if (wide.matches) setMenu(false, true); };
    if (wide.addEventListener) wide.addEventListener('change', onWide); else if (wide.addListener) wide.addListener(onWide);
  }
  var scrolled = false;
  function onScroll() { var s = win.scrollY > 6; if (s !== scrolled) { scrolled = s; root.classList.toggle('scrolled', s); } }
  win.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  /* ------------------------------------------------------------ 2 lint
     A field of fibres drawn on a 2D canvas over a host element. The pointer (or a finger, or a gust) is a jet of air.
     Sprites are drawn once into one atlas; every frame is a list of drawImage calls from that atlas. */
  function rng(seed) {
    return function () { seed = seed + 0x6D2B79F5 | 0; var t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  }
  var TONES = ['#a8a096', '#7d766d', '#c6beb0', '#8f8a82', '#b7ab98', '#d8d1c4', '#9c948a', '#9aa3a4', '#bdb5a8', '#6f7b79'];
  var FELT = [[206, 200, 190], [190, 183, 172], [173, 166, 155], [160, 153, 144]];
  var atlasCache = null;

  function buildAtlas(dpr) {
    if (atlasCache && atlasCache.dpr === dpr) return atlasCache;
    var R = rng(20), cv = doc.createElement('canvas'), AW = 640, AH = 816;
    cv.width = Math.ceil(AW * dpr); cv.height = Math.ceil(AH * dpr);
    var c = cv.getContext('2d');
    c.scale(dpr, dpr); c.lineCap = 'round'; c.lineJoin = 'round';
    var cells = [[], [], [], []];                       // 0 tuft, 1 fibre, 2 thread, 3 speck
    var pick = function (light) { var i = Math.floor(R() * TONES.length); if (light && R() < .6) i = [2, 5, 8, 0, 4][Math.floor(R() * 5)]; return TONES[i]; };

    function hair(cx, cy, len, lw, col, alpha, ang, curl) {
      var ca = Math.cos(ang), sa = Math.sin(ang), h = len / 2;
      var b1 = (R() - .5) * len * curl * 2, b2 = R() < .3 ? -b1 * .8 : b1 * .5;
      var x0 = cx - ca * h, y0 = cy - sa * h, x1 = cx + ca * h, y1 = cy + sa * h;
      c.strokeStyle = col;
      c.beginPath(); c.moveTo(x0, y0);
      c.bezierCurveTo(cx - ca * h * .34 - sa * b1, cy - sa * h * .34 + ca * b1, cx + ca * h * .34 - sa * b2, cy + sa * h * .34 + ca * b2, x1, y1);
      if (lw > .5) { c.globalAlpha = alpha * .1; c.lineWidth = lw + 2; c.stroke(); }
      c.globalAlpha = alpha; c.lineWidth = lw; c.stroke();
    }

    var i, k, x, y, g, rad;
    // fibres: 32 cells of 40px. Most are short and nearly straight; one in four is longer.
    for (i = 0; i < 32; i++) {
      x = (i % 16) * 40; y = Math.floor(i / 16) * 40;
      var lng = i % 4 === 0;
      hair(x + 20, y + 20, lng ? 15 + R() * 14 : 5 + R() * 9, .5 + R() * .45, pick(), .5 + R() * .4, (R() - .5) * .7, lng ? .3 : .22);
      if (R() < .35) hair(x + 20 + (R() - .5) * 7, y + 20 + (R() - .5) * 7, 4 + R() * 7, .45 + R() * .3, pick(), .4 + R() * .3, R() * 6.28, .25);
      cells[1].push([x, y, 40, 40]);
    }
    // specks: 10 cells of 12px
    for (i = 0; i < 10; i++) {
      x = i * 12; y = 80;
      c.globalAlpha = .45 + R() * .35; c.fillStyle = pick();
      c.beginPath(); c.ellipse(x + 6, y + 6, .7 + R() * 1, .5 + R() * .7, R() * 3, 0, 6.2832); c.fill();
      if (R() < .5) hair(x + 6, y + 6, 3 + R() * 4, .5, pick(), .5, R() * 6.28, .2);
      cells[3].push([x, y, 12, 12]);
    }
    // loose threads: 8 cells of 120px, one long easy curve each
    for (i = 0; i < 8; i++) {
      x = (i % 4) * 120; y = 96 + Math.floor(i / 4) * 120;
      hair(x + 60, y + 60, 46 + R() * 52, .7 + R() * .35, [TONES[2], TONES[5], TONES[0], TONES[7], TONES[8]][i % 5], .6 + R() * .3, R() * 6.2832, .2 + R() * .22);
      cells[2].push([x, y, 120, 120]);
    }
    // tufts: 12 cells of 160px. Soft felt first (a few overlapping patches, never a clean circle), then a nap of very fine hairs.
    for (i = 0; i < 12; i++) {
      x = (i % 4) * 160; y = 336 + Math.floor(i / 4) * 160;
      var cx = x + 80, cy = y + 80, tone = FELT[i % 4], th = R() * 3.1416, ax = Math.cos(th), ay = Math.sin(th);
      c.globalAlpha = 1;
      g = c.createRadialGradient(cx + 4, cy + 8, 6, cx + 4, cy + 8, 56); g.addColorStop(0, 'rgba(64,54,38,.16)'); g.addColorStop(1, 'rgba(64,54,38,0)');
      c.fillStyle = g; c.fillRect(x, y, 160, 160);
      for (k = 0; k < 9; k++) {
        var u = (R() - .5) * 2, v = (R() - .5) * 2, ox = cx + ax * u * 26 - ay * v * 13, oy = cy + ay * u * 26 + ax * v * 13; rad = 19 + R() * 15;
        var t2 = FELT[(i + (k % 2)) % 4], a0 = (.3 + R() * .18).toFixed(2);
        g = c.createRadialGradient(ox, oy, 1, ox, oy, rad);
        g.addColorStop(0, 'rgba(' + t2.join(',') + ',' + a0 + ')'); g.addColorStop(.55, 'rgba(' + t2.join(',') + ',' + (a0 * .72).toFixed(2) + ')'); g.addColorStop(1, 'rgba(' + t2.join(',') + ',0)');
        c.fillStyle = g; c.fillRect(ox - rad, oy - rad, rad * 2, rad * 2);
      }
      g = c.createRadialGradient(cx - 9, cy - 11, 1, cx - 9, cy - 11, 26); g.addColorStop(0, 'rgba(236,231,222,.12)'); g.addColorStop(1, 'rgba(236,231,222,0)');
      c.fillStyle = g; c.fillRect(cx - 40, cy - 40, 80, 80);
      for (k = 0; k < 400; k++) {
        var pr = 50 * Math.pow(R(), .6), pa = R() * 6.2832, e = pr > 30 ? .5 : .28;
        hair(cx + (Math.cos(pa) * ax * 1.25 - Math.sin(pa) * ay * .8) * pr, cy + (Math.cos(pa) * ay * 1.25 + Math.sin(pa) * ax * .8) * pr, 5 + R() * 12, .4 + R() * .35, pick(k % 3 > 0), .22 + R() * .42, R() * 6.2832, e);
      }
      for (k = 0; k < 10; k++) { var wa = R() * 6.2832, wr = 36 + R() * 16; hair(cx + Math.cos(wa) * wr, cy + Math.sin(wa) * wr, 9 + R() * 12, .45 + R() * .25, pick(true), .22 + R() * .2, R() * 6.2832, .3); }
      cells[0].push([x, y, 160, 160]);
    }
    c.globalAlpha = 1;
    return (atlasCache = { cv: cv, dpr: dpr, cells: cells });
  }

  function Lint(host, mode) {
    var hero = mode === 'hero';
    var small = win.innerWidth < 800;
    var dpr = Math.min(win.devicePixelRatio || 1, small ? 1.5 : 2);
    var cv = doc.createElement('canvas'), ctx = cv.getContext && cv.getContext('2d');
    if (!ctx) return null;
    cv.className = 'lint-canvas'; cv.setAttribute('aria-hidden', 'true');
    host.appendChild(cv);

    var atlas = null, W = 0, H = 0, bleed = 0, seededW = 0;
    var dense = [], light = [], none = [];
    var N = 0, X, Y, VX, VY, ROT, VR, SC, AR, AL, FA, T, LIFE, WT, PH, HX, HY, OX, OY, DL, DUR, ST, KIND, CELL;
    var total = 0, lifted = 0, flying = 0, settling = 0, resting = 0;
    var state = 'clear', calm = reduce, visible = false, running = false, raf = 0, last = 0;
    var jet = { x: 0, y: 0,  vx: 0, vy: 0, p: 0, at: 0 };
    var slow = 0;
    var gust = null, sweep = null, idle = 0, lastTouch = 0, gustCount = 0, done = null;
    var RADIUS = small ? 92 : 132, BASE = hero ? .012 : .5, FAR = hero ? .1 : 0, HALO = small ? 44 : 64;
    var api = { onstate: null };

    function rects(sel) {
      var b = cv.getBoundingClientRect(), out = [];
      [].forEach.call(host.querySelectorAll(sel), function (el) { var r = el.getBoundingClientRect(); if (r.width && r.height) out.push({ l: r.left - b.left, t: r.top - b.top, r: r.right - b.left, b: r.bottom - b.top }); });
      return out;
    }
    function measure() {
      bleed = hero && header ? header.offsetHeight : 0;
      W = host.clientWidth; H = host.offsetHeight + bleed;
      var d = Math.min(dpr, Math.sqrt(6.2e6 / Math.max(1, W * H)));
      cv.style.top = -bleed + 'px'; cv.style.height = H + 'px';
      cv.width = Math.round(W * d); cv.height = Math.round(H * d); cv._d = d;
      atlas = buildAtlas(dpr);
      dense = rects('[data-lint-dense]');
      light = rects('[data-lint-light] h1 .l, [data-lint-light] .lead, [data-lint-light] .actions > *, [data-lint-light] .airflow, [data-lint-light] .tag');
      if (!host.querySelector('[data-lint-light] h1 .l')) light = light.concat(rects('[data-lint-light] h1'));
      none = [];
      if (hero && header) [].forEach.call(header.querySelectorAll('[data-lint-none]'), function (el) { var b = cv.getBoundingClientRect(), r = el.getBoundingClientRect(); none.push({ l: r.left - b.left, t: r.top - b.top, r: r.right - b.left, b: r.bottom - b.top }); });
    }
    function density(x, y) {
      var i, r, dx, dy, d, dist = 1e5, v;
      for (i = 0; i < none.length; i++) { r = none[i]; if (x > r.l - 14 && x < r.r + 14 && y > r.t - 10 && y < r.b + 10) return 0; }
      for (i = 0; i < dense.length; i++) {
        r = dense[i]; dx = Math.max(r.l - x, 0, x - r.r); dy = Math.max(r.t - y, 0, y - r.b);
        v = Math.sqrt(dx * dx + dy * dy); if (v < dist) dist = v;
      }
      d = BASE + FAR * Math.exp(-dist / 420) + (1 - BASE - FAR) * Math.exp(-dist / HALO);
      for (i = 0; i < light.length; i++) { r = light[i]; if (x > r.l - 6 && x < r.r + 6 && y > r.t - 4 && y < r.b + 4) { d *= hero ? .3 : .55; break; } }
      v = Math.min(x, W - x, H - y); if (v < 26) d *= Math.max(0, v / 26);
      if (y < bleed) d *= .5;
      return d;
    }
    function nearText(x, y, pad) {
      for (var i = 0; i < light.length; i++) { var r = light[i]; if (x > r.l - pad && x < r.r + pad && y > r.t - pad && y < r.b + pad) return true; }
      return false;
    }
    function alloc(n) {
      var F = function () { return new Float32Array(n); };
      X = F(); Y = F(); VX = F(); VY = F(); ROT = F(); VR = F(); SC = F(); AR = F(); AL = F(); FA = F(); T = F(); LIFE = F(); WT = F(); PH = F();
      HX = F(); HY = F(); OX = F(); OY = F(); DL = F(); DUR = F();
      ST = new Uint8Array(n); KIND = new Uint8Array(n); CELL = new Uint8Array(n);
    }
    // st: 0 resting, 1 flying, 2 gone, 3 settling
    function seed(animate) {
      measure(); seededW = W;
      var area = Math.max(.45, Math.min(1.3, (W * H) / (1440 * 900)));
      var c = hero ? (small ? [84, 1120, 16, 110] : [Math.round(190 * area), Math.round(3100 * area), Math.round(34 * area), Math.round(300 * area)]) : [0, small ? 150 : 250, small ? 6 : 12, small ? 30 : 50];
      if (hero && !dense.length) c[0] = 0;
      N = c[0] + c[1] + c[2] + c[3]; alloc(N);
      total = lifted = flying = settling = resting = 0;
      var i = 0, kind, j, x, y, tries, ok;
      for (kind = 0; kind < 4; kind++) {
        var want = c[kind], cells = atlas.cells[kind];
        for (j = 0; j < want; j++, i++) {
          tries = 0; ok = false;
          do {
            x = Math.random() * W; y = Math.random() * H; tries++;
            var d = density(x, y);
            if (kind === 0) ok = d > .74 && y > bleed + 48 && Math.random() < d * d && !nearText(x, y, 60);
            else if (kind === 2) ok = Math.random() < d * 1.2 && !nearText(x, y, 30);
            else ok = Math.random() < d;
          } while (!ok && tries < 60);
          KIND[i] = kind; CELL[i] = Math.floor(Math.random() * cells.length);
          HX[i] = x; HY[i] = y; X[i] = x; Y[i] = y;
          ROT[i] = Math.random() * 6.2832; VR[i] = 0; PH[i] = Math.random() * 6.2832;
          SC[i] = kind === 0 ? .7 + Math.random() * .85 : kind === 2 ? .7 + Math.random() * .5 : .75 + Math.random() * .6;
          AR[i] = kind === 0 ? .6 + Math.random() * .4 : 1;
          AL[i] = kind === 0 ? .78 + Math.random() * .22 : .7 + Math.random() * .3;
          WT[i] = ok ? [7, 1, 2, .3][kind] * (kind === 0 ? SC[i] * SC[i] : 1) : 0;
          if (!ok) { ST[i] = 2; FA[i] = 0; continue; }
          total += WT[i];
          if (animate && !calm) {
            ST[i] = 3; settling++; FA[i] = 0; T[i] = 0;
            OX[i] = (Math.random() - .5) * 60; OY[i] = -(40 + Math.random() * 130);
            DL[i] = (kind === 0 ? 0 : 90) + Math.random() * 380 + (y / H) * 160; DUR[i] = 520 + Math.random() * 520;
          } else { ST[i] = 0; resting++; FA[i] = 1; }
        }
      }
      gustCount = 0; sweep = null; gust = null; jet.p = 0;
      setState(total > 0 ? 'blocked' : 'clear');
    }
    function setState(s) {
      if (s === state) return;
      state = s;
      if (api.onstate) api.onstate(s);
    }
    function fly(i, dx, dy, imp) {
      if (ST[i] === 0) resting--; else if (ST[i] === 3) settling--; else return;
      ST[i] = 1; flying++; lifted += WT[i]; T[i] = 0;
      if (calm) { VX[i] = VY[i] = VR[i] = 0; LIFE[i] = 200 + Math.random() * 120; return; }
      var m = KIND[i] === 0 ? .62 + .2 / SC[i] : 1;
      VX[i] = dx * imp * m + (Math.random() - .5) * 1.6; VY[i] = dy * imp * m + (Math.random() - .5) * 1.6;
      VR[i] = (Math.random() - .5) * (KIND[i] === 0 ? .09 : .42);
      LIFE[i] = (KIND[i] === 0 ? 900 : 620) + Math.random() * 800;
    }
    // the jet covers the whole stretch from (ax, ay), where it just was, to (jx, jy): fast strokes leave no gaps
    function blow(jx, jy, mvx, mvy, power, radius, ax, ay) {
      if (ax === undefined) { ax = jx; ay = jy; }
      var sx = jx - ax, sy = jy - ay, sl = sx * sx + sy * sy, q;
      var R2 = radius * radius, sp = Math.sqrt(mvx * mvx + mvy * mvy), ux = sp > .4 ? mvx / sp : 0, uy = sp > .4 ? mvy / sp : 0, i, dx, dy, d2, d, f, nx, ny, ex, ey, el;
      for (i = 0; i < N; i++) {
        if (ST[i] !== 0 && ST[i] !== 3) continue;
        q = sl > 1 ? Math.max(0, Math.min(1, ((X[i] - ax) * sx + (Y[i] - ay) * sy) / sl)) : 1;
        dx = X[i] - ax - sx * q; dy = Y[i] - ay - sy * q; d2 = dx * dx + dy * dy;
        if (d2 > R2) continue;
        d = Math.sqrt(d2) + .001; f = 1 - d / radius; f = f * f * power;
        if (ST[i] === 3 && FA[i] < .12) { if (f > .055) { ST[i] = 2; settling--; lifted += WT[i]; } continue; }   // not landed yet: it never does
        nx = dx / d; ny = dy / d;
        ex = nx * .7 + ux * 1.05; ey = ny * .7 + uy * 1.05 - .22; el = Math.sqrt(ex * ex + ey * ey) + .001; ex /= el; ey /= el;
        if (f > (KIND[i] === 0 ? .1 : .055)) fly(i, ex, ey, 5 + f * 13 + Math.random() * 6);
        else if (!calm && ST[i] === 0) { X[i] += ex * f * 26; Y[i] += ey * f * 26; ROT[i] += (Math.random() - .5) * f * 3; }
      }
    }
    function step(dt) {
      var k = dt / 16.667, i, u, e, now = Date.now();
      if (jet.p > .02) { blow(jet.x, jet.y, jet.vx, jet.vy, jet.p, RADIUS * (.75 + .45 * jet.p)); jet.p *= Math.pow(.86, k); if (now - jet.at > 120) { jet.vx *= .6; jet.vy *= .6; } } else jet.p = 0;
      if (gust) {
        gust.t += dt; u = Math.min(1, gust.t / gust.dur); e = u * u * (3 - 2 * u);
        var gx = gust.x0 + (gust.x1 - gust.x0) * e, gy = gust.y0 + (gust.y1 - gust.y0) * e + Math.sin(u * 7 + gust.ph) * gust.wob;
        blow(gx, gy, (gx - gust.px) || 6, gy - gust.py, gust.power, gust.r); gust.px = gx; gust.py = gy;
        if (u >= 1) gust = null;
      }
      if (sweep) {
        sweep.t += dt; var front = -140 + (W + 280) * Math.min(1, sweep.t / sweep.dur);
        for (i = 0; i < N; i++) if ((ST[i] === 0 || ST[i] === 3) && X[i] < front) fly(i, .93, -.3 - Math.random() * .25, 9 + Math.random() * 12);
        if (sweep.t >= sweep.dur) sweep = null;
      }
      var dragF = Math.pow(.955, k), dragT = Math.pow(.935, k);
      for (i = 0; i < N; i++) {
        if (ST[i] === 1) {
          T[i] += dt; u = T[i] / LIFE[i];
          if (u >= 1 || X[i] < -90 || X[i] > W + 90 || Y[i] < -90 || Y[i] > H + 90) { ST[i] = 2; FA[i] = 0; flying--; continue; }
          if (KIND[i] === 0) { VX[i] *= dragT; VY[i] *= dragT; } else { VX[i] *= dragF; VY[i] *= dragF; }
          VY[i] -= .028 * k; VX[i] += Math.sin(T[i] * .0052 + PH[i]) * .07 * k; VY[i] += Math.cos(T[i] * .0044 + PH[i]) * .05 * k;
          X[i] += VX[i] * k; Y[i] += VY[i] * k; ROT[i] += VR[i] * k;
          FA[i] = u < .3 ? 1 : 1 - (u - .3) / .7; FA[i] *= FA[i];
        } else if (ST[i] === 3) {
          T[i] += dt; u = (T[i] - DL[i]) / DUR[i];
          if (u <= 0) { FA[i] = 0; continue; }
          if (u >= 1) { ST[i] = 0; settling--; resting++; X[i] = HX[i]; Y[i] = HY[i]; FA[i] = 1; continue; }
          e = 1 - Math.pow(1 - u, 3);
          X[i] = HX[i] + OX[i] * (1 - e) + Math.sin(u * 5 + PH[i]) * 7 * (1 - u); Y[i] = HY[i] + OY[i] * (1 - e);
          FA[i] = Math.min(1, u * 2.2);
        }
      }
      if (total > 0) {
        var p = lifted / total;
        if (resting + settling === 0) { if (flying === 0) finish(); else if (!sweep) setState('clear'); }
        else if (!sweep && settling === 0 && p >= .6) { sweep = { t: 0, dur: calm ? 1 : 640 }; }
        else if (p >= .16 && state === 'blocked') setState('flowing');
      }
    }
    function finish() {
      total = 0; setState('clear'); clearTimeout(idle);
      if (done) { var d = done; done = null; d(); }
    }
    function draw() {
      var d = cv._d, a = atlas.cv, q = atlas.dpr, cells = atlas.cells, i, cs, sn, s, cl, al;
      ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, cv.width, cv.height);
      for (i = 0; i < N; i++) {
        if (ST[i] === 2) continue; al = AL[i] * FA[i]; if (al < .012) continue;
        s = SC[i] * d; cs = Math.cos(ROT[i]) * s; sn = Math.sin(ROT[i]) * s; cl = cells[KIND[i]][CELL[i]];
        ctx.setTransform(cs, sn, -sn * AR[i], cs * AR[i], X[i] * d, Y[i] * d); ctx.globalAlpha = al;
        ctx.drawImage(a, cl[0] * q, cl[1] * q, cl[2] * q, cl[3] * q, -cl[2] / 2, -cl[3] / 2, cl[2], cl[3]);
      }
      ctx.globalAlpha = 1;
    }
    function busy() { return flying > 0 || settling > 0 || jet.p > .02 || !!gust || !!sweep; }
    function frame(now) {
      if (!running) return;
      var dt = last ? Math.min(80, now - last) : 16.667; last = now;
      // a slow device: after a dozen slow frames the canvas drops to one pixel per pixel, once
      if (dt > 30) { if (++slow === 12 && cv._d > 1) { cv.width = Math.round(W); cv.height = Math.round(H); dpr = cv._d = 1; } } else if (slow < 12 && slow > 0) slow--;
      step(dt); draw();
      if (busy() && visible && !doc.hidden) raf = win.requestAnimationFrame(frame); else running = false;
    }
    function wake() { if (running || !visible || doc.hidden || !N) return; running = true; last = 0; raf = win.requestAnimationFrame(frame); }

    function autoGust() {
      if (calm || !resting || gust || sweep) return;
      var r = dense[0] || { l: W * .2, r: W * .8, t: H * .2, b: H * .8 }, band = [.3, .7, .5, .15, .88][gustCount % 5], y = r.t + (r.b - r.t) * band;
      gust = { t: 0, dur: small ? 900 : 1250, x0: -RADIUS, x1: W + RADIUS, y0: y + (Math.random() - .5) * 80, y1: y + (Math.random() - .5) * 80, px: -RADIUS - 8, py: y, ph: Math.random() * 6, wob: 26, power: .95, r: RADIUS * (hero ? 1.45 : 2.6) };
      gustCount++; wake();
    }
    function scheduleIdle(ms) {
      clearTimeout(idle);
      if (calm) return;
      idle = setTimeout(function tick() {
        if (state === 'clear' || !N) return;
        if (!visible || doc.hidden || settling > 0 || Date.now() - lastTouch < 3200) { idle = setTimeout(tick, 1400); return; }
        autoGust(); idle = setTimeout(tick, hero ? 6800 : 900);
      }, ms);
    }
    function point(cx, cy, puff) {
      if (!visible || !(resting + settling)) return;
      var b = cv.getBoundingClientRect(), x = cx - b.left, y = cy - b.top, now = Date.now();
      if (y < -40 || y > H + 40) return;
      if (now - jet.at < 600 && !puff) { var dx = x - jet.x, dy = y - jet.y; jet.vx = jet.vx * .45 + dx * .55; jet.vy = jet.vy * .45 + dy * .55; jet.p = Math.min(1, jet.p + Math.sqrt(dx * dx + dy * dy) / 26); blow(x, y, jet.vx, jet.vy, jet.p, RADIUS * (.75 + .45 * jet.p), jet.x, jet.y); }
      else { jet.vx = jet.vy = 0; jet.p = puff ? 1 : Math.max(jet.p, .12); }
      jet.x = x; jet.y = y; jet.at = now; lastTouch = now; wake();
    }
    var opts = { passive: true };
    function onPointerMove(e) { if (e.pointerType !== 'touch') point(e.clientX, e.clientY, false); }
    function onPointerDown(e) { if (e.pointerType !== 'touch') point(e.clientX, e.clientY, true); }
    function onTouchStart(e) { var t = e.touches[0]; if (t) point(t.clientX, t.clientY, true); }
    function onTouchMove(e) { var t = e.touches[0]; if (t) point(t.clientX, t.clientY, false); }
    win.addEventListener('pointermove', onPointerMove, opts); win.addEventListener('pointerdown', onPointerDown, opts);
    win.addEventListener('touchstart', onTouchStart, opts); win.addEventListener('touchmove', onTouchMove, opts);
    function onVis() { if (!doc.hidden && visible && N) { draw(); wake(); } }
    doc.addEventListener('visibilitychange', onVis);
    var io = 'IntersectionObserver' in win ? new IntersectionObserver(function (en) {
      visible = en[0].isIntersecting;
      if (visible && N) { draw(); wake(); } else { running = false; win.cancelAnimationFrame(raf); }
    }, { rootMargin: '80px 0px' }) : null;
    if (io) io.observe(host); else visible = true;
    var rt = 0;
    function onResize() {
      clearTimeout(rt);
      rt = setTimeout(function () { if (!N || state === 'clear') return; if (Math.abs(host.clientWidth - seededW) > 8) { seed(false); draw(); scheduleIdle(4200); } }, 180);
    }
    win.addEventListener('resize', onResize, opts);

    api.state = function () { return state; };
    api.clog = function (animate) { seed(animate !== false); cv.style.display = ''; draw(); wake(); scheduleIdle(hero ? 4000 : 650); };
    api.clear = function () { if (!N || state === 'clear') return; clearTimeout(idle); if (!sweep) sweep = { t: 0, dur: calm ? 1 : 640 }; lastTouch = Date.now(); wake(); if (calm || !visible) { step(16); draw(); wake(); } };
    api.whenClear = function (fn) { done = fn; };
    api.destroy = function () {
      running = false; win.cancelAnimationFrame(raf); clearTimeout(idle); clearTimeout(rt); if (io) io.disconnect();
      win.removeEventListener('pointermove', onPointerMove, opts); win.removeEventListener('pointerdown', onPointerDown, opts);
      win.removeEventListener('touchstart', onTouchStart, opts); win.removeEventListener('touchmove', onTouchMove, opts);
      win.removeEventListener('resize', onResize, opts); doc.removeEventListener('visibilitychange', onVis);
      if (cv.parentNode) cv.parentNode.removeChild(cv); N = 0;
    };
    return api;
  }

  /* ------------------------------------------------------------ 3 the first screen and its airflow indicator */
  var heroEl = doc.querySelector('[data-lint="hero"]');
  if (heroEl) {
    var air = heroEl.querySelector('[data-airflow]');
    var airBtn = air && air.querySelector('.airflow-btn'), airLive = air && air.querySelector('[role="status"]');
    var field = Lint(heroEl, 'hero');
    // pressing and dragging over the lint is part of the game: it must not select text or pick up the photo
    if (field) heroEl.addEventListener('mousedown', function (e) {
      if (field.state() !== 'clear' && !e.target.closest('a, button, h1, .lead')) e.preventDefault();
    });
    if (field && air) {
      var names = { blocked: 'Blocked', flowing: 'Flowing', clear: 'Clear' };
      field.onstate = function (s) {
        heroEl.setAttribute('data-air', s); air.setAttribute('data-state', s);
        if (airLive) airLive.textContent = 'Airflow: ' + names[s];
        if (airBtn) airBtn.textContent = s === 'clear' ? 'Clog it again' : 'Blow it clear';
      };
      if (airBtn) airBtn.addEventListener('click', function () { if (field.state() === 'clear') field.clog(true); else field.clear(); });
      heroEl.setAttribute('data-air', 'clear');
      if (!reduce) {
        var start = function () { field.clog(true); };
        if (doc.fonts && doc.fonts.ready && doc.fonts.status !== 'loaded') { var went = false, go = function () { if (!went) { went = true; start(); } }; doc.fonts.ready.then(go); setTimeout(go, 900); } else start();
      }
    } else if (air) air.style.display = 'none';
  }
  // inner pages: a light dusting on the page header that one gust carries off
  if (!reduce) [].forEach.call(doc.querySelectorAll('[data-lint="dust"]'), function (el) {
    var f = Lint(el, 'dust');
    if (!f) return;
    f.whenClear(function () { setTimeout(function () { f.destroy(); }, 60); });
    f.clog(false);
  });

  /* ------------------------------------------------------------ 4 before / after */
  [].forEach.call(doc.querySelectorAll('.ba'), function (ba) {
    var pairs = (ba.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var view = ba.querySelector('.ba-view'), range = ba.querySelector('input[type="range"]');
    var before = ba.querySelector('.ba-before'), after = ba.querySelector('.ba-after'), num = ba.querySelector('.ba-count b');
    if (!view || !before || !after) return;
    var alt0 = [before.alt, after.alt], i = 0, dragging = false, busy = false;
    function set(v, fromRange) { v = Math.max(0, Math.min(100, v)); view.style.setProperty('--pos', v + '%'); if (range && !fromRange) range.value = v; }
    function at(e) { var r = view.getBoundingClientRect(); set((e.clientX - r.left) / r.width * 100); }
    var x0 = null;
    function grab(e) { dragging = true; view.classList.add('dragging'); view.classList.remove('nudge'); try { view.setPointerCapture(e.pointerId); } catch (err) {} at(e); }
    view.addEventListener('pointerdown', function (e) {
      if (e.button) return;
      if (e.pointerType === 'touch') x0 = e.clientX; else grab(e);   // a finger first has to move sideways, so the page can still scroll
    });
    view.addEventListener('pointermove', function (e) {
      if (dragging) at(e); else if (x0 !== null && Math.abs(e.clientX - x0) > 6) { x0 = null; grab(e); }
    });
    var end = function () { dragging = false; x0 = null; view.classList.remove('dragging'); };
    view.addEventListener('pointerup', end); view.addEventListener('pointercancel', end);
    if (range) {
      range.addEventListener('input', function () { view.classList.remove('nudge'); set(+range.value, true); });
      range.addEventListener('focus', function () { view.classList.add('focus'); });
      range.addEventListener('blur', function () { view.classList.remove('focus'); });
      set(+range.value, true);
    }
    function load(src) { return new Promise(function (res) { var im = new Image(); im.onload = im.onerror = function () { res(); }; im.src = src; }); }
    function show(n) {
      if (busy || !pairs.length) return;
      busy = true; i = (n + pairs.length) % pairs.length;
      var b = imgBase + pairs[i] + '-before.webp', a = imgBase + pairs[i] + '-after.webp';
      Promise.all([load(b), load(a)]).then(function () {
        view.classList.add('swap');
        setTimeout(function () {
          before.src = b; after.src = a;
          before.alt = i ? 'Before: job ' + (i + 1) + ' of ' + pairs.length : alt0[0]; after.alt = i ? 'After: job ' + (i + 1) + ' of ' + pairs.length : alt0[1];
          if (num) num.textContent = String(i + 1);
          picks.forEach(function (b, j) { b.setAttribute('aria-pressed', String(j === i)); });
          set(50); view.classList.remove('swap'); busy = false;
        }, reduce ? 0 : 170);
      });
    }
    var picks = [].slice.call((ba.closest('section') || ba).querySelectorAll('.pick'));
    picks.forEach(function (b) { b.addEventListener('click', function () { show(+b.getAttribute('data-job')); }); });
    var p = ba.querySelector('.ba-prev'), n = ba.querySelector('.ba-next');
    if (p) p.addEventListener('click', function () { show(i - 1); });
    if (n) n.addEventListener('click', function () { show(i + 1); });
  });

  /* ------------------------------------------------------------ 5 scroll moments: each once, each owned by its component */
  var moments = [].slice.call(doc.querySelectorAll('.care-labels, .swatches, .steps, .ba-view'));
  if (!reduce && 'IntersectionObserver' in win) {
    var mo = new IntersectionObserver(function (en) {
      en.forEach(function (x) {
        if (!x.isIntersecting) return;
        x.target.classList.add('in'); mo.unobserve(x.target);
        if (x.target.classList.contains('ba-view')) { x.target.classList.add('nudge'); setTimeout(function () { x.target.classList.remove('nudge'); }, 1500); }
      });
    }, { threshold: 0, rootMargin: '0px 0px -14% 0px' });
    moments.forEach(function (el) { mo.observe(el); });
  } else moments.forEach(function (el) { el.classList.add('in'); });

  /* ------------------------------------------------------------ 6 gallery: open a photo large, step with the arrows or a swipe */
  var box = doc.querySelector('dialog.lightbox'), shots = [].slice.call(doc.querySelectorAll('.gallery .shot'));
  if (box && box.showModal && shots.length) (function () {
    var img = box.querySelector('img'), count = box.querySelector('.lb-count'), cap = box.querySelector('.lb-cap'), at = 0, sx = null;
    function show(n) {
      at = (n + shots.length) % shots.length;
      var im = shots[at].querySelector('img');
      img.src = im.src; img.alt = im.alt; img.width = im.getAttribute('width'); img.height = im.getAttribute('height');
      count.textContent = 'Photo ' + (at + 1) + ' of ' + shots.length; cap.textContent = im.alt;
      [at + 1, at - 1].forEach(function (k) { new Image().src = shots[(k + shots.length) % shots.length].querySelector('img').src; });
    }
    shots.forEach(function (b, i) { b.addEventListener('click', function () { show(i); box.showModal(); root.style.overflow = 'hidden'; }); });
    box.querySelector('.lb-prev').addEventListener('click', function () { show(at - 1); });
    box.querySelector('.lb-next').addEventListener('click', function () { show(at + 1); });
    box.querySelector('.lb-close').addEventListener('click', function () { box.close(); });
    box.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') show(at - 1); else if (e.key === 'ArrowRight') show(at + 1); });
    box.addEventListener('click', function (e) { if (e.target === box) { var r = box.getBoundingClientRect(); if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) box.close(); } });
    box.addEventListener('touchstart', function (e) { sx = e.touches.length === 1 ? e.touches[0].clientX : null; }, { passive: true });
    box.addEventListener('touchend', function (e) { if (sx === null) return; var dx = e.changedTouches[0].clientX - sx; sx = null; if (Math.abs(dx) > 44) show(at + (dx < 0 ? 1 : -1)); }, { passive: true });
    box.addEventListener('close', function () { root.style.overflow = ''; shots[at].focus({ preventScroll: false }); });
  })();

  /* ------------------------------------------------------------ 7 services index: the photo follows the panel being read */
  var panels = [].slice.call(doc.querySelectorAll('.ll-panel')), stack = doc.querySelectorAll('.rack-photo img');
  if (panels.length && stack.length) (function () {
    var cur = 0, held = false, tick = false;
    function set(n) { if (n === cur) return; stack[cur].classList.remove('on'); stack[n].classList.add('on'); cur = n; }
    function read() {
      tick = false; if (held) return;
      var mid = win.innerHeight * .5, n = 0;
      panels.forEach(function (p, i) { if (p.getBoundingClientRect().top < mid) n = i; });
      set(n);
    }
    win.addEventListener('scroll', function () { held = false; if (!tick) { tick = true; win.requestAnimationFrame(read); } }, { passive: true });
    panels.forEach(function (p, i) {
      p.addEventListener('pointermove', function (e) { if (e.pointerType !== 'touch') { held = true; set(i); } });
      p.addEventListener('focusin', function () { held = true; set(i); });
    });
    read();
  })();

  /* ------------------------------------------------------------ 8 articles: find one by a word in its title or description */
  var find = doc.getElementById('find');
  if (find) (function () {
    var index = doc.getElementById('art-index'), arts = [].slice.call(index.querySelectorAll('.art')), note = doc.querySelector('.find-note');
    var words = arts.map(function (a) { return a.textContent.toLowerCase(); });
    find.addEventListener('input', function () {
      var q = find.value.trim().toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      arts.forEach(function (a, i) { var ok = q.every(function (w) { return words[i].indexOf(w) >= 0; }); a.hidden = !ok; if (ok) n++; });
      index.classList.toggle('finding', q.length > 0);
      note.textContent = !q.length ? '' : n ? n + (n === 1 ? ' article' : ' articles') : 'Nothing found. Try another word.';
    });
  })();

  /* ------------------------------------------------------------ 9 article: the thread under the header grows as you read */
  var prose = doc.querySelector('.article-layout .prose'), bar = doc.querySelector('.read-thread');
  if (prose && bar) (function () {
    var links = [].slice.call(doc.querySelectorAll('.toc a')), heads = links.map(function (a) { return doc.getElementById(a.getAttribute('href').slice(1)); }), tick = false;
    function read() {
      tick = false;
      var r = prose.getBoundingClientRect(), span = Math.max(1, r.height - win.innerHeight * .5), on = 0;
      bar.style.setProperty('--read', Math.max(0, Math.min(1, (win.innerHeight * .4 - r.top) / span)).toFixed(4));
      heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top < win.innerHeight * .35) on = i; });
      links.forEach(function (a, i) { if (i === on) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current'); });
    }
    win.addEventListener('scroll', function () { if (!tick) { tick = true; win.requestAnimationFrame(read); } }, { passive: true });
    win.addEventListener('resize', read, { passive: true }); read();
  })();

  /* ------------------------------------------------------------ 10 contact form: say what is missing, next to the field */
  var form = doc.getElementById('contact-form');
  if (form) (function () {
    var send = form.querySelector('[type="submit"]'), set = form.querySelector('fieldset'), tried = false;
    function mark(el, holder, msg) {
      var id = 'err-' + (el.id || 'service'), p = doc.getElementById(id);
      if (!msg) { if (p) p.parentNode.removeChild(p); if (el === set) set.removeAttribute('data-invalid'); else { el.removeAttribute('aria-invalid'); el.removeAttribute('aria-describedby'); } return true; }
      if (!p) { p = doc.createElement('p'); p.className = 'err'; p.id = id; holder.appendChild(p); }
      p.textContent = msg;
      if (el === set) { set.setAttribute('data-invalid', ''); set.setAttribute('aria-describedby', id); } else { el.setAttribute('aria-invalid', 'true'); el.setAttribute('aria-describedby', id); }
      return false;
    }
    function check() {
      var first = null;
      [].forEach.call(form.querySelectorAll('input[required]'), function (el) {
        var v = el.value.trim(), msg = '';
        if (!v) msg = 'Please fill this in.';
        else if (el.type === 'email' && !el.validity.valid) msg = 'Please check this email address.';
        else if (el.id === 'phone2' && v.replace(/\D/g, '') !== form.elements.phone.value.replace(/\D/g, '')) msg = 'The two phone numbers are not the same.';
        if (!mark(el, el.parentNode, msg) && !first) first = el;
      });
      var none = !form.querySelector('[name="service"]:checked');
      if (!mark(set, set, none ? 'Please choose at least one.' : '') && !first) first = set.querySelector('input');
      return first;
    }
    send.addEventListener('click', function (e) { tried = true; var f = check(); if (f) { e.preventDefault(); f.focus(); } });
    form.addEventListener('input', function () { if (tried) check(); });
  })();
})();
