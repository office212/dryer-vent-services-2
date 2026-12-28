/* EMBER: behaviour. Plain JavaScript, no library.
   Everything on the page stays readable and usable when this file does not run (see style.css: html.js ...).
   There are no loops: animation frames run only while a hand is on a control or a value is still settling. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement, body = doc.body;
  root.classList.add('js');
  var IMG = body.getAttribute('data-img') || '../img/';
  var reduceQ = window.matchMedia('(prefers-reduced-motion: reduce)');
  var hoverQ = window.matchMedia('(hover: hover) and (pointer: fine)');
  var reduce = reduceQ.matches;
  var onChange = function (q, fn) { if (q.addEventListener) q.addEventListener('change', fn); else if (q.addListener) q.addListener(fn); };
  onChange(reduceQ, function () { reduce = reduceQ.matches; });
  var clamp = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var each = function (list, fn) { Array.prototype.forEach.call(list, fn); };

  /* the cooling curve: ember -> glow -> pale -> cool (the same stops as theme.py and --curve in the CSS) */
  var RAMP = [[0, [255, 106, 26]], [0.38, [255, 179, 71]], [0.7, [232, 220, 198]], [1, [127, 200, 217]]];
  function ramp(t) {
    t = clamp(t, 0, 1);
    for (var i = 1; i < RAMP.length; i++) {
      if (t <= RAMP[i][0]) {
        var a = RAMP[i - 1], b = RAMP[i], k = (t - a[0]) / (b[0] - a[0]);
        return 'rgb(' + Math.round(a[1][0] + (b[1][0] - a[1][0]) * k) + ',' + Math.round(a[1][1] + (b[1][1] - a[1][1]) * k) + ',' + Math.round(a[1][2] + (b[1][2] - a[1][2]) * k) + ')';
      }
    }
    return 'rgb(127,200,217)';
  }

  /* ------------------------------------------------------------ header, phone menu, dock */
  var header = doc.querySelector('[data-header]');
  var dock = doc.querySelector('[data-dock]');
  var dockHidden = 0;
  function onScroll() {
    var y = window.scrollY || window.pageYOffset;
    if (header) header.classList.toggle('is-stuck', y > 10);
    if (dock) dock.classList.toggle('is-up', y > 220 && dockHidden === 0);
  }
  window.addEventListener('scroll', onScroll, { passive: true });
  if (dock && 'IntersectionObserver' in window) {
    var seen = [];
    var dockIO = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        var i = seen.indexOf(e.target);
        if (e.isIntersecting && i < 0) seen.push(e.target);
        if (!e.isIntersecting && i >= 0) seen.splice(i, 1);
      });
      dockHidden = seen.length;
      onScroll();
    });
    each(doc.querySelectorAll('[data-dock-hide], .site-footer .footer-base'), function (el) { dockIO.observe(el); });
  }
  onScroll();

  var menuBtn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  if (menuBtn && nav) {
    var word = menuBtn.querySelector('.menu-button-word');
    var others = [doc.querySelector('main'), doc.querySelector('.site-footer'), dock];
    var setMenu = function (open, refocus) {
      menuBtn.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
      root.classList.toggle('menu-open', open);
      if (word) word.textContent = open ? 'Close' : 'Menu';
      others.forEach(function (el) { if (el) { if (open) el.setAttribute('inert', ''); else el.removeAttribute('inert'); } });
      if (header) header.classList.toggle('is-stuck', open || (window.scrollY || 0) > 10);
      if (!open && refocus) menuBtn.focus();
    };
    menuBtn.addEventListener('click', function () { setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menuBtn.getAttribute('aria-expanded') === 'true') setMenu(false, true); });
    nav.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) setMenu(false); });
    onChange(window.matchMedia('(min-width: 1200px)'), function (q) { if (q.matches) setMenu(false); });
    window.addEventListener('pageshow', function (e) { if (e.persisted) setMenu(false); });
  }

  /* ------------------------------------------------------------ the thermal compare (signature) */
  var WORDS = ['Restricted', 'Clearing', 'Clear'];
  var REACH = 0.97;                       // the iris radius at full open, as a share of the view's normalised diagonal

  function Thermo(fig) {
    var view = fig.querySelector('.thermo-view'), track = fig.querySelector('.rail-track'), input = fig.querySelector('.rail-input');
    var state = fig.querySelector('.thermo-state'), count = fig.querySelector('.thermo-count');
    var before = fig.querySelector('.thermo-before'), after = fig.querySelector('.thermo-after');
    if (!view || !track || !input) return;
    var host = fig.closest('[data-heat-host]') || fig;
    var pairs = (fig.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var focus = {};
    (fig.getAttribute('data-focus') || '').split(';').forEach(function (s) { var m = /^(\w+):(\d+),(\d+)$/.exec(s); if (m) focus[m[1]] = [+m[2], +m[3]]; });
    var pos = 0, target = 0, heat = 1, raf = 0, last = 0, trackW = track.clientWidth, word = '', idx = 0;
    var introRaf = 0, introOn = false, played = false, cleared = false;

    function paint() {
      fig.style.setProperty('--pos', pos.toFixed(4));
      fig.style.setProperty('--rail-x', (pos * trackW).toFixed(1) + 'px');
      host.style.setProperty('--heat', heat.toFixed(4));
      var c = ramp(1 - heat);
      host.style.setProperty('--thermal', c);
      if (host !== fig) { fig.style.setProperty('--heat', heat.toFixed(4)); }
      var w = heat > 0.62 ? WORDS[0] : heat > 0.06 ? WORDS[1] : WORDS[2];
      if (w !== word) {
        word = w;
        if (state) state.textContent = w;
        input.setAttribute('aria-valuetext', w);
        host.setAttribute('data-state', w.toLowerCase());
        if (w === WORDS[2] && !cleared) { cleared = true; fig.classList.add('has-cleared'); }
      }
    }
    function frame(now) {
      raf = 0;
      var dt = Math.min(64, now - (last || now)); last = now;
      var kp = 1 - Math.exp(-dt / 70), kh = 1 - Math.exp(-dt / 430);      // the iris is quick, the heat trails
      pos += (target - pos) * kp;
      if (Math.abs(target - pos) < 0.0006) pos = target;
      heat += ((1 - pos) - heat) * kh;
      if (Math.abs((1 - pos) - heat) < 0.0015) heat = 1 - pos;
      paint();
      if (pos !== target || heat !== 1 - pos) raf = window.requestAnimationFrame(frame); else last = 0;
    }
    function go(v, instant) {
      target = clamp(v, 0, 1);
      input.value = String(Math.round(target * 100));
      if (reduce || instant) { pos = target; heat = 1 - pos; paint(); return; }
      if (!raf) raf = window.requestAnimationFrame(frame);
    }
    function stopIntro() { introOn = false; played = true; if (introRaf) { window.cancelAnimationFrame(introRaf); introRaf = 0; } }

    // keyboard: the range input is the real control (arrows, Home, End, Page keys)
    input.addEventListener('input', function () { stopIntro(); go(input.value / 100); });

    // pointer: a mouse takes hold at once; a finger takes hold after a small sideways move, so scrolling still works
    function bind(el, toValue) {
      var id = null, sx = 0, live = false;
      el.addEventListener('pointerdown', function (e) {
        if (e.button || id !== null) return;
        id = e.pointerId; sx = e.clientX; live = e.pointerType === 'mouse';
        try { el.setPointerCapture(id); } catch (err) { /* older browsers */ }
        if (live) { stopIntro(); fig.classList.add('is-held'); go(toValue(e)); e.preventDefault(); }
      });
      el.addEventListener('pointermove', function (e) {
        if (e.pointerId !== id) return;
        if (!live) { if (Math.abs(e.clientX - sx) < 6) return; live = true; stopIntro(); fig.classList.add('is-held'); }
        go(toValue(e));
      });
      var end = function (e) {
        if (e.pointerId !== id) return;
        if (!live && e.type === 'pointerup') { stopIntro(); go(toValue(e)); }
        id = null; live = false; fig.classList.remove('is-held');
      };
      el.addEventListener('pointerup', end);
      el.addEventListener('pointercancel', end);
    }
    bind(track, function (e) { var r = track.getBoundingClientRect(); return (e.clientX - r.left) / r.width; });
    // on the photo the ring follows the pointer: the distance from the middle of the duct is the opening
    bind(view, function (e) {
      var r = view.getBoundingClientRect(), cs = window.getComputedStyle(view);
      var fx = parseFloat(cs.getPropertyValue('--fx')) || 50, fy = parseFloat(cs.getPropertyValue('--fy')) || 44;
      var dx = e.clientX - (r.left + r.width * fx / 100), dy = e.clientY - (r.top + r.height * fy / 100);
      return Math.sqrt(dx * dx + dy * dy) / (REACH * Math.sqrt(r.width * r.width + r.height * r.height) / Math.SQRT2);
    });

    // the 18 real jobs
    function show(n) {
      if (!pairs.length) return;
      idx = (n + pairs.length) % pairs.length;
      var name = pairs[idx], f = focus[name] || [50, 44], left = 2, b = new Image(), a = new Image();
      fig.classList.add('is-loading');
      var done = function () {
        if (--left > 0 || pairs[idx] !== name) return;
        before.src = b.src; after.src = a.src;
        before.alt = 'Before, job ' + (idx + 1); after.alt = 'After, job ' + (idx + 1);
        view.style.setProperty('--fx', f[0] + '%'); view.style.setProperty('--fy', f[1] + '%');
        fig.classList.remove('is-loading');
        go(0, true);
        window.setTimeout(function () { if (pairs[idx] === name && target === 0) go(0.3); }, 380);
      };
      b.onload = a.onload = b.onerror = a.onerror = done;
      b.src = IMG + name + '-before.webp'; a.src = IMG + name + '-after.webp';
      if (count) count.textContent = 'Job ' + (idx + 1) + ' of ' + pairs.length;
    }
    var prev = fig.querySelector('.thermo-prev'), next = fig.querySelector('.thermo-next');
    if (prev) prev.addEventListener('click', function () { stopIntro(); show(idx - 1); });
    if (next) next.addEventListener('click', function () { stopIntro(); show(idx + 1); });

    if ('ResizeObserver' in window) new ResizeObserver(function () { trackW = track.clientWidth; paint(); }).observe(track);
    else window.addEventListener('resize', function () { trackW = track.clientWidth; paint(); });

    // once, on load, slowly, part of the way: an invitation. Any touch cancels it.
    function intro() {
      if (played || introOn) return;
      introOn = true;
      var t0 = 0, D = 2700;
      var step = function (now) {
        if (!introOn) return;
        if (!t0) t0 = now;
        var t = (now - t0) / D, v;
        if (t >= 1) { go(0.3); stopIntro(); return; }
        if (t < 0.68) { var u = t / 0.68; v = 0.36 * (u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2); }
        else { var s = (t - 0.68) / 0.32; v = 0.36 - 0.06 * (1 - Math.pow(1 - s, 3)); }
        go(v);
        introRaf = window.requestAnimationFrame(step);
      };
      introRaf = window.requestAnimationFrame(step);
    }
    function arm() {
      if (reduce) { played = true; go(0.5, true); return; }
      if (!('IntersectionObserver' in window)) { window.setTimeout(intro, 700); return; }
      var io = new IntersectionObserver(function (es) {
        if (es[0].isIntersecting && !doc.hidden) { io.disconnect(); window.setTimeout(intro, 650); }
      }, { threshold: 0.35 });
      io.observe(view);
      doc.addEventListener('visibilitychange', function () { if (!doc.hidden && !played && !introOn) { io.disconnect(); io.observe(view); } });
    }

    go(0, true);
    if (fig.hasAttribute('data-intro')) { if (doc.readyState === 'complete') arm(); else window.addEventListener('load', arm); }
    else if (reduce) go(0.5, true);
    else if ('IntersectionObserver' in window) {
      // elsewhere it opens part of the way when it first comes into view
      var io2 = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io2.disconnect(); if (!played) { played = true; go(0.3); } } }, { threshold: 0.5 });
      io2.observe(view);
    }
    doc.addEventListener('visibilitychange', function () { if (doc.hidden && raf) { window.cancelAnimationFrame(raf); raf = 0; last = 0; } else if (!doc.hidden && (pos !== target || heat !== 1 - pos) && !raf) raf = window.requestAnimationFrame(frame); });
  }
  each(doc.querySelectorAll('[data-thermo]'), Thermo);

  /* ------------------------------------------------------------ burner rows: one row open, it follows pointer and focus */
  each(doc.querySelectorAll('[data-burners]'), function (list) {
    var rows = list.querySelectorAll('.burner');
    if (!list.querySelector('.burner-more')) return;
    var tap = list.classList.contains('burners--tap');
    function open(row) {
      each(rows, function (r) {
        var on = r === row, t = r.querySelector('.burner-toggle');
        r.classList.toggle('is-on', on);
        if (on) r.classList.add('was-on');
        if (t) t.setAttribute('aria-expanded', String(on));
      });
    }
    each(rows, function (row) {
      if (row.classList.contains('is-on')) { row.classList.add('was-on'); var t0 = row.querySelector('.burner-toggle'); if (t0) t0.setAttribute('aria-expanded', 'true'); }
      row.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && hoverQ.matches) open(row); });
      row.addEventListener('focusin', function () { if (hoverQ.matches) open(row); });
      var t = row.querySelector('.burner-toggle');
      if (t && tap) t.addEventListener('click', function () { open(row.classList.contains('is-on') ? null : row); });
    });
  });

  /* ------------------------------------------------------------ the quote stage: one review at a time */
  each(doc.querySelectorAll('[data-stage]'), function (stage) {
    var list = stage.querySelector('.stage-list'), items = stage.querySelectorAll('.quote'), n = items.length, i = 0, busy = false;
    var count = stage.querySelector('.stage-count'), ticks = stage.querySelectorAll('.stage-ticks i');
    if (!list || n < 2) return;
    list.setAttribute('aria-live', 'polite');
    function measure() {
      list.classList.add('is-measuring');
      var h = 0;
      each(items, function (it) { h = Math.max(h, it.offsetHeight); });
      list.classList.remove('is-measuring');
      list.style.minHeight = h + 'px';
    }
    function mark() {
      if (count) count.textContent = (i + 1) + ' / ' + n;
      each(ticks, function (t, k) { t.classList.toggle('is-on', k === i); });
    }
    function show(k, dir) {
      if (busy) return;
      var old = items[i];
      i = (k + n) % n;
      var cur = items[i];
      if (cur === old) return;
      var swap = function () {
        old.classList.remove('is-on'); cur.classList.add('is-on'); busy = false;
        if (!reduce && cur.animate) cur.animate([{ opacity: 0, transform: 'translate3d(' + (dir * 22) + 'px,0,0)' }, { opacity: 1, transform: 'none' }], { duration: 760, easing: 'cubic-bezier(.2,.7,.2,1)' });
      };
      mark();
      if (reduce || !old.animate) { swap(); return; }
      busy = true;
      var out = old.animate([{ opacity: 1, transform: 'none' }, { opacity: 0, transform: 'translate3d(' + (-dir * 14) + 'px,0,0)' }], { duration: 200, easing: 'ease-in' });
      out.onfinish = swap; out.oncancel = swap;
    }
    var p = stage.querySelector('.stage-prev'), nx = stage.querySelector('.stage-next');
    if (p) p.addEventListener('click', function () { show(i - 1, -1); });
    if (nx) nx.addEventListener('click', function () { show(i + 1, 1); });
    stage.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { show(i + 1, 1); e.preventDefault(); }
      else if (e.key === 'ArrowLeft') { show(i - 1, -1); e.preventDefault(); }
    });
    // drag with a mouse, swipe with a finger
    var id = null, sx = 0, dx = 0;
    list.addEventListener('pointerdown', function (e) { if (e.button || id !== null) return; id = e.pointerId; sx = e.clientX; dx = 0; });
    list.addEventListener('pointermove', function (e) {
      if (e.pointerId !== id) return;
      dx = e.clientX - sx;
      if (Math.abs(dx) > 6 && !stage.classList.contains('is-held')) { stage.classList.add('is-held'); try { list.setPointerCapture(id); } catch (err) { /* fine */ } }
      if (stage.classList.contains('is-held') && !reduce) { list.style.transform = 'translate3d(' + (dx * 0.35).toFixed(1) + 'px,0,0)'; list.style.opacity = String(clamp(1 - Math.abs(dx) / 420, 0.35, 1)); }
    });
    var end = function (e) {
      if (e.pointerId !== id) return;
      id = null;
      var held = stage.classList.contains('is-held');
      stage.classList.remove('is-held');
      list.style.transform = ''; list.style.opacity = '';
      if (held && e.type === 'pointerup' && Math.abs(dx) > 48) show(dx < 0 ? i + 1 : i - 1, dx < 0 ? 1 : -1);
    };
    list.addEventListener('pointerup', end);
    list.addEventListener('pointercancel', end);
    list.addEventListener('dragstart', function (e) { e.preventDefault(); });
    measure(); mark();
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(measure);
    var rt = 0;
    window.addEventListener('resize', function () { window.clearTimeout(rt); rt = window.setTimeout(measure, 160); });
  });

  /* ------------------------------------------------------------ the pointer light (mouse only) */
  var lx = 0, ly = 0, lt = null, lraf = 0;
  function light() {
    lraf = 0;
    var el = lt && lt.closest ? lt.closest('.lit, .burner, [data-heat-text]') : null;
    if (!el) return;
    var r = el.getBoundingClientRect();
    el.style.setProperty('--mx', (lx - r.left).toFixed(0) + 'px');
    el.style.setProperty('--my', (ly - r.top).toFixed(0) + 'px');
  }
  doc.addEventListener('pointermove', function (e) {
    if (e.pointerType !== 'mouse' || !hoverQ.matches) return;
    lx = e.clientX; ly = e.clientY; lt = e.target;
    if (!lraf) lraf = window.requestAnimationFrame(light);
  }, { passive: true });
  each(doc.querySelectorAll('[data-heat-text]'), function (el) {
    el.addEventListener('pointerleave', function () { el.style.setProperty('--mx', '-999px'); });
  });

  /* ------------------------------------------------------------ things that glow in once */
  var rv = doc.querySelectorAll('.rv, [data-heatline]');
  if (reduce || !('IntersectionObserver' in window)) each(rv, function (el) { el.classList.add('in'); });
  else {
    var rio = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); rio.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -7% 0px', threshold: 0.01 });
    each(rv, function (el) { rio.observe(el); });
  }

  /* ------------------------------------------------------------ gallery: open a photo large */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) {
    each(doc.querySelectorAll('.gallery .shot'), function (b) {
      b.addEventListener('click', function () {
        var im = b.querySelector('img');
        box.querySelector('img').src = im.currentSrc || im.src;
        box.querySelector('img').alt = im.alt;
        box.querySelector('p').textContent = im.alt;
        box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }
})();
