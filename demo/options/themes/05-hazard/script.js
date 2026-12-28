/* 05 · HAZARD: behaviour. Everything on the page stays readable when this file does not run.
   1 menu sheet · 2 once-only entrances · 3 the sticker (peel) · 4 evidence strip · 5 inspection tag · 6 gallery */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement, win = window;
  var reduce = !!(win.matchMedia && win.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var hasIO = 'IntersectionObserver' in win;
  root.classList.add('js');

  function all(sel, from) { return Array.prototype.slice.call((from || doc).querySelectorAll(sel)); }

  /* ---------------------------------------------------------------- 1 menu sheet (small screens) */
  var menuBtn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  function setMenu(open) {
    menuBtn.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('open', open);
    root.classList.toggle('menu-open', open);
  }
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () { setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) setMenu(false); });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && menuBtn.getAttribute('aria-expanded') === 'true') { setMenu(false); menuBtn.focus(); }
    });
    if (win.matchMedia) {
      var wide = win.matchMedia('(min-width: 1120px)'), shut = function () { setMenu(false); };
      if (wide.addEventListener) wide.addEventListener('change', shut); else if (wide.addListener) wide.addListener(shut);
    }
  }

  /* ---------------------------------------------------------------- 2 once-only entrances: stripes slide, tags settle */
  var once = all('.stripe, .hang');
  if (hasIO && !reduce) {
    var seen = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); seen.unobserve(e.target); } });
    }, { threshold: 0.15 });
    once.forEach(function (n) { seen.observe(n); });
  } else {
    once.forEach(function (n) { n.classList.add('is-in'); });
  }

  /* ---------------------------------------------------------------- 3 the sticker
     The paper folds along the perpendicular bisector of (corner, pointer). The front is cut with clip-path;
     the back of the sticker, its shadow and the shade it throws on the print are polygons in one inline SVG. */
  var SVG = 'http://www.w3.org/2000/svg', uid = 0;
  function node(name, attrs, parent) {
    var n = doc.createElementNS(SVG, name), k;
    for (k in attrs) n.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(n);
    return n;
  }
  // a rounded rectangle as a convex polygon, clockwise from the top edge
  function roundRect(w, h, r) {
    var pts = [], c = [[w - r, r, -90], [w - r, h - r, 0], [r, h - r, 90], [r, r, 180]], k, i, a;
    for (k = 0; k < 4; k++) for (i = 0; i <= 5; i++) {
      a = (c[k][2] + 18 * i) * Math.PI / 180;
      pts.push([c[k][0] + r * Math.cos(a), c[k][1] + r * Math.sin(a)]);
    }
    return pts;
  }
  // the part of a convex polygon on one side of the line through (mx,my) with normal (nx,ny)
  function cut(poly, mx, my, nx, ny, side) {
    var out = [], n = poly.length, i, a, b, da, db, t;
    for (i = 0; i < n; i++) {
      a = poly[i]; b = poly[(i + 1) % n];
      da = ((a[0] - mx) * nx + (a[1] - my) * ny) * side;
      db = ((b[0] - mx) * nx + (b[1] - my) * ny) * side;
      if (da >= 0) out.push(a);
      if ((da > 0 && db < 0) || (da < 0 && db > 0)) { t = da / (da - db); out.push([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t]); }
    }
    return out;
  }
  function join(poly, unit, dx, dy) {
    var s = [], i;
    for (i = 0; i < poly.length; i++) s.push((poly[i][0] + (dx || 0)).toFixed(1) + unit + (unit ? ' ' : ',') + (poly[i][1] + (dy || 0)).toFixed(1) + unit);
    return s.join(unit ? ',' : ' ');
  }
  function easeOut(k) { return 1 - Math.pow(1 - k, 3); }
  function easeInOut(k) { return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; }

  function Peel(fig) {
    this.fig = fig;
    this.stage = fig.querySelector('.peel-stage');
    this.top = fig.querySelector('.peel-top');
    this.btn = fig.querySelector('.peel-corner');
    this.say = fig.querySelector('.peel-hint span');
    this.hero = fig.classList.contains('peel--hero');
    this.want = false; this.isOpen = false; this.drag = null; this.raf = 0; this.kb = 0; this.touched = false; this.w = 0;
    if (!this.stage || !this.top || !this.btn) return;
    var photo = this.top.querySelector('img');
    if (photo) fig.style.setProperty('--before', 'url("' + photo.src + '")');
    this.build();
    if (this.measure()) { this.p = this.rest(); this.draw(); }
    this.listen();
  }

  Peel.prototype.build = function () {
    var id = 'peel' + (++uid), svg = node('svg', { 'class': 'peel-fx', 'aria-hidden': 'true', focusable: 'false' });
    var defs = node('defs', {}, svg);
    this.back = node('linearGradient', { id: id + 'b', gradientUnits: 'userSpaceOnUse' }, defs);
    [[0, '#8f8b80'], [0.045, '#cfcbc0'], [0.13, '#ffffff'], [0.42, '#f3f0e8'], [1, '#dfdbd0']].forEach(function (s) {
      node('stop', { offset: s[0], 'stop-color': s[1] }, this.back);
    }, this);
    this.shade = node('linearGradient', { id: id + 's', gradientUnits: 'userSpaceOnUse' }, defs);
    node('stop', { offset: 0, 'stop-color': '#000', 'stop-opacity': 0.5 }, this.shade);
    node('stop', { offset: 1, 'stop-color': '#000', 'stop-opacity': 0 }, this.shade);
    var blur = node('filter', { id: id + 'f', x: '-40%', y: '-40%', width: '180%', height: '180%' }, defs);
    node('feGaussianBlur', { stdDeviation: this.hero ? 8 : 5 }, blur);
    this.gShade = node('polygon', { fill: 'url(#' + id + 's)' }, svg);
    this.gShadow = node('polygon', { fill: '#000', 'fill-opacity': 0.36, filter: 'url(#' + id + 'f)' }, svg);
    this.gFlap = node('polygon', { fill: 'url(#' + id + 'b)', stroke: '#0c0c0c', 'stroke-opacity': 0.4, 'stroke-width': 1, 'stroke-linejoin': 'round' }, svg);
    this.svg = svg;
    this.stage.insertBefore(svg, this.btn);
  };

  Peel.prototype.measure = function () {
    var w = this.stage.offsetWidth, h = this.stage.offsetHeight, m, v;
    if (!w || !h) return false;
    this.w = w; this.h = h; this.diag = Math.sqrt(w * w + h * h);
    this.angle = 0;
    m = getComputedStyle(this.stage).transform;
    if (m && m.indexOf('matrix(') === 0) { v = m.slice(7, -1).split(','); this.angle = Math.atan2(parseFloat(v[1]), parseFloat(v[0])); }
    this.rect = roundRect(w, h, parseFloat(getComputedStyle(this.top).borderTopLeftRadius) || 14);
    this.curl = Math.max(30, Math.min(68, w * 0.17));
    this.far = this.diag * 2.08;
    return true;
  };

  Peel.prototype.rest = function (lift) { var c = this.curl * (lift || 1); return [this.w - c, this.h - c]; };
  Peel.prototype.away = function () { return [this.w - this.w / this.diag * this.far, this.h - this.h / this.diag * this.far]; };

  // pointer position in the sticker's own coordinates (the stage may be turned a little)
  Peel.prototype.local = function (e) {
    var b = this.stage.getBoundingClientRect(), a = this.angle;
    var dx = e.clientX - (b.left + b.width / 2), dy = e.clientY - (b.top + b.height / 2);
    return [dx * Math.cos(a) + dy * Math.sin(a) + this.w / 2, -dx * Math.sin(a) + dy * Math.cos(a) + this.h / 2];
  };

  Peel.prototype.draw = function () {
    var w = this.w, h = this.h, p = this.p, vx = w - p[0], vy = h - p[1], len = Math.sqrt(vx * vx + vy * vy);
    var st = this.top.style, i, q, d, flap = [], front, lifted, nx, ny, mx, my, s, t;
    if (len < 1.5) {
      st.clipPath = st.webkitClipPath = '';
      this.svg.style.opacity = 0;
      return;
    }
    nx = vx / len; ny = vy / len; mx = (w + p[0]) / 2; my = (h + p[1]) / 2;
    front = cut(this.rect, mx, my, nx, ny, -1);
    lifted = cut(this.rect, mx, my, nx, ny, 1);
    for (i = 0; i < lifted.length; i++) {
      q = lifted[i]; d = (q[0] - mx) * nx + (q[1] - my) * ny;
      flap.push([q[0] - 2 * d * nx, q[1] - 2 * d * ny]);
    }
    st.clipPath = st.webkitClipPath = front.length > 2 ? 'polygon(' + join(front, 'px') + ')' : 'polygon(0 0,0 0,0 0)';
    this.gFlap.setAttribute('points', join(flap, ''));
    this.gShadow.setAttribute('points', join(flap, '', 3 + len * 0.012, 5 + len * 0.028));
    this.gShade.setAttribute('points', join(lifted, ''));
    this.back.setAttribute('x1', mx); this.back.setAttribute('y1', my);
    this.back.setAttribute('x2', p[0]); this.back.setAttribute('y2', p[1]);
    s = Math.max(12, Math.min(54, len * 0.2));
    this.shade.setAttribute('x1', mx); this.shade.setAttribute('y1', my);
    this.shade.setAttribute('x2', mx + nx * s); this.shade.setAttribute('y2', my + ny * s);
    t = len / this.far;
    this.svg.style.opacity = t < 0.5 ? 1 : Math.max(0, 1 - (t - 0.5) / 0.38);
  };

  Peel.prototype.stop = function () { if (this.raf) { cancelAnimationFrame(this.raf); this.raf = 0; } };

  // move the corner to a point; with reduce motion it simply arrives
  Peel.prototype.go = function (to, ms, ease, done) {
    var self = this, from = this.p.slice(), t0 = 0;
    this.stop();
    if (reduce || !ms) { this.p = to; this.draw(); if (done) done(); return; }
    function step(now) {
      if (!t0) t0 = now;
      var k = Math.min(1, (now - t0) / ms), e = (ease || easeOut)(k);
      self.p = [from[0] + (to[0] - from[0]) * e, from[1] + (to[1] - from[1]) * e];
      self.draw();
      if (k < 1) self.raf = requestAnimationFrame(step); else { self.raf = 0; if (done) done(); }
    }
    this.raf = requestAnimationFrame(step);
  };

  Peel.prototype.arm = function () { this.touched = true; this.fig.classList.add('is-armed'); };

  Peel.prototype.label = function (open) {
    this.btn.setAttribute('aria-pressed', String(open));
    this.btn.setAttribute('aria-label', open ? 'Put the before sticker back' : 'Peel off the before sticker');
    if (this.say) this.say.textContent = open ? 'Put it back' : 'Peel the corner';
  };

  // peel it off (true) or lay it back (false); quick = finishing a drag
  Peel.prototype.set = function (open, quick) {
    var self = this, w = this.w, h = this.h, vx, vy, len, dx, dy, dl;
    if (!w && !this.measure()) return;
    w = this.w; h = this.h;
    this.arm(); this.stop(); this.want = open; this.kb = open ? 1 : 0;
    if (open) {
      vx = w - this.p[0]; vy = h - this.p[1]; len = Math.sqrt(vx * vx + vy * vy) || 1;
      dx = vx / len * 0.4 + w / this.diag * 0.6; dy = vy / len * 0.4 + h / this.diag * 0.6; dl = Math.sqrt(dx * dx + dy * dy);
      this.go([w - dx / dl * this.far, h - dy / dl * this.far], quick ? 240 + 300 * (1 - Math.min(1, len / this.far)) : 700, quick ? easeOut : easeInOut, function () {
        self.isOpen = true; self.fig.classList.add('is-open'); self.label(true);
      });
    } else {
      if (this.isOpen) { this.isOpen = false; this.fig.classList.remove('is-open'); this.p = this.away(); this.draw(); }
      this.label(false);
      this.go(this.rest(), quick ? 280 : 640, easeOut);
    }
  };

  Peel.prototype.listen = function () {
    var self = this, btn = this.btn, fig = this.fig, skipClick = false;

    btn.addEventListener('pointerdown', function (e) {
      if (self.isOpen || (e.button && e.button !== 0) || !self.w) return;
      self.arm(); self.stop();
      var l = self.local(e);
      self.drag = { id: e.pointerId, gx: self.p[0] - l[0], gy: self.p[1] - l[1], sx: l[0], sy: l[1], moved: 0, t: e.timeStamp, len: 0, speed: 0 };
      try { btn.setPointerCapture(e.pointerId); } catch (err) { /* older browsers */ }
      fig.classList.add('is-dragging');
    });
    btn.addEventListener('pointermove', function (e) {
      var g = self.drag, l, x, y, len, dt;
      if (!g || e.pointerId !== g.id) return;
      l = self.local(e);
      g.moved = Math.max(g.moved, Math.abs(l[0] - g.sx) + Math.abs(l[1] - g.sy));
      x = Math.min(self.w - 2, l[0] + g.gx); y = Math.min(self.h - 2, l[1] + g.gy);
      len = Math.sqrt((self.w - x) * (self.w - x) + (self.h - y) * (self.h - y));
      dt = e.timeStamp - g.t;
      if (dt > 0) g.speed = g.speed * 0.6 + ((len - g.len) / dt) * 0.4;
      g.t = e.timeStamp; g.len = len;
      self.p = [x, y];
      if (!self.raf) self.raf = requestAnimationFrame(function () { self.raf = 0; self.draw(); });
    });
    function release(e) {
      var g = self.drag;
      if (!g || (e && e.pointerId !== g.id)) return;
      self.drag = null;
      fig.classList.remove('is-dragging');
      if (g.moved < 7) return;                       // a tap or click: the click handler takes it
      skipClick = true; setTimeout(function () { skipClick = false; }, 60);
      self.set(g.len / self.diag > 0.4 || g.speed > 0.55, true);
    }
    btn.addEventListener('pointerup', release);
    btn.addEventListener('pointercancel', release);
    btn.addEventListener('lostpointercapture', release);

    btn.addEventListener('click', function () {
      if (skipClick) { skipClick = false; return; }
      self.set(!self.want);
    });

    // the words under the sticker and the sticker itself take a click or tap too (the corner stays the keyboard control)
    var hint = fig.querySelector('.peel-hint');
    if (hint) hint.addEventListener('click', function () { self.set(!self.want); });
    this.top.addEventListener('click', function () { if (!self.want) self.set(true); });

    // arrow keys nudge the peel; Enter and Space arrive as a click
    btn.addEventListener('keydown', function (e) {
      var k = e.key, d = (k === 'ArrowLeft' || k === 'ArrowUp') ? 1 : (k === 'ArrowRight' || k === 'ArrowDown') ? -1 : 0, a, b;
      if (!d || !self.w) return;
      e.preventDefault();
      if (self.isOpen) { if (d < 0) self.set(false); return; }
      self.arm(); self.stop();
      self.kb = Math.max(0, Math.min(1, self.kb + d * 0.2));
      if (self.kb > 0.99) { self.set(true, true); return; }
      a = self.rest(); b = [-0.45 * self.w, -0.45 * self.h];
      self.go([a[0] + (b[0] - a[0]) * self.kb, a[1] + (b[1] - a[1]) * self.kb], 160);
    });
    btn.addEventListener('blur', function () {
      if (!self.isOpen && self.kb > 0 && self.kb < 1) self.set(self.kb > 0.5, true);
    });

    // the corner lifts under a mouse
    this.stage.addEventListener('pointerenter', function (e) {
      if (e.pointerType !== 'mouse' || self.drag || self.want || self.isOpen || reduce || !self.w) return;
      self.touched = true;
      self.go(self.rest(1.55), 170);
    });
    this.stage.addEventListener('pointerleave', function (e) {
      if (e.pointerType !== 'mouse' || self.drag || self.want || self.isOpen || reduce || !self.w || self.kb) return;
      self.go(self.rest(), 260);
    });

    if ('ResizeObserver' in win) {
      new ResizeObserver(function () {
        var had = self.w;
        if (!self.measure()) return;
        if (self.drag || self.raf) return;
        if (!had || !self.isOpen) { self.p = self.want && had ? self.away() : self.rest(); self.draw(); }
      }).observe(this.stage);
    }
  };

  // once, in the hero: the corner lifts by itself so nobody has to be told
  Peel.prototype.invite = function () {
    var self = this;
    if (reduce || this.touched || this.want || !this.w) return;
    var b = this.fig.getBoundingClientRect();
    if (b.bottom < 0 || b.top > win.innerHeight) return;
    this.go(this.rest(2.7), 460, easeInOut, function () {
      if (!self.touched && !self.want) self.go(self.rest(), 620, easeInOut);
    });
  };

  var stickers = all('[data-peel]');
  function makePeel(fig) {
    if (fig.__peel) return fig.__peel;
    fig.__peel = new Peel(fig);
    if (fig.__peel.hero) setTimeout(function () { fig.__peel.invite(); }, 1300);
    return fig.__peel;
  }
  if (hasIO) {
    var near = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { near.unobserve(e.target); makePeel(e.target); } });
    }, { rootMargin: '300px' });
    stickers.forEach(function (f) { near.observe(f); });
  } else {
    stickers.forEach(makePeel);
  }

  /* ---------------------------------------------------------------- 4 evidence strip: the arrows move one screen of stickers */
  all('[data-strip]').forEach(function (strip) {
    var track = strip.querySelector('.evidence-track');
    var prev = strip.querySelector('[data-strip-prev]'), next = strip.querySelector('[data-strip-next]');
    if (!track || !prev || !next) return;
    // the strip has come into view: fetch the rest of its photos, so a swipe never meets an empty sticker
    if (hasIO) {
      var fetchAll = new IntersectionObserver(function (entries) {
        if (!entries[0].isIntersecting) return;
        fetchAll.disconnect();
        all('.peel-top img', track).forEach(function (im) { im.loading = 'eager'; });
      });
      fetchAll.observe(track);
    }
    function move(dir) {
      var item = track.querySelector('li'), gap = parseFloat(getComputedStyle(track).columnGap) || 20;
      var one = item ? item.getBoundingClientRect().width + gap : 280;
      var n = Math.max(1, Math.floor(track.clientWidth / one) - 1);
      track.scrollBy({ left: dir * one * n, behavior: reduce ? 'auto' : 'smooth' });
    }
    function sync() {
      prev.disabled = track.scrollLeft < 6;
      next.disabled = track.scrollLeft > track.scrollWidth - track.clientWidth - 6;
    }
    prev.addEventListener('click', function () { move(-1); });
    next.addEventListener('click', function () { move(1); });
    track.addEventListener('scroll', sync, { passive: true });
    win.addEventListener('resize', sync);
    sync();
  });

  /* ---------------------------------------------------------------- 5 inspection tag: the checks tick as the page scrolls */
  all('[data-ticks]').forEach(function (tag) {
    var rows = all('.tick-row', tag), count = tag.querySelector('.tick-count');
    var done = 0, shown = 0, queued = false, live = false, timer = 0;
    if (!rows.length || reduce || !hasIO) return;       // everything stays ticked, as printed
    tag.classList.add('is-live');
    function say(n) { if (count) count.textContent = 'Checked ' + n + ' of ' + rows.length; }
    say(0);
    function show() {                                     // tick the rows that are due, a beat apart
      timer = 0;
      if (shown >= done) return;
      rows[shown].classList.add('is-on');
      shown++; say(shown);
      if (shown >= rows.length) setTimeout(function () { tag.classList.add('is-done'); }, 340);
      else if (shown < done) timer = setTimeout(show, 240);
    }
    function check() {
      queued = false;
      var line = win.innerHeight * 0.68;
      while (done < rows.length && rows[done].getBoundingClientRect().top + 36 < line) done++;
      if (shown < done && !timer) show();
      if (done >= rows.length) stopWatching();
    }
    function onScroll() { if (!queued) { queued = true; requestAnimationFrame(check); } }
    function stopWatching() { if (live) { live = false; win.removeEventListener('scroll', onScroll); win.removeEventListener('resize', onScroll); } }
    var watch = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (done >= rows.length) { watch.disconnect(); return; }
        if (e.isIntersecting && !live) { live = true; win.addEventListener('scroll', onScroll, { passive: true }); win.addEventListener('resize', onScroll); onScroll(); }
        else if (!e.isIntersecting) stopWatching();
      });
    });
    watch.observe(tag);
  });

  /* ---------------------------------------------------------------- 6 gallery: open a photo large */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) all('.gallery .shot').forEach(function (b) {
    b.addEventListener('click', function () {
      var im = b.querySelector('img');
      box.querySelector('img').src = im.currentSrc || im.src;
      box.querySelector('img').alt = im.alt;
      box.querySelector('p').textContent = im.alt;
      box.showModal();
    });
  });
  if (box) box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
})();
