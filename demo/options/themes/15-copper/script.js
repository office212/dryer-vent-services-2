/* 15 · COPPER: behaviour. Plain JavaScript, no libraries.
   Everything on the page stays readable and usable when this file does not run.

   1 phone menu · 2 reveals (type rises, photos unmask) · 3 the light on the copper (the signature)
   4 seal · 5 magnetic button · 6 services index · 7 plates (drag with inertia) · 8 reviews · 9 gallery */
(function () {
  'use strict';
  var win = window, doc = document, root = doc.documentElement;
  win.__copper = true;
  root.classList.add('js');

  var reduce = win.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = win.matchMedia('(hover: hover) and (pointer: fine)').matches;
  root.classList.add(fine ? 'fine' : 'coarse');

  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function clamp(v, a, b) { return v < a ? a : (v > b ? b : v); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  var raf = win.requestAnimationFrame ? win.requestAnimationFrame.bind(win) : function (f) { return setTimeout(f, 16); };
  var caf = win.cancelAnimationFrame ? win.cancelAnimationFrame.bind(win) : clearTimeout;
  var hasIO = 'IntersectionObserver' in win;

  /* ---------------------------------------------------------------- 1 phone menu */
  var menuBtn = $('.menu-button'), nav = $('#site-nav'), menuTimer = 0;
  function setMenu(open, moveFocus) {
    if (!menuBtn || !nav) return;
    clearTimeout(menuTimer);
    var word = $('.menu-word', menuBtn);
    menuBtn.setAttribute('aria-expanded', String(open));
    if (word) word.textContent = word.getAttribute(open ? 'data-close' : 'data-open');
    root.classList.toggle('menu-open', open);
    ['main', '.site-footer'].forEach(function (s) { var el = $(s); if (el) el.inert = open; });
    if (open) {
      nav.classList.add('is-mounted');
      void nav.offsetWidth;                       // the sheet opens from its closed state
      nav.classList.add('is-open');
      nav.scrollTop = 0;
      if (moveFocus) { var first = $('a', nav); if (first) first.focus(); }
    } else {
      nav.classList.remove('is-open');
      menuTimer = setTimeout(function () { nav.classList.remove('is-mounted'); }, reduce ? 0 : 780);
    }
  }
  if (menuBtn && nav) {
    menuBtn.addEventListener('click', function (e) { setMenu(menuBtn.getAttribute('aria-expanded') !== 'true', e.detail === 0); });
    nav.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a') && root.classList.contains('menu-open')) setMenu(false); });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && root.classList.contains('menu-open')) { setMenu(false); menuBtn.focus(); }
    });
    var wide = win.matchMedia('(min-width: 1240px)');
    var onWide = function () { if (wide.matches && root.classList.contains('menu-open')) setMenu(false); };
    if (wide.addEventListener) wide.addEventListener('change', onWide); else if (wide.addListener) wide.addListener(onWide);
    win.addEventListener('pageshow', function (e) { if (e.persisted) setMenu(false); });
  }

  /* ---------------------------------------------------------------- 2 reveals
     Three of them, each with a meaning: type rises, photos unmask, hairlines draw. Buttons get "is-in" too
     (on touch the copper sheet sweeps in once). With reduce motion nothing is hidden in the first place. */
  function splitWords(el) {
    var words = [];
    (function walk(node) {
      Array.prototype.slice.call(node.childNodes).forEach(function (n) {
        if (n.nodeType === 3) {
          if (!n.nodeValue.trim()) return;
          var frag = doc.createDocumentFragment();
          n.nodeValue.split(/(\s+)/).forEach(function (p) {
            if (!p) return;
            if (/^\s+$/.test(p)) { frag.appendChild(doc.createTextNode(' ')); return; }
            var w = doc.createElement('span'), i = doc.createElement('span');
            w.className = 'w'; i.className = 'w-in'; i.textContent = p;
            w.appendChild(i); frag.appendChild(w); words.push(w);
          });
          node.replaceChild(frag, n);
        } else if (n.nodeType === 1) {
          if (n.classList.contains('metal')) {      // a metal word moves as one piece
            var w2 = doc.createElement('span'), i2 = doc.createElement('span');
            w2.className = 'w'; i2.className = 'w-in';
            node.replaceChild(w2, n); i2.appendChild(n); w2.appendChild(i2); words.push(w2);
          } else walk(n);
        }
      });
    })(el);
    return words;
  }
  function setLines(words) {
    var top = null, line = -1;
    words.forEach(function (w) {
      var t = w.offsetTop;
      if (top === null || Math.abs(t - top) > 8) { line++; top = t; }
      w.style.setProperty('--l', line);
    });
  }
  function reveal(el) {
    if (el.__words) {
      setLines(el.__words);
      void el.offsetWidth;
    }
    el.classList.add('is-in');
    if (el.__words || el.classList.contains('hero-title')) setTimeout(function () { el.classList.add('is-done'); }, 2200);
  }
  var started = false;
  function startReveals() {
    if (started) return;
    started = true;
    var els = $$('[data-rise], [data-mask], [data-fade], [data-draw], .btn, .hero-title, .hero');
    if (reduce || !hasIO) { els.forEach(function (el) { el.classList.add('is-in'); }); return; }
    $$('[data-rise]').forEach(function (el) {
      if (/^H[1-6]$/.test(el.tagName)) el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
      el.__words = splitWords(el);
    });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (!e.isIntersecting) return;
        io.unobserve(e.target);
        reveal(e.target);
      });
    }, { threshold: 0.12, rootMargin: '0px 0px -5% 0px' });
    els.forEach(function (el) { io.observe(el); });
  }
  if (doc.fonts && doc.fonts.ready && doc.fonts.ready.then) {
    doc.fonts.ready.then(startReveals);
    setTimeout(startReveals, 1500);
  } else startReveals();

  /* Photos hidden by a clip never count as "near the screen" for the browser's own lazy loading, so they would only
     start to load once unmasked. This asks for them while their box is still a screen and a half away. The plates are
     asked for in order when their row comes near, two at a time, so a thrown row never lands on an empty plate
     (not when the visitor saves data: then the browser's lazy loading decides). */
  function near(el, fn) {
    if (!hasIO) { fn(); return; }
    var o = new IntersectionObserver(function (es) {
      if (es.some(function (e) { return e.isIntersecting; })) { o.disconnect(); fn(); }
    }, { rootMargin: '150% 0px' });
    o.observe(el);
  }
  function eager(im) { im.loading = 'eager'; }
  $$('[data-mask], .index-stage').forEach(function (el) {
    if ($('img[loading="lazy"]', el)) near(el.closest('[data-index]') || el, function () { $$('img', el).forEach(eager); });
  });
  if (!(win.navigator.connection && win.navigator.connection.saveData)) $$('[data-plates]').forEach(function (row) {
    near(row, function () {
      var queue = $$('img', row);
      function pull() {
        var im = queue.shift();
        if (!im) return;
        eager(im);
        if (im.complete && im.naturalWidth) { pull(); return; }
        im.addEventListener('load', pull, { once: true });
        im.addEventListener('error', pull, { once: true });
      }
      pull(); pull();
    });
  });

  /* ---------------------------------------------------------------- 3 the light on the copper
     One light. With a mouse it eases after the pointer; every visible [data-metal] element gets the light's position
     in its own coordinates (--gx, --gy), so the highlight crosses the headline word, the hairlines, the frame edges,
     the buttons and the numerals together. On touch the light sweeps with the scroll instead: as an element travels
     up the screen, its highlight crosses it from lower left to upper right. */
  var metals = $$('[data-metal]');
  var lit = [];
  var L = { x: -200, y: win.innerHeight * 0.6, tx: win.innerWidth * 0.7, ty: win.innerHeight * 0.32, k: 0.035 };
  var frameId = 0, moved = false;
  var word = $('h1 .metal'), sheen = null;
  if (word && word.offsetWidth) {          // before the first move the light comes to rest on the headline's metal word
    var wr = word.getBoundingClientRect();
    if (wr.bottom > 0 && wr.top < win.innerHeight) { L.tx = wr.left + wr.width * 0.74; L.ty = wr.top + wr.height * 0.5; }
  }
  if (reduce) { L.x = L.tx; L.y = L.ty; }
  if (fine) {                              // the same light, very faint, on the brushed surface itself
    sheen = doc.createElement('div'); sheen.className = 'sheen'; sheen.setAttribute('aria-hidden', 'true');
    doc.body.appendChild(sheen);
  }

  function paintLight() {
    var vh = win.innerHeight || 1;
    if (sheen) sheen.style.transform = 'translate3d(' + L.x.toFixed(1) + 'px,' + L.y.toFixed(1) + 'px,0)';
    for (var i = 0; i < lit.length; i++) {
      var el = lit[i], r = el.getBoundingClientRect(), x, y;
      if (!r.width && !r.height) continue;
      if (fine) {
        x = L.x - r.left; y = L.y - r.top;
        if (el.__dial) el.style.setProperty('--ga', (Math.atan2(L.y - (r.top + r.height / 2), L.x - (r.left + r.width / 2)) * 180 / Math.PI + 118).toFixed(1));
      } else {
        var t = clamp(1 - (r.top + r.height / 2) / vh, -0.25, 1.25);
        x = (-0.3 + 1.6 * t) * r.width;
        y = (1.2 - 1.4 * t) * r.height;
        if (el.__dial) el.style.setProperty('--ga', (t * 240).toFixed(1));
      }
      el.style.setProperty('--gx', x.toFixed(1) + 'px');
      el.style.setProperty('--gy', y.toFixed(1) + 'px');
    }
  }
  function frame() {
    frameId = 0;
    var dx = L.tx - L.x, dy = L.ty - L.y;
    if (reduce) { L.x = L.tx; L.y = L.ty; } else { L.x += dx * L.k; L.y += dy * L.k; }
    paintLight();
    if (fine && !reduce && Math.abs(dx) + Math.abs(dy) > 0.6) kick();
  }
  function kick() { if (!frameId && !doc.hidden) frameId = raf(frame); }

  if (metals.length && hasIO && !(reduce && !fine)) {
    metals.forEach(function (m) { if (m.classList.contains('seal-dial')) m.__dial = true; });
    var mio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        var i = lit.indexOf(e.target);
        if (e.isIntersecting && i < 0) lit.push(e.target);
        else if (!e.isIntersecting && i >= 0) lit.splice(i, 1);
      });
      kick();
    }, { rootMargin: '80px 80px 80px 80px' });
    metals.forEach(function (m) { mio.observe(m); });

    if (fine) {
      win.addEventListener('pointermove', function (e) {
        if (e.pointerType === 'touch') return;
        if (!moved) { moved = true; L.k = 0.16; }
        L.tx = e.clientX; L.ty = e.clientY;
        magnet(e.clientX, e.clientY);
        kick();
      }, { passive: true });
      doc.addEventListener('focusin', function (e) {
        var t = e.target;
        if (!t || !t.matches || !t.matches(':focus-visible')) return;
        var r = t.getBoundingClientRect();
        L.tx = r.left + r.width * 0.5; L.ty = r.top + r.height * 0.5; L.k = 0.16;
        kick();
      });
    }
    doc.addEventListener('scroll', kick, { passive: true, capture: true });   // the page and the plate rows
    win.addEventListener('resize', kick, { passive: true });
    doc.addEventListener('visibilitychange', kick);
  }

  /* ---------------------------------------------------------------- 4 seal: it turns only while it is on screen */
  var seals = $$('[data-seal]');
  if (seals.length && hasIO && !reduce) {
    var sio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { e.target.classList.toggle('is-live', e.isIntersecting); });
    });
    seals.forEach(function (s) { sio.observe(s); });
  }

  /* ---------------------------------------------------------------- 5 the faintly magnetic button */
  var mags = fine && !reduce ? $$('[data-magnetic]') : [];
  function magnet(px, py) {
    for (var i = 0; i < mags.length; i++) {
      var b = mags[i], r = b.getBoundingClientRect();
      if (r.bottom < -200 || r.top > win.innerHeight + 200) continue;
      var cx = r.left + r.width / 2 - (b.__mx || 0), cy = r.top + r.height / 2 - (b.__my || 0);
      var dx = px - cx, dy = py - cy, reach = r.width * 0.5 + 64;
      var nx = 0, ny = 0;
      if (Math.abs(dx) < reach && Math.abs(dy) < r.height * 0.5 + 54) { nx = clamp(dx * 0.11, -7, 7); ny = clamp(dy * 0.2, -6, 6); }
      if (nx !== b.__mx || ny !== b.__my) { b.__mx = nx; b.__my = ny; b.style.translate = nx.toFixed(1) + 'px ' + ny.toFixed(1) + 'px'; }
    }
  }

  /* ---------------------------------------------------------------- 6 services index: the tall frame follows the rows */
  $$('[data-index]').forEach(function (wrap) {
    var rows = $$('.index-row', wrap), imgs = $$('.index-stage img', wrap);
    var no = $('[data-index-no]', wrap), title = $('[data-index-title]', wrap), cur = 0;
    if (!imgs.length) return;
    function show(i) {
      if (i === cur || !imgs[i]) return;
      imgs.forEach(function (im, k) { im.classList.remove('is-prev'); if (k !== cur && k !== i) im.classList.remove('is-on'); });
      imgs[cur].classList.remove('is-on');
      imgs[cur].classList.add('is-prev');
      void imgs[i].offsetWidth;
      imgs[i].classList.add('is-on');
      cur = i;
      var t = $('.index-title', rows[i]);
      if (no) no.textContent = 'N°\u00a0' + (i + 1);
      if (title && t) title.textContent = t.textContent;
    }
    rows.forEach(function (row, i) {
      row.addEventListener('pointerenter', function (e) { if (e.pointerType !== 'touch') show(i); });
      row.addEventListener('focus', function () { show(i); });
    });
  });

  /* ---------------------------------------------------------------- shared: a scroll that glides and then snaps */
  function glide(track, to, ms, done) {
    caf(track.__anim || 0);
    to = clamp(to, 0, track.scrollWidth - track.clientWidth);
    if (reduce || !ms || Math.abs(to - track.scrollLeft) < 1) { track.scrollLeft = to; finish(); return; }
    track.classList.add('is-free');
    var from = track.scrollLeft, t0 = 0;
    function step(t) {
      if (!t0) t0 = t;
      var k = clamp((t - t0) / ms, 0, 1), e = 1 - Math.pow(1 - k, 4);
      track.scrollLeft = from + (to - from) * e;
      if (k < 1) track.__anim = raf(step); else finish();
    }
    function finish() { track.__anim = 0; track.scrollLeft = to; track.classList.remove('is-free'); if (done) done(); }
    track.__anim = raf(step);
  }
  function onScroll(track, fn) {
    var q = 0;
    track.addEventListener('scroll', function () { if (!q) q = raf(function () { q = 0; fn(); }); }, { passive: true });
  }
  function arrows(track, back, forward, first, last) {
    track.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); forward(); }
      else if (e.key === 'ArrowLeft') { e.preventDefault(); back(); }
      else if (e.key === 'Home') { e.preventDefault(); first(); }
      else if (e.key === 'End') { e.preventDefault(); last(); }
    });
  }

  /* ---------------------------------------------------------------- 7 plates: the before/after jobs
     Touch and trackpads use the native scroll with scroll-snap. The mouse drags the row and throws it: it glides on
     and comes to rest on a plate. Arrows, a counter and a thin progress line follow the position. */
  var dragCursor = null;
  $$('[data-plates]').forEach(function (box) {
    var track = $('.plates-track', box), items = $$('.plate', box), n = items.length;
    var now = $('[data-plates-now]', box), bar = $('.plates-progress span', box);
    var prev = $('[data-plates-prev]', box), next = $('[data-plates-next]', box);
    if (!track || !n) return;
    function max() { return Math.max(0, track.scrollWidth - track.clientWidth); }
    function stops() { var base = items[0].offsetLeft, m = max(); return items.map(function (it) { return Math.min(it.offsetLeft - base, m); }); }
    function nearest(s, x) { var b = 0, d = Infinity; for (var i = 0; i < s.length; i++) { var dd = Math.abs(s[i] - x); if (dd < d - 0.5) { d = dd; b = i; } } return b; }
    function paint() {
      var x = track.scrollLeft, m = max(), i = x >= m - 2 && m > 0 ? n - 1 : nearest(stops(), x);
      if (now) now.textContent = pad(i + 1);
      if (bar) bar.style.setProperty('--p', ((i + 1) / n).toFixed(4));
      if (prev) prev.disabled = x < 2;
      if (next) next.disabled = x > m - 2;
    }
    function forward() { var s = stops(), x = track.scrollLeft; for (var i = 0; i < n; i++) if (s[i] > x + 2) { glide(track, s[i], 720, paint); return; } }
    function back() { var s = stops(), x = track.scrollLeft; for (var i = n - 1; i >= 0; i--) if (s[i] < x - 2) { glide(track, s[i], 720, paint); return; } }
    if (prev) prev.addEventListener('click', back);
    if (next) next.addEventListener('click', forward);
    arrows(track, back, forward, function () { glide(track, 0, 900, paint); }, function () { glide(track, max(), 900, paint); });
    onScroll(track, paint);
    win.addEventListener('resize', paint, { passive: true });
    paint();

    // the mouse: drag, throw, settle
    var drag = null;
    track.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      caf(track.__anim || 0); track.__anim = 0;
      drag = { id: e.pointerId, x: e.clientX, left: track.scrollLeft, lastX: e.clientX, lastT: e.timeStamp, v: 0, moved: false };
      if (dragCursor) dragCursor.classList.add('is-down');
    });
    win.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      var dx = e.clientX - drag.x;
      if (!drag.moved) {
        if (Math.abs(dx) < 5) return;
        drag.moved = true;
        track.classList.add('is-free');
        try { track.setPointerCapture(drag.id); } catch (err) { /* older browsers */ }
      }
      track.scrollLeft = drag.left - dx;
      var dt = e.timeStamp - drag.lastT;
      if (dt > 0) { drag.v = 0.65 * drag.v + 0.35 * ((e.clientX - drag.lastX) / dt); drag.lastX = e.clientX; drag.lastT = e.timeStamp; }
    });
    function drop(e) {
      if (!drag || (e && e.pointerId !== undefined && e.pointerId !== drag.id)) return;
      var d = drag; drag = null;
      if (dragCursor) dragCursor.classList.remove('is-down');
      if (!d.moved) return;
      var v = e && e.timeStamp - d.lastT > 110 ? 0 : d.v;                    // held still before letting go: no throw
      var x = track.scrollLeft, s = stops(), to = s[nearest(s, x - v * 300)];
      if (Math.abs(v) > 0.35 && Math.abs(to - d.left) < 2) {                 // a clear flick moves at least one plate on
        var k = nearest(s, d.left) + (v < 0 ? 1 : -1);
        to = s[clamp(k, 0, n - 1)];
      }
      glide(track, to, clamp(Math.abs(to - x) * 1.2 + 420, 480, 1100), paint);
      var swallow = function (ev) { ev.preventDefault(); ev.stopPropagation(); };
      track.addEventListener('click', swallow, true);
      setTimeout(function () { track.removeEventListener('click', swallow, true); }, 60);
    }
    win.addEventListener('pointerup', drop);
    win.addEventListener('pointercancel', drop);
    track.addEventListener('dragstart', function (e) { e.preventDefault(); });

    // the round "Drag" cursor invites, without a word of instruction
    if (fine && !reduce) {
      if (!dragCursor) { dragCursor = doc.createElement('div'); dragCursor.className = 'drag-cursor'; dragCursor.setAttribute('aria-hidden', 'true'); doc.body.appendChild(dragCursor); }
      track.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { track.classList.add('has-cursor'); dragCursor.classList.add('is-on'); } });
      track.addEventListener('pointerleave', function () { if (!drag) { track.classList.remove('has-cursor'); dragCursor.classList.remove('is-on'); } });
      track.addEventListener('pointermove', function (e) { dragCursor.style.transform = 'translate3d(' + e.clientX + 'px,' + e.clientY + 'px,0)'; }, { passive: true });
      win.addEventListener('pointerup', function (e) {
        var el = doc.elementFromPoint(e.clientX, e.clientY);
        if (!el || !track.contains(el)) { track.classList.remove('has-cursor'); dragCursor.classList.remove('is-on'); }
      });
    }
  });

  /* ---------------------------------------------------------------- 8 reviews: one large quote at a time */
  $$('[data-quotes]').forEach(function (box) {
    var track = $('.quotes-track', box), slides = $$('.quote', box), n = slides.length;
    var now = $('[data-quotes-now]', box), prev = $('[data-quotes-prev]', box), next = $('[data-quotes-next]', box);
    if (!track || !n) return;
    var cur = -1;
    function index() { return clamp(Math.round(track.scrollLeft / Math.max(1, track.clientWidth)), 0, n - 1); }
    function paint(force) {
      var i = index();
      if (i !== cur || force === true) {
        cur = i;
        if (now) now.textContent = pad(i + 1);
        track.style.height = slides[i].offsetHeight + 'px';
      }
      if (prev) prev.disabled = i === 0;
      if (next) next.disabled = i === n - 1;
    }
    function go(i) { glide(track, clamp(i, 0, n - 1) * track.clientWidth, 760, paint); }
    if (prev) prev.addEventListener('click', function () { go(index() - 1); });
    if (next) next.addEventListener('click', function () { go(index() + 1); });
    arrows(track, function () { go(index() - 1); }, function () { go(index() + 1); }, function () { go(0); }, function () { go(n - 1); });
    onScroll(track, paint);
    win.addEventListener('resize', function () { track.scrollLeft = cur * track.clientWidth; paint(true); }, { passive: true });
    if (doc.fonts && doc.fonts.ready && doc.fonts.ready.then) doc.fonts.ready.then(function () { paint(true); });
    paint(true);
  });

  /* ---------------------------------------------------------------- 9 gallery: open a photo large */
  var box = $('dialog.lightbox');
  if (box && box.showModal) {
    $$('.gallery .shot').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = $('img', b), big = $('img', box), cap = $('p', box);
        big.src = im.currentSrc || im.src;
        big.alt = im.alt;
        if (cap) cap.textContent = im.alt;
        box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }
})();
