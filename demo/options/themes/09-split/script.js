/* 09 · SPLIT: before | after.
   One number per figure: --p, the share of its width that shows BEFORE. CSS draws everything from it.
   Everything on the page stays readable when this file does not run. */
(function () {
  'use strict';
  window.__split = true;
  var doc = document, root = doc.documentElement, body = doc.body;
  var imgDir = body.getAttribute('data-img') || '../img/';
  var mq = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  function calm() { return !!mq.matches; }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function easeOut(t) { return 1 - Math.pow(1 - t, 4); }
  function easeInOut(t) { return t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2; }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }
  root.classList.add('js');

  var KEY = 'dvs-world';
  var world = root.getAttribute('data-world') === 'before' ? 'before' : 'after';

  /* ---------------------------------------------------------------- the split: stage and figures */
  var splits = [];

  function Split(el, index) {
    var self = this;
    this.el = el;
    this.box = el.querySelector('.split-view') || el;
    this.knob = el.querySelector('[data-split-handle]');
    this.stage = el.classList.contains('stage');
    this.touched = false;
    this.seen = false;
    this.raf = 0;
    this.mode = '';
    this.home = this.readHome();
    var intro = parseFloat(el.getAttribute('data-intro'));
    this.start = isNaN(intro) ? Math.max(8, this.home - 16) : intro;
    this.p = this.target = world === 'before' ? 100 : (calm() ? this.home : this.start);
    this.paint();
    el.classList.add('is-live');

    var grips = Array.prototype.slice.call(el.querySelectorAll('[data-split-grab], [data-split-handle]'));
    if (el.hasAttribute('data-split-grab')) grips.push(el);      // the stage: grab it anywhere
    grips.forEach(function (g) {
      g.addEventListener('pointerdown', function (e) { self.down(e, g); });
    });
    if (this.knob) {
      this.knob.addEventListener('keydown', function (e) { self.key(e); });
      this.knob.addEventListener('blur', function () { self.knob.classList.remove('by-pointer'); });
    }

    // the line glides to its place the first time the figure is seen
    if (world === 'before' || calm()) { this.seen = true; }
    else if ('IntersectionObserver' in window) {
      var io = new IntersectionObserver(function (en) {
        if (!en[0].isIntersecting) return;
        io.disconnect();
        self.arrive(self.stage ? 420 : 140 + (index % 3) * 110);
      }, { threshold: this.stage ? 0.1 : 0.3 });
      io.observe(this.box);
    } else { this.seen = true; this.p = this.target = this.home; this.paint(); }
  }

  Split.prototype.readHome = function () {
    var h = this.el.getAttribute('data-home');
    if (h === 'auto') {
      var ph = this.el.querySelector('.world-after .stage-photo'), w = this.el.getBoundingClientRect();
      if (ph && w.width) {
        var r = ph.getBoundingClientRect();
        var c = (r.left + r.width / 2 - w.left) / w.width * 100;
        return clamp(r.width > w.width * 0.9 ? 56 : c, 30, 70);     // full-bleed photo (phone): a little past the middle
      }
      return 55.5;
    }
    var n = parseFloat(h);
    return isNaN(n) ? 50 : n;
  };

  Split.prototype.paint = function () {
    this.el.style.setProperty('--p', this.p.toFixed(3));
    if (this.knob) {
      var v = Math.round(this.p);
      if (v !== this.shown) {
        this.shown = v;
        this.knob.setAttribute('aria-valuenow', String(v));
        this.knob.setAttribute('aria-valuetext', v + '% before, ' + (100 - v) + '% after');
      }
    }
  };

  Split.prototype.stop = function () { if (this.raf) cancelAnimationFrame(this.raf); this.raf = 0; this.mode = ''; };

  // follow a moving target with a little inertia
  Split.prototype.follow = function (to) {
    var self = this;
    this.target = clamp(to, 0, 100);
    if (calm()) { this.stop(); this.p = this.target; this.paint(); return; }
    if (this.mode === 'follow') return;
    this.stop(); this.mode = 'follow';
    var last = performance.now();
    (function frame(now) {
      var dt = Math.min(64, Math.max(1, now - last)); last = now;
      self.p += (self.target - self.p) * (1 - Math.exp(-dt / 105));
      if (Math.abs(self.target - self.p) < 0.04) { self.p = self.target; self.paint(); self.raf = 0; self.mode = ''; return; }
      self.paint();
      self.raf = requestAnimationFrame(frame);
    })(last);
  };

  // glide to a place in a given time
  Split.prototype.glide = function (to, ms, ease, delay) {
    var self = this, from, t0 = 0;
    to = clamp(to, 0, 100);
    this.stop();
    this.target = to;
    if (calm() || !ms) { this.p = to; this.paint(); return; }
    this.mode = 'glide';
    this.raf = requestAnimationFrame(function frame(now) {
      if (!t0) { t0 = now + (delay || 0); from = self.p; }
      var t = clamp((now - t0) / ms, 0, 1);
      if (now >= t0) { self.p = from + (to - from) * (ease || easeInOut)(t); self.paint(); }
      if (t < 1) self.raf = requestAnimationFrame(frame); else { self.raf = 0; self.mode = ''; }
    });
  };

  Split.prototype.arrive = function (delay) {
    if (this.seen) return;
    this.seen = true;
    if (this.touched || world === 'before') return;
    this.glide(this.home, this.stage ? 1500 : 1000, easeOut, delay);
  };

  Split.prototype.toWorld = function (w, now) {
    this.seen = true;
    this.glide(w === 'before' ? 100 : this.home, now ? 0 : 950, easeInOut);
  };

  Split.prototype.pct = function (x) {
    var r = this.box.getBoundingClientRect();
    return r.width ? (x - r.left) / r.width * 100 : 50;
  };

  Split.prototype.down = function (e, grip) {
    if (e.pointerType === 'mouse' && e.button !== 0) return;
    if (e.target.closest && e.target.closest('a, button')) return;
    if (this.knob && grip !== this.knob && this.knob.contains(e.target)) return;      // the handle has its own listener
    var self = this, touch = e.pointerType === 'touch';
    var onKnob = grip === this.knob;
    var x0 = e.clientX, y0 = e.clientY, moved = false, active = !touch;
    var offset = onKnob ? this.pct(x0) - this.p : 0;        // grabbing the handle off-centre must not make it jump
    var vx = 0, lx = x0, lt = performance.now();
    if (this.knob) this.knob.classList.add('by-pointer');       // the focus ring is for the keyboard
    this.seen = true; this.touched = true;
    if (!touch) {
      e.preventDefault();
      if (this.knob && !onKnob) { try { this.knob.focus({ preventScroll: true }); } catch (err) {} }
      if (!onKnob) this.follow(this.pct(x0));
      root.classList.add('is-dragging');
    }
    this.el.classList.add('is-dragging');
    try { grip.setPointerCapture(e.pointerId); } catch (err) {}

    function move(ev) {
      if (ev.pointerId !== e.pointerId) return;
      var dx = ev.clientX - x0, dy = ev.clientY - y0;
      if (!active) {
        if (Math.abs(dx) < 6 || Math.abs(dx) < Math.abs(dy)) return;
        active = true;
      }
      if (Math.abs(dx) > 3) moved = true;
      var now = performance.now();
      if (now > lt) { vx = (ev.clientX - lx) / (now - lt); lx = ev.clientX; lt = now; }
      self.follow(self.pct(ev.clientX) - offset);
    }
    function up(ev) {
      if (ev.pointerId !== e.pointerId) return;
      grip.removeEventListener('pointermove', move);
      grip.removeEventListener('pointerup', up);
      grip.removeEventListener('pointercancel', up);
      self.el.classList.remove('is-dragging');
      root.classList.remove('is-dragging');
      if (ev.type === 'pointercancel') return;
      if (touch && !moved && !onKnob) { self.follow(self.pct(ev.clientX)); return; }       // a tap sends the line there
      if (moved && performance.now() - lt < 80 && !calm()) {                               // a small throw
        var r = self.box.getBoundingClientRect();
        self.follow(self.target + clamp(vx * 110 / (r.width || 1) * 100, -9, 9));
      }
    }
    grip.addEventListener('pointermove', move);
    grip.addEventListener('pointerup', up);
    grip.addEventListener('pointercancel', up);
  };

  Split.prototype.key = function (e) {
    this.knob.classList.remove('by-pointer');
    var step = e.shiftKey ? 10 : 2, to = null;
    switch (e.key) {
      case 'ArrowLeft': case 'ArrowDown': to = this.target - step; break;
      case 'ArrowRight': case 'ArrowUp': to = this.target + step; break;
      case 'PageDown': to = this.target - 10; break;
      case 'PageUp': to = this.target + 10; break;
      case 'Home': to = 0; break;
      case 'End': to = 100; break;
      default: return;
    }
    e.preventDefault();
    this.seen = true; this.touched = true;
    this.follow(Math.round(to));
  };

  each(doc.querySelectorAll('[data-split]'), function (el, i) {
    var s = new Split(el, i);
    el.__split = s;
    splits.push(s);
  });

  var resizeTimer = 0;
  window.addEventListener('resize', function () {
    clearTimeout(resizeTimer);
    resizeTimer = setTimeout(function () {
      splits.forEach(function (s) {
        var was = s.home;
        s.home = s.readHome();
        if (s.seen && !s.mode && world !== 'before' && Math.abs(s.p - was) < 0.5 && Math.abs(s.home - was) > 0.2) { s.p = s.target = s.home; s.paint(); }
      });
      if (window.innerWidth >= 1200) setMenu(false);
    }, 160);
  });

  /* ---------------------------------------------------------------- BEFORE | AFTER: the whole site */
  var radios = doc.querySelectorAll('[data-switch] input');
  var theme = doc.querySelector('meta[name="theme-color"]');
  var busy = false;

  function syncSwitch() { each(radios, function (r) { r.checked = r.value === world; }); }

  function applyWorld(w) {
    world = w;
    if (w === 'before') root.setAttribute('data-world', 'before'); else root.removeAttribute('data-world');
    if (theme) theme.setAttribute('content', w === 'before' ? '#d9d4cb' : '#ffffff');
    try { sessionStorage.setItem(KEY, w); } catch (e) {}
    syncSwitch();
  }

  function setWorld(w) {
    if (w === world || busy) { syncSwitch(); return; }
    if (calm()) { applyWorld(w); splits.forEach(function (s) { s.toWorld(w, true); }); return; }
    var run = function () { applyWorld(w); splits.forEach(function (s) { s.toWorld(w); }); };
    if (typeof doc.startViewTransition === 'function') {
      // the new state is wiped in along a vertical line: BEFORE comes from the left, AFTER from the right
      busy = true;
      root.classList.add('vt', 'vt-' + w);
      var clear = function () { root.classList.remove('vt', 'vt-before', 'vt-after', 'vt-end'); busy = false; };
      try {
        var t = doc.startViewTransition(function () { root.classList.add('vt-end'); run(); });
        t.finished.then(clear, clear);
      } catch (e) { clear(); run(); }
    } else {
      root.classList.add('world-fade');
      run();
      setTimeout(function () { root.classList.remove('world-fade'); }, 700);
    }
  }

  each(radios, function (r) {
    r.addEventListener('change', function () { if (r.checked) setWorld(r.value); });
  });
  syncSwitch();
  window.addEventListener('pageshow', function (e) {
    if (!e.persisted) return;
    var saved = 'after';
    try { saved = sessionStorage.getItem(KEY) === 'before' ? 'before' : 'after'; } catch (err) {}
    if (saved !== world) { applyWorld(saved); splits.forEach(function (s) { s.toWorld(saved, true); }); }
  });

  /* ---------------------------------------------------------------- phone menu */
  var menuBtn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  function setMenu(open) {
    if (!menuBtn || !nav) return;
    root.classList.toggle('menu-open', open);
    menuBtn.setAttribute('aria-expanded', String(open));
  }
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function () { setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && root.classList.contains('menu-open')) { setMenu(false); menuBtn.focus(); }
    });
  }

  /* ---------------------------------------------------------------- sections wipe in along a vertical line */
  var wipes = doc.querySelectorAll('[data-wipe]');
  function shown(el) { el.classList.add('is-in', 'is-done'); }
  if (calm() || !('IntersectionObserver' in window)) each(wipes, shown);
  else {
    var wio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (!en.isIntersecting) return;
        var el = en.target;
        wio.unobserve(el);
        el.classList.add('is-in');
        setTimeout(function () { el.classList.add('is-done'); }, 1300);
      });
    }, { rootMargin: '100000px 0px -7% 0px', threshold: 0 });
    each(wipes, function (el) { wio.observe(el); });
  }

  /* ---------------------------------------------------------------- phone dock: steps aside where the page ends with the same two actions */
  var dock = doc.querySelector('[data-dock]');
  if (dock && 'IntersectionObserver' in window) {
    var ends = doc.querySelectorAll('.close, .site-footer'), on = [];
    var dio = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var i = on.indexOf(en.target);
        if (en.isIntersecting && i < 0) on.push(en.target);
        if (!en.isIntersecting && i >= 0) on.splice(i, 1);
      });
      dock.classList.toggle('is-off', on.length > 0);
    }, { rootMargin: '0px 0px -60px 0px' });
    each(ends, function (el) { dio.observe(el); });
  }

  /* ---------------------------------------------------------------- all 18 jobs in one figure */
  each(doc.querySelectorAll('[data-viewer]'), function (v) {
    var pairs = (v.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var i = parseInt(v.getAttribute('data-start'), 10) || 0;
    var notes = {};
    try { notes = JSON.parse(v.querySelector('[data-viewer-notes]').textContent); } catch (e) {}
    var fig = v.querySelector('[data-split]');
    var before = v.querySelector('.split-before img'), after = v.querySelector('.split-after'), count = v.querySelector('[data-viewer-n]');
    var token = 0;
    function show(n) {
      i = (n + pairs.length) % pairs.length;
      var p = pairs[i], mine = ++token, left = 2;
      var b = new Image(), a = new Image();
      function ready() {
        if (--left > 0 || mine !== token) return;
        before.src = b.src; after.src = a.src;
        if (notes[p]) { before.alt = notes[p][0]; after.alt = notes[p][1]; }
        var s = fig && fig.__split;
        if (s && world !== 'before' && !calm()) { s.stop(); s.p = Math.max(6, s.home - 22); s.paint(); s.glide(s.home, 900, easeOut); }
      }
      b.onload = b.onerror = ready; a.onload = a.onerror = ready;
      b.src = imgDir + p + '-before.webp'; a.src = imgDir + p + '-after.webp';
      if (count) count.textContent = String(i + 1);
    }
    var prev = v.querySelector('[data-viewer-prev]'), next = v.querySelector('[data-viewer-next]');
    if (prev) prev.addEventListener('click', function () { show(i - 1); });
    if (next) next.addEventListener('click', function () { show(i + 1); });
  });

  /* ---------------------------------------------------------------- gallery: open a photo large */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) each(doc.querySelectorAll('.gallery .shot'), function (b) {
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
