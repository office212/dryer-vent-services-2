/*
 * Hero background: "Laminar Drift".
 * Seeded streamlines of air moving left to right. They part around one unseen
 * obstruction and close again behind it. See demo/README.md for the idea.
 *
 * Plain canvas, no library. Same seed, same picture.
 *  - Phones draw far fewer lines at a lower pixel ratio.
 *  - "Reduce motion" gets one finished still frame and no animation loop.
 *  - The loop stops while the hero is off screen or the tab is hidden.
 */
(function () {
  'use strict';

  var canvas = document.getElementById('hero-art');
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext('2d');
  var hero = canvas.parentElement;

  var params = {
    seed: 20200,          // fixed, so the hero looks the same on every visit
    linesDesktop: 420,
    linesTablet: 230,
    linesPhone: 90,
    speed: 1.15,          // px per frame at 60fps, before local speed-up
    turbulence: 0.55,     // how far noise may bend a line (radians)
    noiseScale: 0.0032,
    drift: 0.00012,       // how fast the noise field itself evolves
    fade: 0.014,          // trail fade per frame
    accentShare: 0.1,     // share of lines drawn in the brand orange
    ink: '27, 54, 93',
    accent: '194, 87, 11'
  };

  /* ---------- seeded randomness and value noise ---------- */
  function mulberry32(a) {
    return function () {
      a |= 0; a = (a + 0x6D2B79F5) | 0;
      var t = Math.imul(a ^ (a >>> 15), 1 | a);
      t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
      return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
    };
  }
  var rand = mulberry32(params.seed);
  var GRID = 64;
  var lattice = new Float32Array(GRID * GRID * 2);
  (function () {
    var r = mulberry32(params.seed * 7 + 1);
    for (var i = 0; i < lattice.length; i++) lattice[i] = r();
  })();
  function smooth(t) { return t * t * (3 - 2 * t); }
  function layer(x, y, z) {
    var xi = Math.floor(x), yi = Math.floor(y);
    var xf = smooth(x - xi), yf = smooth(y - yi);
    var x0 = xi & (GRID - 1), x1 = (xi + 1) & (GRID - 1);
    var y0 = yi & (GRID - 1), y1 = (yi + 1) & (GRID - 1);
    var o = z * GRID * GRID;
    var a = lattice[o + y0 * GRID + x0], b = lattice[o + y0 * GRID + x1];
    var c = lattice[o + y1 * GRID + x0], d = lattice[o + y1 * GRID + x1];
    return a + (b - a) * xf + (c - a) * yf + (a - b - c + d) * xf * yf;
  }
  // two lattices cross-faded over time: the field breathes without popping
  function noise(x, y, t) {
    var k = 0.5 - 0.5 * Math.cos(t * Math.PI * 2);
    return layer(x, y, 0) * (1 - k) + layer(x + 17.3, y + 9.1, 1) * k;
  }

  /* ---------- the field ---------- */
  var W = 0, H = 0, dpr = 1;
  var ob = { x: 0, y: 0, r: 0 };   // the unseen obstruction
  var time = 0;

  // Ideal flow past a cylinder, plus a little noise. Returns a velocity in px.
  function flow(x, y, out) {
    var dx = x - ob.x, dy = y - ob.y;
    var r2 = dx * dx + dy * dy;
    var R2 = ob.r * ob.r;
    var vx = 1, vy = 0;
    if (r2 > 1) {
      var q = R2 / (r2 * r2);
      vx = 1 - q * (dx * dx - dy * dy);
      vy = -2 * q * dx * dy;
    }
    var n = noise(x * params.noiseScale, y * params.noiseScale * 1.6, time) - 0.5;
    var a = n * 2 * params.turbulence;
    var ca = Math.cos(a), sa = Math.sin(a);
    out.x = vx * ca - vy * sa;
    out.y = vx * sa + vy * ca;
    out.inside = r2 < R2 * 1.02;
  }

  /* ---------- the lines ---------- */
  var lines = [];
  var v = { x: 0, y: 0, inside: false };

  function lineCount() {
    if (W < 640) return params.linesPhone;
    if (W < 1024) return params.linesTablet;
    return params.linesDesktop;
  }

  function spawn(p, anywhere) {
    p.x = anywhere ? rand() * W : -10 - rand() * 40;
    p.y = rand() * H;
    p.life = 220 + rand() * 520;
    p.age = 0;
    return p;
  }

  function makeLines() {
    rand = mulberry32(params.seed);
    lines = [];
    var n = lineCount();
    for (var i = 0; i < n; i++) {
      var p = spawn({}, true);
      p.accent = rand() < params.accentShare;
      p.w = 0.6 + rand() * 0.9;
      p.a = p.accent ? 0.55 + rand() * 0.3 : 0.2 + rand() * 0.34;
      lines.push(p);
    }
  }

  function stroke(p, x0, y0) {
    ctx.strokeStyle = 'rgba(' + (p.accent ? params.accent : params.ink) + ',' + p.a + ')';
    ctx.lineWidth = p.w;
    ctx.beginPath();
    ctx.moveTo(x0, y0);
    ctx.lineTo(p.x, p.y);
    ctx.stroke();
  }

  function advance(p, step) {
    flow(p.x, p.y, v);
    if (v.inside) return false;
    p.x += v.x * step;
    p.y += v.y * step;
    p.age++;
    return p.x < W + 20 && p.y > -20 && p.y < H + 20 && p.age < p.life;
  }

  /* ---------- sizing ---------- */
  function resize() {
    var rect = hero.getBoundingClientRect();
    var w = Math.round(rect.width), h = Math.round(rect.height);
    if (!w || !h) return false;
    var phone = w < 640;
    var nextDpr = Math.min(window.devicePixelRatio || 1, phone ? 1 : 2);
    if (w === W && h === H && nextDpr === dpr) return false;
    W = w; H = h; dpr = nextDpr;
    canvas.width = Math.round(W * dpr);
    canvas.height = Math.round(H * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.lineCap = 'round';
    // obstruction sits right of the words on wide screens, low on phones
    ob.x = phone ? W * 0.78 : W * 0.74;
    ob.y = phone ? H * 0.9 : H * 0.52;
    ob.r = phone ? Math.min(W, H) * 0.16 : Math.min(W * 0.11, H * 0.24);
    makeLines();
    return true;
  }

  /* ---------- still frame (reduced motion) ---------- */
  function drawStill() {
    ctx.clearRect(0, 0, W, H);
    time = 0.18;
    for (var i = 0; i < lines.length; i++) {
      var p = lines[i];
      var steps = 60 + Math.floor(p.life * 0.35);
      for (var s = 0; s < steps; s++) {
        var x0 = p.x, y0 = p.y;
        if (!advance(p, 3)) break;
        stroke(p, x0, y0);
      }
    }
  }

  /* ---------- animation ---------- */
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var running = false, visible = true, raf = 0, last = 0;

  function frame(now) {
    raf = 0;
    if (!running) return;
    var dt = Math.min((now - last) / 16.67, 3) || 1;
    last = now;
    time = (time + params.drift * dt) % 1;

    ctx.globalCompositeOperation = 'destination-out';
    ctx.fillStyle = 'rgba(0,0,0,' + params.fade + ')';
    ctx.fillRect(0, 0, W, H);
    ctx.globalCompositeOperation = 'source-over';

    var step = params.speed * dt;
    for (var i = 0; i < lines.length; i++) {
      var p = lines[i];
      var x0 = p.x, y0 = p.y;
      if (advance(p, step)) stroke(p, x0, y0);
      else spawn(p, false);
    }
    raf = requestAnimationFrame(frame);
  }

  function start() {
    if (running || reduce.matches || !visible || document.hidden) return;
    running = true;
    last = performance.now();
    raf = requestAnimationFrame(frame);
  }
  function stop() {
    running = false;
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
  }

  function refresh(force) {
    var changed = resize();
    if (reduce.matches) {
      stop();
      if (changed || force) { makeLines(); drawStill(); }
    } else {
      if (force) { ctx.clearRect(0, 0, W, H); makeLines(); }
      start();
    }
  }

  var resizeTimer = 0;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () { refresh(false); }, 150);
  });
  document.addEventListener('visibilitychange', function () {
    if (document.hidden) stop(); else start();
  });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      if (visible) start(); else stop();
    }).observe(hero);
  }
  var onReduceChange = function () { refresh(true); };
  if (reduce.addEventListener) reduce.addEventListener('change', onReduceChange);
  else if (reduce.addListener) reduce.addListener(onReduceChange);

  refresh(true);
  window.addEventListener('load', function () { refresh(false); });

  // for checks: how many lines are live, and whether the loop is running
  window.__heroFlow = { count: function () { return lines.length; }, running: function () { return running; } };
})();
