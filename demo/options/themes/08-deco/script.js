/* 08 · DECO: behaviours. The page is complete without this file; it only adds what moves.
   1 phone menu   2 louvers and tiers that open on entry   3 hero rays   4 the grille (before / after)   5 lightbox */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var photos = doc.body.getAttribute('data-img') || '../img/';
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  var each = function (sel, fn, from) { Array.prototype.forEach.call((from || doc).querySelectorAll(sel), fn); };
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  root.classList.add('js', 'ready');
  calm.addEventListener('change', function () { root.classList.toggle('anim', !calm.matches); });

  /* ---------- 1. phone menu: a wall of slats that turns shut over the page */
  (function () {
    var btn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
    if (!btn || !nav) return;
    var label = btn.querySelector('.menu-label'), wide = window.matchMedia('(min-width: 1140px)');
    function set(open, back) {
      btn.setAttribute('aria-expanded', String(open));
      if (label) label.textContent = open ? 'Close' : 'Menu';
      nav.classList.toggle('is-open', open);
      root.classList.toggle('menu-open', open);
      ['main', '.site-footer'].forEach(function (s) { var e = doc.querySelector(s); if (e) e.inert = open; });
      if (!open && back) btn.focus();
    }
    btn.addEventListener('click', function () { set(btn.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) set(false); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('is-open')) set(false, true); });
    wide.addEventListener('change', function () { set(false); });
  })();

  /* ---------- 2. things that open once, when they come into view */
  (function () {
    var open = function (el) { el.classList.add(el.classList.contains('louver') ? 'is-open' : 'is-in'); };
    if (!('IntersectionObserver' in window)) { each('.louver, .tiers', open); return; }
    var io = new IntersectionObserver(function (list) {
      list.forEach(function (en) { if (en.isIntersecting) { open(en.target); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -12% 0px', threshold: .12 });
    each('.louver, .tiers', function (el) { io.observe(el); });
    // the hero windows never wait for a scroll
    each('.hero .louver', function (el) { requestAnimationFrame(function () { requestAnimationFrame(function () { open(el); }); }); });
  })();

  /* ---------- 3. the hero sunburst: draws once, then its two ray sets counter-rotate with scroll */
  (function () {
    var hero = doc.querySelector('.hero');
    if (!hero) return;
    requestAnimationFrame(function () { requestAnimationFrame(function () { hero.classList.add('is-lit'); }); });
    var sun = hero.querySelector('.sunburst'), seen = true, due = false;
    function draw() {
      due = false;
      if (!calm.matches) sun.style.setProperty('--sweep', clamp(window.scrollY / hero.offsetHeight, 0, 1).toFixed(3));
    }
    if ('IntersectionObserver' in window) new IntersectionObserver(function (l) { seen = l[0].isIntersecting; }).observe(hero);
    window.addEventListener('scroll', function () { if (seen && !due) { due = true; requestAnimationFrame(draw); } }, { passive: true });
  })();

  /* ---------- 4. the grille: twelve two-faced slats and the rod that turns them.
     P (0..n) is how far down the rod is drawn. Slat i is turned by clamp(P - i, 0, 1) half turns. */
  each('.grille', function (g) {
    var pairs = (g.getAttribute('data-pairs') || '').split(',').filter(Boolean), n = +g.getAttribute('data-n') || 12;
    var view = g.querySelector('.grille-view'), rod = g.querySelector('.rod'), range = rod.querySelector('input');
    var handle = rod.querySelector('.rod-handle'), count = g.querySelector('.ba-count');
    var box = doc.createElement('div'), slats = [], job = 0, P = 0, knob = 0, rodH = 0;
    var raf = 0, last = 0, seen = true, touched = false, loaded = false, hover = -1, intro = 0, token = 0;

    box.className = 'grille-slats';
    box.setAttribute('aria-hidden', 'true');
    for (var i = 0; i < n; i++) {
      var el = doc.createElement('span'), a = doc.createElement('span'), b = doc.createElement('span');
      el.className = 'slat'; el.style.setProperty('--i', i);
      b.className = 'face face-before'; a.className = 'face face-after';
      b.appendChild(doc.createElement('i')); a.appendChild(doc.createElement('i'));
      el.appendChild(b); el.appendChild(a); box.appendChild(el);
      // ang: the angle now.  tilt: the flutter under a pointer.  t0: start of the half turn that swaps the job
      slats.push({ el: el, before: b, after: a, shadeB: b.firstChild, shadeA: a.firstChild, ang: 0, tilt: 0, t0: 0, src: '', drawn: null });
    }
    view.insertBefore(box, view.firstChild);
    g.classList.add('is-live');

    function url(k, side) { return photos + pairs[k] + '-' + side + '.webp'; }
    function dress(s, k) {
      if (s.src === pairs[k]) return;
      s.src = pairs[k];
      s.before.style.backgroundImage = 'url("' + url(k, 'before') + '")';
      s.after.style.backgroundImage = 'url("' + url(k, 'after') + '")';
    }
    function fetchJob(k, done) {
      var left = 2, tick = function () { if (!--left && done) done(); };
      ['before', 'after'].forEach(function (side) { var im = new Image(); im.onload = im.onerror = tick; im.src = url(k, side); });
    }
    function load() {
      if (loaded) return;
      loaded = true;
      slats.forEach(function (s) { dress(s, job); });
    }

    function words() {
      var v = Math.round(P);
      range.value = v;
      range.setAttribute('aria-valuetext', v === 0 ? 'Before' : v === n ? 'After' : v + ' of ' + n + ' slats turned to after');
      g.classList.toggle('has-after', P > 1.2);
      g.classList.toggle('has-before', P < n - 1.2);
    }
    function wake() { if (!raf && seen && !doc.hidden) { last = 0; raf = requestAnimationFrame(frame); } }
    function frame(now) {
      raf = 0;
      var dt = Math.min(48, last ? now - last : 16), busy = false, k = calm.matches ? 1 : 1 - Math.exp(-dt / 85);
      last = now;
      if (intro) {                                             // the grille's own first turn, down to the middle
        if (!intro.t) intro.t = now;
        var q = clamp((now - intro.t) / intro.ms, 0, 1);
        P = intro.from + (intro.to - intro.from) * (q < .5 ? 2 * q * q : 1 - Math.pow(-2 * q + 2, 2) / 2);
        if (q >= 1) intro = 0; else busy = true;
        words();
      }
      knob += (P - knob) * (calm.matches ? 1 : 1 - Math.exp(-dt / 38));
      if (Math.abs(P - knob) < .004) knob = P; else busy = true;
      handle.style.transform = 'translate3d(0,' + (knob / n * rodH).toFixed(2) + 'px,0)';
      for (var i = 0; i < n; i++) {
        var s = slats[i], goal = clamp(P - i, 0, 1) * 180, lean = i === hover && !calm.matches ? 17 : 0, extra = 0;
        s.ang += (goal - s.ang) * k;
        s.tilt += (lean - s.tilt) * k;
        if (Math.abs(goal - s.ang) < .15) s.ang = goal; else busy = true;
        if (Math.abs(lean - s.tilt) < .1) s.tilt = lean; else busy = true;
        if (s.t0) {                                            // next job: turn to edge-on, change the photos, turn on
          var p = clamp((now - s.t0) / 640, 0, 1), e = p < .5 ? 4 * p * p * p : 1 - Math.pow(-2 * p + 2, 3) / 2;
          extra = e < .5 ? e * 180 : e * 180 - 180;
          if (e >= .5) dress(s, job);
          if (p >= 1) { s.t0 = 0; extra = 0; } else busy = true;
        }
        var ang = s.ang + s.tilt + extra;
        if (ang !== s.drawn) {
          s.drawn = ang;
          s.el.style.transform = 'rotateX(' + ang.toFixed(2) + 'deg)';
          var dim = (Math.abs(Math.sin(ang * Math.PI / 180)) * .78).toFixed(3);
          s.shadeB.style.opacity = s.shadeA.style.opacity = dim;
        }
      }
      if (busy) wake2(); else last = 0;
    }
    function wake2() { if (seen && !doc.hidden) raf = requestAnimationFrame(frame); }

    function turn(to, soft) {                                  // soft: travel there at the pace of the mechanism
      load();
      to = clamp(to, 0, n);
      if (soft && !calm.matches) intro = { from: P, to: to, ms: 260 + Math.abs(to - P) * 130, t: 0 };
      else { intro = 0; P = to; words(); }
      wake();
    }
    function mine() { touched = true; g.classList.add('is-used'); }

    function show(k) {
      mine();
      job = (k + pairs.length) % pairs.length;
      count.textContent = 'Job ' + (job + 1) + ' of ' + pairs.length;
      view.setAttribute('aria-label', 'Before and after photos of job ' + (job + 1));
      g.style.setProperty('--job', job);
      var mark = ++token;
      loaded = true;
      fetchJob(job, function () {
        if (mark !== token) return;
        if (P < 1 || P > n - 1) turn(n / 2, true);             // a new job always opens with both sides on show
        var now = performance.now();
        slats.forEach(function (s, i) {
          if (calm.matches) { dress(s, job); return; }
          s.t0 = now + i * 46;
        });
        wake();
        fetchJob((job + 1) % pairs.length);
      });
    }
    each('.ba-prev', function (b) { b.addEventListener('click', function () { show(job - 1); }); }, g);
    each('.ba-next', function (b) { b.addEventListener('click', function () { show(job + 1); }); }, g);
    range.addEventListener('input', function () { mine(); turn(+range.value); });
    range.setAttribute('aria-orientation', 'vertical');
    range.addEventListener('keydown', function (e) {           // the rod hangs down, so the down arrow draws it down
      var step = { ArrowDown: 1, ArrowRight: 1, ArrowUp: -1, ArrowLeft: -1, PageDown: 3, PageUp: -3 }[e.key];
      if (!step) return;
      e.preventDefault(); mine(); turn(Math.round(P) + step);
    });

    /* the rod: any pointer, straight to where the knob is held */
    function at(e, el) { var r = el.getBoundingClientRect(); return (e.clientY - r.top) / r.height * n; }
    function dragger(el, startsHere, move, end) {
      var id = null, y0 = 0, moved = false, grab = 0;
      el.addEventListener('pointerdown', function (e) {
        if (e.button || !startsHere(e)) return;
        id = e.pointerId; y0 = e.clientY; moved = false; grab = el === rod && Math.abs(at(e, rod) - P) * rodH / n < 26 ? P - at(e, rod) : 0;
        el.setPointerCapture(id);
        if (el === rod) { mine(); turn(at(e, rod) + grab); }
      });
      el.addEventListener('pointermove', function (e) {
        if (e.pointerId !== id) return;
        if (!moved && Math.abs(e.clientY - y0) > 4) { moved = true; g.classList.add('is-held'); hover = -1; }
        if (moved) { mine(); move(e, grab); }
      });
      var stop = function (e) {
        if (e.pointerId !== id) return;
        id = null; g.classList.remove('is-held');
        end(e, moved);
      };
      el.addEventListener('pointerup', stop);
      el.addEventListener('pointercancel', stop);
    }
    var settle = function () { turn(Math.round(P)); };
    dragger(rod, function () { return true; }, function (e, grab) { turn(at(e, rod) + grab); }, function () { settle(); range.focus({ preventScroll: true }); });
    // a mouse may also be drawn straight down the slats; a finger there scrolls the page as usual
    dragger(view, function (e) { return e.pointerType === 'mouse'; }, function (e) { turn(at(e, view)); }, function (e, moved) { if (moved) settle(); });
    view.addEventListener('click', function (e) {              // a click or a tap turns the grille down to that slat
      if (view._dragged) { view._dragged = false; return; }
      var i = clamp(Math.floor(at(e, view)), 0, n - 1);
      mine(); turn(Math.round(P) === i + 1 ? i : i + 1, true);
    });
    view.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      if (g.classList.contains('is-held')) { view._dragged = true; return; }
      var h = clamp(Math.floor(at(e, view)), 0, n - 1);
      if (h !== hover) { hover = h; wake(); }
    });
    view.addEventListener('pointerdown', function () { view._dragged = false; });
    view.addEventListener('pointerleave', function () { hover = -1; wake(); });
    view.addEventListener('dragstart', function (e) { e.preventDefault(); });

    function measure() { rodH = rod.clientHeight; knob = P; wake(); }
    if ('ResizeObserver' in window) new ResizeObserver(measure).observe(rod); else window.addEventListener('resize', measure);
    measure(); words();
    doc.addEventListener('visibilitychange', wake);

    if (!('IntersectionObserver' in window)) { turn(n / 2); return; }
    new IntersectionObserver(function (l) { if (l[l.length - 1].isIntersecting) load(); }, { rootMargin: '300px 0px' }).observe(g);
    new IntersectionObserver(function (l) {
      var en = l[l.length - 1];
      seen = en.isIntersecting;
      if (seen) wake();
      if (en.intersectionRatio > .5 && !touched && !g.classList.contains('is-shown')) {
        g.classList.add('is-shown');
        fetchJob(job, function () {
          if (!touched) turn(n / 2, true);
          fetchJob((job + 1) % pairs.length);
        });
      }
    }, { threshold: [0, .55] }).observe(view);
  });

  /* ---------- 5. gallery: a photo opened large */
  (function () {
    var box = doc.querySelector('dialog.lightbox');
    if (!box || !box.showModal) return;
    each('.gallery .shot', function (b) {
      b.addEventListener('click', function () {
        var im = b.querySelector('img');
        box.querySelector('img').src = im.currentSrc || im.src;
        box.querySelector('img').alt = im.alt;
        box.querySelector('p').textContent = im.alt;
        box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  })();
})();
