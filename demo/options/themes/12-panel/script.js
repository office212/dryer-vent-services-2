/* 12 · PANEL: the behaviour of the controls. Plain JavaScript, no libraries.
   Every control already works from native inputs and CSS (radios, a checkbox, <details>); this file adds the feel:
   turning the dial with a pointer, the settle, the display refresh, the job and review steppers, the lamp sequence.
   Nothing here loops, so there is nothing to pause off screen; the one timed sequence waits until it is on screen. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var img = doc.body.getAttribute('data-img') || '../img/';       // the photo folder, right for the current page depth
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  function mod(a, n) { return ((a % n) + n) % n; }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function each(list, fn) { Array.prototype.forEach.call(list, fn); }

  // A display blinks once when its text changes.
  function refresh(lcd) {
    if (reduce || !lcd) return;
    lcd.classList.remove('is-refresh');
    void lcd.offsetWidth;
    lcd.classList.add('is-refresh');
  }

  // A sideways swipe on a touch screen: used by the photo window and the review display.
  function swipe(el, fn) {
    var s = null;
    el.addEventListener('pointerdown', function (e) { s = e.pointerType === 'mouse' ? null : { x: e.clientX, y: e.clientY }; });
    el.addEventListener('pointerup', function (e) {
      if (!s) return;
      var dx = e.clientX - s.x, dy = e.clientY - s.y;
      s = null;
      if (Math.abs(dx) > 36 && Math.abs(dx) > Math.abs(dy) * 1.5) { el.setAttribute('data-swiped', '1'); fn(dx < 0 ? 1 : -1); }
    });
    el.addEventListener('pointercancel', function () { s = null; });
  }

  /* ---------------------------------------------------------------- menu (the keypad sheet) */
  var menuKey = doc.querySelector('.menu-key'), nav = doc.getElementById('site-nav');
  if (menuKey && nav) {
    var menuLabel = menuKey.querySelector('span');
    var behind = doc.querySelectorAll('main, .site-footer');
    var setMenu = function (open) {
      menuKey.setAttribute('aria-expanded', String(open));
      root.classList.toggle('menu-open', open);
      if (menuLabel) menuLabel.textContent = open ? 'Close' : 'Menu';
      each(behind, function (el) { el.inert = open; });
    };
    menuKey.addEventListener('click', function () { setMenu(menuKey.getAttribute('aria-expanded') !== 'true'); });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && root.classList.contains('menu-open')) { setMenu(false); menuKey.focus(); }
    });
    nav.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) setMenu(false); });
    if (window.matchMedia) {
      var wide = window.matchMedia('(min-width: 1240px)');
      var onWide = function () { if (wide.matches) setMenu(false); };
      if (wide.addEventListener) wide.addEventListener('change', onWide); else if (wide.addListener) wide.addListener(onWide);
    }
  }

  /* ---------------------------------------------------------------- the service selector (the dial) */
  var sel = doc.querySelector('.selector');
  if (sel) (function () {
    var radios = Array.prototype.slice.call(sel.querySelectorAll('.sel-in'));
    var dial = sel.querySelector('.dial'), knob = sel.querySelector('.knob'), turn = sel.querySelector('.knob-turn'), lcd = sel.querySelector('.lcd');
    var n = radios.length;
    if (!n || !dial || !knob) return;
    var step = 360 / n;
    var idx = 0;
    radios.forEach(function (r, i) { if (r.checked) idx = i; });
    var angle = idx * step;       // where the knob rests. Unbounded, so it can always take the short way round.
    var drag = null, used = false, nudge = null;

    function show(a, live) {
      knob.classList.toggle('is-live', !!live);
      knob.style.setProperty('--a', a.toFixed(2) + 'deg');
    }
    function pick(i, feel) {
      i = mod(i, n);
      if (i === idx) return;
      idx = i;
      radios[i].checked = true;
      refresh(lcd);
      if (feel && navigator.vibrate) { try { navigator.vibrate(8); } catch (err) { /* not allowed: fine */ } }
    }
    function rest(i) {                       // settle on detent i, the short way round
      angle += mod(i * step - angle + 180, 360) - 180;
      show(angle, false);
    }
    // The detents are felt: near a detent the knob lags behind the hand, between two it hurries.
    function pull(a) {
      var near = Math.round(a / step) * step, d = a - near, half = step / 2;
      return near + (d < 0 ? -1 : 1) * half * Math.pow(Math.abs(d) / half, 1.7);
    }
    function where(e) {
      var r = dial.getBoundingClientRect(), x = e.clientX - (r.left + r.width / 2), y = e.clientY - (r.top + r.height / 2);
      return { a: Math.atan2(y, x) * 180 / Math.PI, d: Math.sqrt(x * x + y * y), r: r.width / 2 };
    }
    function stopNudge() { used = true; if (nudge) { try { nudge.cancel(); } catch (err) { /* already over */ } nudge = null; } }

    show(angle, true);

    // labels and arrow keys: the radio changes first, the knob follows
    radios.forEach(function (r, i) {
      r.addEventListener('change', function () {
        if (!r.checked) return;
        stopNudge();
        if (i !== idx) { idx = i; refresh(lcd); }
        rest(i);
      });
    });

    // turning by hand
    knob.addEventListener('pointerdown', function (e) {
      if (e.button) return;
      e.preventDefault();
      stopNudge();
      try { knob.setPointerCapture(e.pointerId); } catch (err) { /* older browsers */ }
      var p = where(e);
      drag = { id: e.pointerId, last: p.a, raw: angle, moved: 0, dead: p.d < 14 };
      knob.classList.add('is-grabbed');
    });
    knob.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      var p = where(e);
      if (p.d < 14) { drag.dead = true; return; }             // the very centre has no direction
      if (drag.dead) { drag.dead = false; drag.last = p.a; return; }
      var d = mod(p.a - drag.last + 180, 360) - 180;
      drag.last = p.a;
      drag.raw += d;
      drag.moved += Math.abs(d);
      if (drag.moved < 2) return;
      show(pull(drag.raw), true);
      pick(Math.round(drag.raw / step), true);
    });
    function release(e) {
      if (!drag || (e && e.pointerId !== undefined && e.pointerId !== drag.id)) return;
      var d = drag;
      drag = null;
      knob.classList.remove('is-grabbed');
      if (d.moved < 2) {
        if (e && e.type === 'pointerup') { angle = Math.round(angle / step) * step + step; pick(Math.round(angle / step), true); }   // a tap steps one detent on
      } else {
        angle = Math.round(d.raw / step) * step;
        pick(Math.round(angle / step), false);
      }
      show(angle, false);
    }
    knob.addEventListener('pointerup', release);
    knob.addEventListener('pointercancel', release);
    knob.addEventListener('lostpointercapture', release);
    knob.addEventListener('dragstart', function (e) { e.preventDefault(); });

    // a click on the scale ring jumps to that detent
    dial.addEventListener('click', function (e) {
      if (e.target.closest && e.target.closest('.knob')) return;
      var p = where(e);
      if (p.d > p.r) return;
      stopNudge();
      var i = mod(Math.round((p.a + 90) / step), n);
      pick(i, true);
      rest(i);
    });

    // one small nudge says "this turns" (never with reduce motion, never after the visitor has touched it)
    if (!reduce && turn && turn.animate) {
      setTimeout(function () {
        if (used || drag) return;
        var r = dial.getBoundingClientRect();
        if (r.bottom < 40 || r.top > window.innerHeight - 40) return;
        var a = angle;
        nudge = turn.animate([
          { transform: 'rotate(' + a + 'deg)' },
          { transform: 'rotate(' + (a + 17) + 'deg)', offset: .36 },
          { transform: 'rotate(' + (a - 3) + 'deg)', offset: .74 },
          { transform: 'rotate(' + a + 'deg)' }
        ], { duration: 640, easing: 'cubic-bezier(.3,.7,.2,1)' });
        nudge.onfinish = function () { nudge = null; };
      }, 1500);
    }
  })();

  /* ---------------------------------------------------------------- before / after: the photo window */
  each(doc.querySelectorAll('.ba'), function (ba) {
    var pairs = (ba.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var inp = ba.querySelector('.ba-in'), win = ba.querySelector('.ba-window');
    var before = ba.querySelector('.ba-before'), after = ba.querySelector('.ba-after'), num = ba.querySelector('.ba-n');
    if (!before || !after) return;
    var first = [before.alt, after.alt];
    var i = 0, token = 0;

    function sync() { ba.classList.toggle('is-after', !!(inp && inp.checked)); }
    function flip(to) {
      if (!inp) return;
      inp.checked = to === undefined ? !inp.checked : to;
      sync();
    }
    if (inp) {
      inp.addEventListener('change', sync);
      inp.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowRight') { flip(true); e.preventDefault(); } else if (e.key === 'ArrowLeft') { flip(false); e.preventDefault(); }
      });
      sync();
    }
    function load(src, cb) { var im = new Image(); im.onload = im.onerror = cb; im.src = src; }
    function show(k) {
      i = mod(k, pairs.length);
      var b = img + pairs[i] + '-before.webp', a = img + pairs[i] + '-after.webp', t = ++token, left = 2;
      var done = function () {
        if (--left || t !== token) return;
        before.src = b;
        after.src = a;
        before.alt = i ? 'Before photo, job ' + (i + 1) + ' of ' + pairs.length : first[0];
        after.alt = i ? 'After photo, job ' + (i + 1) + ' of ' + pairs.length : first[1];
        var nx = pairs[mod(i + 1, pairs.length)];           // warm the next job
        load(img + nx + '-before.webp', function () {});
        load(img + nx + '-after.webp', function () {});
      };
      load(b, done);
      load(a, done);
      if (num) num.textContent = pad(i + 1);
    }
    var p = ba.querySelector('.ba-prev'), nx = ba.querySelector('.ba-next');
    if (pairs.length > 1) {
      if (p) p.addEventListener('click', function () { show(i - 1); });
      if (nx) nx.addEventListener('click', function () { show(i + 1); });
    }
    if (win) {
      if (pairs.length > 1) swipe(win, function (dir) { show(i + dir); });
      win.addEventListener('click', function () {
        if (win.getAttribute('data-swiped')) { win.removeAttribute('data-swiped'); return; }
        flip();
      });
    }
  });

  /* ---------------------------------------------------------------- reviews: one at a time on the display */
  each(doc.querySelectorAll('[data-stepper]'), function (box) {
    var items = Array.prototype.slice.call(box.querySelectorAll('.review'));
    var list = box.querySelector('.review-list'), lcd = box.querySelector('.lcd'), num = box.querySelector('.step-n');
    if (items.length < 2 || !list) return;
    var i = 0, lastW = 0;
    function show(k, quiet) {
      i = mod(k, items.length);
      items.forEach(function (it, j) { it.classList.toggle('is-current', j === i); });
      if (num) num.textContent = pad(i + 1);
      if (!quiet) refresh(lcd);
    }
    function measure() {                    // the display keeps the height of the longest review, so nothing jumps
      var w = list.clientWidth;
      if (w === lastW) return;
      lastW = w;
      list.style.minHeight = '';
      var h = 0;
      items.forEach(function (it) { it.classList.add('is-current'); h = Math.max(h, it.offsetHeight); it.classList.remove('is-current'); });
      list.style.minHeight = h + 'px';
      show(i, true);
    }
    box.classList.add('is-stepped');
    measure();
    show(0, true);
    var p = box.querySelector('.step-prev'), nx = box.querySelector('.step-next');
    if (p) p.addEventListener('click', function () { show(i - 1); });
    if (nx) nx.addEventListener('click', function () { show(i + 1); });
    if (lcd) swipe(lcd, function (dir) { show(i + dir); });
    var rt;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(measure, 150); });
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(function () { lastW = 0; measure(); });
  });

  /* ---------------------------------------------------------------- the rail: lamps light in order, once, when on screen */
  var rails = doc.querySelectorAll('.rail[data-seq]');
  if (rails.length) {
    if (reduce || !('IntersectionObserver' in window)) each(rails, function (r) { r.classList.add('is-run'); });
    else {
      var io = new IntersectionObserver(function (entries) {
        entries.forEach(function (en) {
          if (!en.isIntersecting) return;
          en.target.classList.add('is-run');
          io.unobserve(en.target);
        });
      }, { threshold: .3 });
      each(rails, function (r) { io.observe(r); });
    }
  }

  /* ---------------------------------------------------------------- gallery: open a photo large */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) each(doc.querySelectorAll('.gallery .shot'), function (b) {
    b.addEventListener('click', function () {
      var im = b.querySelector('img'), big = box.querySelector('img');
      big.src = im.currentSrc || im.src;
      big.alt = im.alt;
      box.querySelector('p').textContent = im.alt;
      box.showModal();
    });
  });
  if (box) box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
})();
