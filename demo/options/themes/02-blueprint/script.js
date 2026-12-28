/* 02 · BLUEPRINT: phone menu, the keyed drawing, the job register, rules that draw in. No library.
   Everything is readable and linked without this file. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var all = function (s, el) { return Array.prototype.slice.call((el || doc).querySelectorAll(s)); };
  var one = function (s, el) { return (el || doc).querySelector(s); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var phone = window.matchMedia('(max-width: 759px)');
  var IMG = doc.body.getAttribute('data-img') || '../img/';

  function onSeen(el, fn, margin) {
    if (!('IntersectionObserver' in window)) { fn(); return; }
    var io = new IntersectionObserver(function (es) {
      if (es.some(function (e) { return e.isIntersecting; })) { io.disconnect(); fn(); }
    }, { rootMargin: margin || '0px 0px -12% 0px' });
    io.observe(el);
  }

  /* ------------------------------------------------ phone menu */
  (function () {
    var btn = one('.menu-button'), nav = doc.getElementById('site-nav'), head = one('.site-header');
    if (!btn || !nav) return;
    var label = one('.menu-label', btn), small = window.matchMedia('(max-width: 1099px)');
    var rest = all('main, footer, .skip');
    all('.nav-list li', nav).forEach(function (li, i) { li.style.setProperty('--n', i); });
    function set(open, focus) {
      btn.setAttribute('aria-expanded', String(open));
      label.textContent = open ? 'Close' : 'Menu';
      nav.classList.toggle('open', open);
      root.classList.toggle('menu-open', open);
      rest.forEach(function (el) { el.inert = open; });
      if (focus) btn.focus();
    }
    btn.addEventListener('click', function () { set(btn.getAttribute('aria-expanded') !== 'true'); });
    head.addEventListener('keydown', function (e) {
      if (!nav.classList.contains('open')) return;
      if (e.key === 'Escape') { set(false, true); return; }
      if (e.key !== 'Tab') return;
      var f = all('a[href], button', head).filter(function (el) { return el.offsetParent !== null; });
      var vis = f.map(function (el) { return { el: el, r: el.getBoundingClientRect() }; }).sort(function (a, b) { return a.r.top - b.r.top || a.r.left - b.r.left; });
      var i = vis.findIndex(function (v) { return v.el === doc.activeElement; });
      e.preventDefault();
      vis[(i + (e.shiftKey ? -1 : 1) + vis.length) % vis.length].el.focus();
    });
    small.addEventListener('change', function () { set(false); });
  })();

  /* ------------------------------------------------ the keyed drawing */
  all('[data-dwg]').forEach(function (dwg) {
    var stage = one('.dwg-stage', dwg), balloons = all('.balloon', dwg), cards = all('.legend-card', dwg);
    var track = one('.legend-track', dwg), count = one('.legend-count b', dwg), cross = all('.dwg-cross i', dwg);
    var N = cards.length, active = 0, touring = false, tourTimer = 0, holdScroll = 0;

    function select(k, how) {               // how: '' set quietly · 'user' · 'scroll' (the cards were swiped)
      if (k === active) return;
      active = k;
      dwg.setAttribute('data-active', k);
      balloons.forEach(function (b, i) {
        b.setAttribute('aria-pressed', String(i + 1 === k));
        b.tabIndex = i + 1 === k ? 0 : -1;
      });
      cards.forEach(function (c, i) { c.classList.toggle('on', i + 1 === k); });
      count.textContent = k;
      if (how !== 'scroll' && phone.matches) {
        holdScroll = Date.now() + 700;
        track.scrollTo({ left: cards[k - 1].offsetLeft - cards[0].offsetLeft, behavior: reduce.matches || how === '' ? 'auto' : 'smooth' });
      }
    }
    function stopTour() {
      touring = false; clearTimeout(tourTimer);
      track.setAttribute('aria-live', 'polite');
    }
    function user(k) { stopTour(); select((k - 1 + N) % N + 1, 'user'); }

    balloons.forEach(function (b, i) {
      b.style.setProperty('--n', i);
      b.addEventListener('click', function () { user(i + 1); });
      b.addEventListener('focus', function () { if (b.matches(':focus-visible')) user(i + 1); });
      b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') user(i + 1); });
      b.addEventListener('keydown', function (e) {
        var to = { ArrowRight: i + 1, ArrowDown: i + 1, ArrowLeft: i - 1, ArrowUp: i - 1, Home: 0, End: N - 1 }[e.key];
        if (to === undefined) return;
        e.preventDefault();
        to = (to + N) % N;
        user(to + 1); balloons[to].focus();
      });
    });
    one('.dwg-keys', dwg).setAttribute('role', 'group');
    all('.hit', dwg).forEach(function (h) {
      var k = +h.getAttribute('data-key');
      h.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') user(k); });
      h.addEventListener('click', function () { user(k); });
    });
    one('.legend-prev', dwg).addEventListener('click', function () { user(active - 1); });
    one('.legend-next', dwg).addEventListener('click', function () { user(active + 1); });
    track.addEventListener('pointerdown', stopTour);
    track.addEventListener('scroll', function () {
      if (!phone.matches || Date.now() < holdScroll) return;
      var x = track.scrollLeft, best = 0, d = 1e9;
      cards.forEach(function (c, i) { var m = Math.abs(c.offsetLeft - cards[0].offsetLeft - x); if (m < d) { d = m; best = i; } });
      if (x >= track.scrollWidth - track.clientWidth - 4) best = N - 1;
      select(best + 1, 'scroll');
    }, { passive: true });
    select(1, '');

    // the drafting crosshair, over the drawing only
    stage.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var r = stage.getBoundingClientRect();
      stage.classList.add('aim');
      cross[0].style.transform = 'translateY(' + (e.clientY - r.top) + 'px)';
      cross[1].style.transform = 'translateX(' + (e.clientX - r.left) + 'px)';
    });
    stage.addEventListener('pointerleave', function () { stage.classList.remove('aim'); });

    // airflow: small chevrons that travel along the duct
    var streams = [], raf = 0, seen = true, flowing = false, t0 = 0, clock = 0;
    function measure() {
      streams = [];
      all('.dwg-svg', dwg).forEach(function (svg) {
        if (getComputedStyle(svg).display === 'none') return;
        all('.flow', svg).forEach(function (p) {
          var len = p.getTotalLength(), pts = [], n = Math.ceil(len / 3);
          for (var i = 0; i <= n; i++) {
            var a = p.getPointAtLength(len * i / n), b = p.getPointAtLength(Math.min(len, len * i / n + 1)), c = p.getPointAtLength(Math.max(0, len * i / n - 1));
            pts.push([a.x.toFixed(1), a.y.toFixed(1), (Math.atan2(b.y - c.y, b.x - c.x) * 57.296).toFixed(0)]);
          }
          streams.push({ len: len, pts: pts, marks: all('.chev', p.nextElementSibling) });
        });
      });
    }
    function place(sec) {
      streams.forEach(function (s) {
        s.marks.forEach(function (m, i) {
          var f = (sec * 46 / s.len + i / s.marks.length) % 1, q = s.pts[Math.round(f * (s.pts.length - 1))];
          m.setAttribute('transform', 'translate(' + q[0] + ' ' + q[1] + ') rotate(' + q[2] + ')');
          m.setAttribute('opacity', Math.min(1, f * 9, (1 - f) * 9).toFixed(2));
        });
      });
    }
    function tick(t) {
      raf = 0;
      if (!flowing || !seen || doc.hidden || reduce.matches) return;
      clock += Math.min(60, t - (t0 || t)) / 1000; t0 = t;
      place(clock);
      raf = requestAnimationFrame(tick);
    }
    function wake() { t0 = 0; if (!raf) raf = requestAnimationFrame(tick); }
    function hideFlow(h) { all('.chevs', dwg).forEach(function (g) { g.style.opacity = h ? 0 : 1; }); }
    function startFlow() { flowing = true; measure(); place(clock); hideFlow(false); wake(); }
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { seen = es[es.length - 1].isIntersecting; if (seen) wake(); }).observe(stage);
    doc.addEventListener('visibilitychange', wake);
    phone.addEventListener('change', function () { if (flowing) startFlow(); });
    reduce.addEventListener('change', wake);

    // once: the key steps through the six parts
    function tour(k) {
      if (!touring) return;
      if (!seen || doc.hidden) { tourTimer = setTimeout(function () { tour(k); }, 600); return; }
      select(k > N ? 1 : k, 'tour');
      if (k <= N) tourTimer = setTimeout(function () { tour(k + 1); }, 1150); else stopTour();
    }

    if (reduce.matches) { startFlow(); stopTour(); return; }
    dwg.classList.add('draw'); hideFlow(true);
    onSeen(stage, function () {
      requestAnimationFrame(function () { dwg.classList.add('live'); });
      touring = true;
      setTimeout(function () {                // the sheet is drawn: hand over to the airflow and the tour
        dwg.classList.remove('draw', 'live');
        startFlow();
        if (touring) tourTimer = setTimeout(function () { tour(2); }, 900);
      }, 2550);
    }, '0px');
  });

  /* ------------------------------------------------ lines draw in when they enter the screen */
  if (!reduce.matches && 'IntersectionObserver' in window) {
    [['.dt', 'rule'], ['.dim', 'dim']].forEach(function (p) {
      all(p[0]).forEach(function (el) {
        if (el.getBoundingClientRect().top < innerHeight) return;
        el.classList.add(p[1] + '-wait');
        onSeen(el, function () { el.classList.add(p[1] + '-in'); el.classList.remove(p[1] + '-wait'); });
      });
    });
    all('.detail-dwg').forEach(function (el, i) {
      if (el.getBoundingClientRect().top < innerHeight) return;
      el.classList.add('draw');
      onSeen(el, function () { el.classList.add('live'); setTimeout(function () { el.classList.remove('draw', 'live'); }, 2200); }, '0px 0px -18% 0px');
    });
  }

  /* ------------------------------------------------ as found / as left: the job register */
  all('.ba').forEach(function (ba) {
    var pairs = (ba.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var before = one('[data-ba="before"]', ba), after = one('[data-ba="after"]', ba);
    var cells = all('.ba-cell', ba), num = one('.ba-count b', ba), cur = 0, run = 0;
    function two(n) { return (n < 10 ? '0' : '') + n; }
    function load(src) { var im = new Image(); im.src = src; return im.decode ? im.decode().catch(function () {}) : Promise.resolve(); }
    function show(n) {
      n = (n + pairs.length) % pairs.length;
      if (n === cur) return;
      cur = n;
      var mine = ++run, b = IMG + pairs[n] + '-before.webp', a = IMG + pairs[n] + '-after.webp';
      cells.forEach(function (c, i) { c.setAttribute('aria-pressed', String(i === n)); });
      num.textContent = two(n + 1);
      Promise.all([load(b), load(a)]).then(function () {
        if (mine !== run) return;
        [[before, b], [after, a]].forEach(function (p, i) {
          p[0].src = p[1];
          if (!reduce.matches && p[0].animate) p[0].animate([{ clipPath: 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0 0)' }], { duration: 420, delay: i * 140, easing: 'cubic-bezier(.6,.1,.3,1)', fill: 'backwards' });
        });
        load(IMG + pairs[(n + 1) % pairs.length] + '-before.webp'); load(IMG + pairs[(n + 1) % pairs.length] + '-after.webp');
      });
    }
    cells.forEach(function (c, i) {
      c.addEventListener('click', function () { show(i); });
      c.addEventListener('keydown', function (e) {
        var to = { ArrowRight: i + 1, ArrowLeft: i - 1, ArrowDown: i + 6, ArrowUp: i - 6 }[e.key];
        if (to === undefined || to < 0 || to >= cells.length) return;
        e.preventDefault(); show(to); cells[to].focus();
      });
    });
    one('.ba-prev', ba).addEventListener('click', function () { show(cur - 1); });
    one('.ba-next', ba).addEventListener('click', function () { show(cur + 1); });
    var prints = one('.ba-prints', ba), x0 = null;
    prints.addEventListener('touchstart', function (e) { x0 = e.touches[0].clientX; }, { passive: true });
    prints.addEventListener('touchend', function (e) {
      if (x0 === null) return;
      var dx = e.changedTouches[0].clientX - x0; x0 = null;
      if (Math.abs(dx) > 45) show(cur + (dx < 0 ? 1 : -1));
    }, { passive: true });
  });

  /* ------------------------------------------------ gallery: open a photo large */
  var box = one('dialog.lightbox');
  if (box && box.showModal) {
    all('.gallery .shot').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = one('img', b), big = one('img', box);
        big.src = im.currentSrc || im.src; big.alt = im.alt;
        one('p', box).textContent = im.alt;
        box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }
})();
