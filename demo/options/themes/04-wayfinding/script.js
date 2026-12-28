/* 04 · WAYFINDING: behaviour.
   Everything on the page stays readable and usable when this file does not run (see DESIGN.md, "No JavaScript").
   Motion language: flaps flip, markers slide along lines, posters and signs roll, arrows nudge. */
(function () {
  'use strict';
  var doc = document, win = window, root = doc.documentElement;
  var imgBase = doc.body.getAttribute('data-img') || '../img/';   // the photo folder, right for the current page depth
  var mqReduce = win.matchMedia ? win.matchMedia('(prefers-reduced-motion: reduce)') : { matches: false };
  var reduce = mqReduce.matches;
  if (mqReduce.addEventListener) mqReduce.addEventListener('change', function () { reduce = mqReduce.matches; });
  var canAnimate = typeof Element !== 'undefined' && !!Element.prototype.animate;
  var EASE = 'cubic-bezier(.3,0,.15,1)';

  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function el(tag, cls) { var e = doc.createElement(tag); if (cls) e.className = cls; return e; }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function onScreen(target, cb, margin) {
    if (!('IntersectionObserver' in win)) { cb(true); return; }
    new IntersectionObserver(function (es) { es.forEach(function (e) { cb(e.isIntersecting); }); }, { rootMargin: margin || '0px', threshold: 0.2 }).observe(target);
  }

  /* ---------------------------------------------------------------- the hanging logo plate folds into the band */
  (function () {
    var on = false;
    function set() { var s = win.scrollY > 40; if (s !== on) { on = s; root.classList.toggle('is-scrolled', s); } }
    win.addEventListener('scroll', set, { passive: true });
    set();
  })();

  /* ---------------------------------------------------------------- phone directory (the menu sign) */
  (function () {
    var btn = $('.hdr-menu'), nav = $('#site-nav');
    if (!btn || !nav) return;
    var txt = $('.hdr-menu-txt', btn), rest = $$('main, footer');
    function set(open) {
      btn.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('is-open', open);
      root.classList.toggle('menu-open', open);
      if (txt) txt.textContent = open ? 'Close' : 'Menu';
      rest.forEach(function (r) { r.inert = open; });
    }
    btn.addEventListener('click', function () {
      var open = btn.getAttribute('aria-expanded') !== 'true';
      set(open);
      if (open) { var first = $('a', nav); if (first) first.focus({ preventScroll: true }); }
    });
    nav.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) set(false); });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && btn.getAttribute('aria-expanded') === 'true') { set(false); btn.focus(); }
    });
    if (win.matchMedia) {
      var wide = win.matchMedia('(min-width: 1120px)');
      if (wide.addEventListener) wide.addEventListener('change', function () { set(false); });
    }
  })();

  /* ---------------------------------------------------------------- flaps (shared by the board and the job counter) */
  var CH = " ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789&+,.:-'()/";
  var IDX = {};
  for (var ci = 0; ci < CH.length; ci++) IDX[CH.charAt(ci)] = ci;

  function makeFlap() {
    var c = el('span', 'flap');
    c.innerHTML = '<i class="ft"><b></b></i><i class="fb"><b></b></i><i class="xt"><b></b></i><i class="xb"><b></b></i>';
    c._t = [c.children[0].firstChild, c.children[1].firstChild, c.children[2].firstChild, c.children[3].firstChild];
    c._ch = ' '; c._target = ' '; c._busy = false; c._left = 0; c._timer = 0;
    return c;
  }
  function glyph(ch) { return ch === ' ' ? '' : ch; }
  function setFlap(c, ch) {
    clearTimeout(c._timer);
    c._ch = c._target = ch;
    c._t[0].textContent = c._t[1].textContent = glyph(ch);
  }
  /* One flap falls: the old upper half folds down over the new one, then the new lower half lands. */
  function stepFlap(c, next, dur, done) {
    c._t[2].textContent = glyph(c._ch);
    c._t[0].textContent = glyph(next);
    c._t[3].textContent = glyph(next);
    var a = c.children[2].animate([{ transform: 'scaleY(1)' }, { transform: 'scaleY(0)' }], { duration: dur / 2, easing: 'ease-in', fill: 'both' });
    var b = c.children[3].animate([{ transform: 'scaleY(0)' }, { transform: 'scaleY(1)' }], { duration: dur / 2, delay: dur / 2, easing: 'ease-out', fill: 'both' });
    b.onfinish = function () {
      c._t[1].textContent = glyph(next);
      c._ch = next;
      a.cancel(); b.cancel();
      done();
    };
  }
  function runFlap(c, dur) {
    if (c._ch === c._target) { c._busy = false; return; }
    var n = CH.length, from = IDX[c._ch], to = IDX[c._target], next = c._target;
    if (from !== undefined && to !== undefined && c._left > 1) {
      var dist = (to - from + n) % n, steps = Math.min(dist, c._left);
      if (steps > 1) next = CH.charAt((from + Math.ceil(dist / steps)) % n);
    }
    c._left--;
    stepFlap(c, next, dur, function () { runFlap(c, dur); });
  }
  /* Flip a cell to a character through at most `max` flaps, after `delay` ms. */
  function flipTo(c, ch, delay, max, dur) {
    if (reduce || !canAnimate) { setFlap(c, ch); return; }
    c._target = ch; c._left = max || 5;
    if (c._busy || c._ch === ch) return;
    c._busy = true;
    clearTimeout(c._timer);
    c._timer = setTimeout(function () { runFlap(c, dur || 84); }, delay || 0);
  }

  /* ---------------------------------------------------------------- signature 1: the split-flap board */
  $$('[data-board]').forEach(function (board) {
    var face = $('.board-face', board), list = $('.board-list', board), key = $('.board-key', board);
    if (!face || !list) return;
    var slots = [];
    $$('li', list).forEach(function (li) {
      var s = +li.getAttribute('data-slot') || 0;
      (slots[s] = slots[s] || { facts: [], at: 0, rows: [] }).facts.push(
        li.textContent.replace(/[\u2012-\u2015]/g, '-').replace(/\s+/g, ' ').trim().toUpperCase());
    });
    slots = slots.filter(Boolean);
    if (!slots.length) return;
    var longest = Math.max.apply(null, slots.map(function (s) { return Math.max.apply(null, s.facts.map(function (f) { return f.length; })); }));
    var rowsEl = el('div', 'board-rows');
    rowsEl.setAttribute('aria-hidden', 'true');
    face.appendChild(rowsEl);
    var cols = 0, lines = 0, cellW = 0, started = false, visible = false, timer = 0, turn = 0;

    function wrap(text) {
      if (lines === 1 || text.length <= cols) return [text.slice(0, cols)].concat(lines === 2 ? [''] : []);
      var words = text.split(' '), best = null;
      for (var k = 1; k < words.length; k++) {
        var a = words.slice(0, k).join(' '), b = words.slice(k).join(' ');
        if (a.length > cols || b.length > cols) continue;
        var score = Math.max(a.length, b.length) * 100 - a.length;
        if (!best || score < best[0]) best = [score, a, b];
      }
      return best ? [best[1], best[2]] : [text.slice(0, cols), text.slice(cols, cols * 2).trim()];
    }
    function show(si, animated, base) {
      var slot = slots[si], text = wrap(slot.facts[slot.at]);
      slot.rows.forEach(function (cells, r) {
        var line = text[r] || '';
        cells.forEach(function (c, k) {
          var ch = line.charAt(k) || ' ';
          if (animated) flipTo(c, ch, (base || 0) + r * 140 + k * 17, 6, 84); else setFlap(c, ch);
        });
      });
    }
    function build() {
      var w = rowsEl.clientWidth;
      if (!w) return;
      var gap = w < 560 ? 2 : 3;
      var newLines = (w + gap) / (longest + 0) >= 20 + gap * (longest - 1) / longest ? 1 : 2;
      var newCols = newLines === 1 ? longest : clamp(Math.floor((w + gap) / (30 + gap)), 14, 18);
      var cw = Math.min(Math.floor((w - (newCols - 1) * gap) / newCols), 34);
      if (newCols === cols && newLines === lines && cw === cellW) return;
      cols = newCols; lines = newLines; cellW = cw;
      board.style.setProperty('--cw', cw + 'px');
      board.style.setProperty('--ch', Math.round(cw * 1.5) + 'px');
      board.style.setProperty('--cf', Math.round(cw * 1.26) + 'px');
      board.style.setProperty('--fg', gap + 'px');
      board.style.setProperty('--sg', (lines === 1 ? gap : gap + 3) + 'px');
      rowsEl.textContent = '';
      slots.forEach(function (slot, si) {
        var box = el('div', 'slot');
        box.setAttribute('data-slot', si);
        slot.rows = [];
        for (var r = 0; r < lines; r++) {
          var row = el('div', 'flaprow'), cells = [];
          for (var k = 0; k < cols; k++) { var c = makeFlap(); cells.push(c); row.appendChild(c); }
          slot.rows.push(cells);
          box.appendChild(row);
        }
        rowsEl.appendChild(box);
        if (started) show(si, false);
      });
      face.style.minHeight = '0';
    }
    function advance(si, base) {
      var slot = slots[si];
      slot.at = (slot.at + 1) % slot.facts.length;
      show(si, true, base);
    }
    function schedule(ms) {
      clearTimeout(timer);
      if (reduce) return;
      timer = setTimeout(function () {
        if (visible && !doc.hidden) { advance(turn % slots.length, 0); turn++; }
        schedule(3600);
      }, ms);
    }
    function start() {
      if (started) return;
      started = true;
      slots.forEach(function (s, si) { show(si, true, si * 300); });
      schedule(4200 + slots.length * 300);
    }

    build();
    if ('ResizeObserver' in win) new ResizeObserver(build).observe(rowsEl); else win.addEventListener('resize', build);
    onScreen(board, function (on) { visible = on; if (on) start(); });
    rowsEl.addEventListener('click', function (e) {
      var box = e.target.closest && e.target.closest('.slot');
      if (!box) return;
      advance(+box.getAttribute('data-slot'), 0);
      schedule(5200);
    });
    if (key) key.addEventListener('click', function () {
      slots.forEach(function (s, si) { advance(si, si * 160); });
      schedule(5600);
    });
    board.classList.add('is-live');
  });

  /* ---------------------------------------------------------------- lines table: the poster follows the row */
  $$('.lines').forEach(function (table) {
    var rows = $$('.line', table);
    function on(row) { rows.forEach(function (r) { r.classList.toggle('is-on', r === row); }); }
    rows.forEach(function (row) {
      row.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') on(row); });
      row.addEventListener('focusin', function () { on(row); });
    });
  });

  /* ---------------------------------------------------------------- before and after: two posters that roll */
  $$('.ba').forEach(function (ba) {
    var pairs = (ba.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var rolls = $$('.ba-roll', ba), count = $('.ba-count', ba), line = $('.jobline', ba), marker = $('.jobline-marker', ba);
    var prev = $('.ba-prev', ba), next = $('.ba-next', ba);
    var n = pairs.length, i = 0, busy = false, queued = null, flaps = null, live = null, grab = false;
    if (n < 2 || rolls.length < 2) return;
    var firstAlt = rolls.map(function (r) { var im = $('img', r); return im ? im.alt : ''; });

    if (count) {
      count.textContent = '';
      count.removeAttribute('aria-live');
      var a = el('span'), f = el('span', 'flaps'), b = el('span');
      live = el('span', 'sr');
      live.setAttribute('aria-live', 'polite');
      a.textContent = 'Job'; b.textContent = 'of ' + n;
      [a, f, b].forEach(function (x) { x.setAttribute('aria-hidden', 'true'); });
      flaps = [makeFlap(), makeFlap()];
      f.appendChild(flaps[0]); f.appendChild(flaps[1]);
      count.appendChild(a); count.appendChild(f); count.appendChild(b); count.appendChild(live);
    }
    function two(k) { return (k < 10 ? '0' : '') + k; }
    function status(animated) {
      var t = two(i + 1);
      if (flaps) { if (animated) { flipTo(flaps[0], t.charAt(0), 0, 3, 90); flipTo(flaps[1], t.charAt(1), 60, 3, 90); } else { setFlap(flaps[0], t.charAt(0)); setFlap(flaps[1], t.charAt(1)); } }
      if (live) live.textContent = 'Job ' + (i + 1) + ' of ' + n;
      if (marker && line && !grab) marker.style.transform = 'translateX(' + ((line.clientWidth - 12) * i / (n - 1)) + 'px)';
      if (line) { line.setAttribute('aria-valuenow', i + 1); line.setAttribute('aria-valuetext', 'Job ' + (i + 1) + ' of ' + n); }
    }
    function src(k, j) { return imgBase + pairs[k] + (j ? '-after.webp' : '-before.webp'); }
    function preload(k) { k = (k + n) % n; [0, 1].forEach(function (j) { var im = new Image(); im.src = src(k, j); }); }
    function show(k, dir) {
      k = (k + n) % n;
      if (k === i) return;
      if (busy) { queued = [k, dir]; return; }
      busy = true;
      var fresh = [], pending = 2, left = 2;
      function done() {
        if (--left) return;
        busy = false;
        preload(i + (dir > 0 ? 1 : -1));
        if (queued) { var q = queued; queued = null; show(q[0], q[1]); }
      }
      function roll() {
        i = k;
        status(true);
        rolls.forEach(function (r, j) {
          var old = $('img', r), nu = fresh[j];
          nu.className = old.className;
          if (reduce || !canAnimate) { r.replaceChild(nu, old); done(); return; }
          r.appendChild(nu);
          var opts = { duration: 420, delay: j * 80, easing: EASE, fill: 'both' };
          old.animate([{ transform: 'translateY(0)' }, { transform: 'translateY(' + (-100 * dir) + '%)' }], opts);
          var an = nu.animate([{ transform: 'translateY(' + (100 * dir) + '%)' }, { transform: 'translateY(0)' }], opts);
          an.onfinish = function () { if (old.parentNode) old.parentNode.removeChild(old); an.cancel(); done(); };
        });
      }
      [0, 1].forEach(function (j) {
        var im = new Image();
        im.decoding = 'async'; im.width = 800; im.height = 1200;
        im.alt = k === 0 ? firstAlt[j] : (j ? 'After' : 'Before') + ' photo of job ' + (k + 1) + ' of ' + n;
        im.onload = im.onerror = function () { if (--pending === 0) roll(); };
        im.src = src(k, j);
        fresh[j] = im;
      });
    }
    if (prev) prev.addEventListener('click', function () { show(i - 1, -1); });
    if (next) next.addEventListener('click', function () { show(i + 1, 1); });
    /* the job line is a slider: press or drag anywhere along it, or use the arrow keys */
    if (line) {
      line.setAttribute('role', 'slider');
      line.tabIndex = 0;
      line.setAttribute('aria-label', 'Choose a job');
      line.setAttribute('aria-valuemin', 1);
      line.setAttribute('aria-valuemax', n);
      var seek = function (e) {
        var r = line.getBoundingClientRect(), w = r.width - 12, x = clamp(e.clientX - r.left - 6, 0, w), k = Math.round(x / w * (n - 1));
        if (marker) marker.style.transform = 'translateX(' + x + 'px)';
        show(k, k > i ? 1 : -1);
      };
      var drop = function () { if (!grab) return; grab = false; line.classList.remove('is-grab'); if (!busy) status(false); };
      line.addEventListener('pointerdown', function (e) { if (e.button) return; grab = true; if (line.setPointerCapture) line.setPointerCapture(e.pointerId); seek(e); });
      line.addEventListener('pointermove', function (e) { if (grab) { line.classList.add('is-grab'); seek(e); } });
      line.addEventListener('pointerup', drop);
      line.addEventListener('pointercancel', drop);
    }
    /* posters: click for the next job, swipe sideways on a phone */
    var posters = $('.ba-posters', ba), px = null, py = 0;
    if (posters) {
      posters.addEventListener('dragstart', function (e) { e.preventDefault(); });
      posters.addEventListener('pointerdown', function (e) { px = e.button ? null : e.clientX; py = e.clientY; });
      posters.addEventListener('pointercancel', function () { px = null; });
      posters.addEventListener('pointerup', function (e) {
        if (px === null) return;
        var dx = e.clientX - px, dy = e.clientY - py;
        px = null;
        if (Math.abs(dx) > 34 && Math.abs(dx) > Math.abs(dy)) show(i + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
        else if (Math.abs(dx) < 8 && Math.abs(dy) < 8) show(i + 1, 1);
      });
    }
    ba.addEventListener('keydown', function (e) {
      if (e.key === 'Home') { show(0, -1); e.preventDefault(); }
      else if (e.key === 'End') { show(n - 1, 1); e.preventDefault(); }
      else if (e.key === 'ArrowRight') { show(i + 1, 1); e.preventDefault(); }
      else if (e.key === 'ArrowLeft') { show(i - 1, -1); e.preventDefault(); }
    });
    status(false);
    win.addEventListener('resize', function () { status(false); });
    var warmed = false;
    onScreen(ba.querySelector('.ba-posters') || ba, function (on) { if (on && !warmed) { warmed = true; preload(1); } });
  });

  /* ---------------------------------------------------------------- strip maps: the line draws itself once */
  $$('.strip').forEach(function (strip) {
    if (reduce) { strip.classList.add('is-in'); return; }
    onScreen(strip, function (on) { if (on) strip.classList.add('is-in'); }, '0px 0px -12% 0px');
  });

  /* ---------------------------------------------------------------- car cards: buttons and mouse drag */
  $$('.cars').forEach(function (cars) {
    var track = $('.cars-track', cars), sec = cars.closest('section') || doc;
    var prev = $('.cars-prev', sec), next = $('.cars-next', sec);
    if (!track) return;
    function stepW() { var c = track.firstElementChild; return c ? c.getBoundingClientRect().width + 14 : 320; }
    function go(d) { track.scrollBy({ left: d * stepW(), behavior: reduce ? 'auto' : 'smooth' }); }
    function update() {
      var max = track.scrollWidth - track.clientWidth - 2;
      if (prev) prev.disabled = track.scrollLeft <= 2;
      if (next) next.disabled = track.scrollLeft >= max;
    }
    if (prev) prev.addEventListener('click', function () { go(-1); });
    if (next) next.addEventListener('click', function () { go(1); });
    track.addEventListener('scroll', update, { passive: true });
    win.addEventListener('resize', update);
    update();
    var down = false, moved = false, sx = 0, sl = 0, t = 0;
    track.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      down = true; moved = false; sx = e.clientX; sl = track.scrollLeft;
    });
    win.addEventListener('pointermove', function (e) {
      if (!down) return;
      var dx = e.clientX - sx;
      if (!moved && Math.abs(dx) > 5) { moved = true; clearTimeout(t); track.classList.add('is-drag'); }
      if (moved) track.scrollLeft = sl - dx;
    });
    win.addEventListener('pointerup', function () {
      if (!down) return;
      down = false;
      if (!moved) return;
      var w = stepW(), max = track.scrollWidth - track.clientWidth;
      track.scrollTo({ left: clamp(Math.round(track.scrollLeft / w) * w, 0, max), behavior: reduce ? 'auto' : 'smooth' });
      t = setTimeout(function () { track.classList.remove('is-drag'); }, 420);
    });
    track.addEventListener('click', function (e) { if (moved) { e.preventDefault(); moved = false; } }, true);
  });

  /* ---------------------------------------------------------------- signature 2: the line map */
  $$('[data-map]').forEach(function (map) {
    var canvas = $('.map-canvas', map), stns = $$('.stn', map), roll = $('.roll', map), signs = $$('.stnsign', map);
    if (!canvas || !stns.length) return;
    var cur = reduce ? 0 : 3, raf = 0, state = null, cache = {}, touched = false;
    var marker = el('span', 'map-marker');
    marker.setAttribute('aria-hidden', 'true');
    canvas.insertBefore(marker, stns[0]);
    canvas.classList.add('js-marker');

    function svgNow() { return $$('.map-svg', map).filter(function (s) { return getComputedStyle(s).display !== 'none'; })[0]; }
    function xy(i) { return [stns[i].offsetLeft + stns[i].offsetWidth / 2, stns[i].offsetTop + stns[i].offsetHeight / 2]; }
    function put(p) { marker.style.transform = 'translate(' + p[0].toFixed(1) + 'px,' + p[1].toFixed(1) + 'px)'; }
    /* how far along its line a station sits, in the units of the drawing */
    function lengthAt(svg, path, i) {
      var id = svg.getAttribute('class') + '|' + i;
      if (cache[id] !== undefined) return cache[id];
      var vb = svg.viewBox.baseVal, p = xy(i);
      var x = p[0] / canvas.clientWidth * vb.width, y = p[1] / canvas.clientHeight * vb.height;
      var total = path.getTotalLength(), best = 0, bd = Infinity;
      for (var l = 0; l <= total; l += 2) { var q = path.getPointAtLength(l), d = (q.x - x) * (q.x - x) + (q.y - y) * (q.y - y); if (d < bd) { bd = d; best = l; } }
      return (cache[id] = best);
    }
    function travel(to) {
      cancelAnimationFrame(raf);
      var svg = svgNow(), target = xy(to), lineKey = stns[to].getAttribute('data-line');
      if (reduce || !svg || !state) { state = { line: lineKey, len: null, p: target }; put(target); return; }
      var vb = svg.viewBox.baseVal, path = $('.map-line[data-line="' + lineKey + '"]', svg);
      var along = path && state.line === lineKey;
      var lb = path ? lengthAt(svg, path, to) : 0;
      var la = along ? (state.len === null ? lb : state.len) : 0;
      var from = state.p, dist = along ? Math.abs(lb - la) : Math.sqrt(Math.pow(target[0] - from[0], 2) + Math.pow(target[1] - from[1], 2));
      var dur = clamp(240 + dist * 0.55, 280, 560), t0 = performance.now();
      state.line = lineKey;
      (function tick(now) {
        var k = clamp((now - t0) / dur, 0, 1), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2, p;
        if (along) {
          var l = la + (lb - la) * e, q = path.getPointAtLength(l);
          p = [q.x / vb.width * canvas.clientWidth, q.y / vb.height * canvas.clientHeight];
          state.len = l;
        } else {
          p = [from[0] + (target[0] - from[0]) * e, from[1] + (target[1] - from[1]) * e];
          state.len = k === 1 ? lb : null;
        }
        state.p = p;
        put(p);
        if (k < 1) raf = requestAnimationFrame(tick);
      })(t0);
    }
    function paint() {
      stns.forEach(function (s, k) { s.classList.toggle('is-on', k === cur); s.tabIndex = k === cur ? 0 : -1; });
      signs.forEach(function (g, k) { var on = k === cur; g.classList.toggle('is-on', on); g.inert = !on; g.setAttribute('aria-hidden', String(!on)); });
      if (roll) roll.style.setProperty('--i', cur);
    }
    function select(i, focus) {
      i = (i + stns.length) % stns.length;
      if (i !== cur) { cur = i; paint(); travel(i); }
      if (focus) stns[i].focus({ preventScroll: true });
    }
    stns.forEach(function (s, i) {
      s.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') select(i); });
      s.addEventListener('pointerdown', function (e) { s._was = cur === i; s._type = e.pointerType; });
      s.addEventListener('keydown', function () { s._type = ''; });
      s.addEventListener('focus', function () { select(i); });
      /* touch: the first tap chooses the station, the exit link (or a second tap) opens its page */
      s.addEventListener('click', function (e) {
        var type = e.pointerType || s._type;
        if (type && type !== 'mouse' && !s._was) { e.preventDefault(); select(i); }
        s._type = '';
      });
    });
    canvas.addEventListener('keydown', function (e) {
      var k = e.key;
      if (k === 'ArrowRight' || k === 'ArrowDown') select(cur + 1, true);
      else if (k === 'ArrowLeft' || k === 'ArrowUp') select(cur - 1, true);
      else if (k === 'Home') select(0, true);
      else if (k === 'End') select(stns.length - 1, true);
      else return;
      e.preventDefault();
    });
    var prev = $('.roll-prev', map), next = $('.roll-next', map);
    if (prev) prev.addEventListener('click', function () { select(cur - 1); });
    if (next) next.addEventListener('click', function () { select(cur + 1); });
    function reset() { cancelAnimationFrame(raf); cache = {}; state = { line: stns[cur].getAttribute('data-line'), len: null, p: xy(cur) }; put(state.p); }
    paint();
    reset();
    if ('ResizeObserver' in win) new ResizeObserver(reset).observe(canvas); else win.addEventListener('resize', reset);
    /* the invitation: when the map first comes into view the marker runs down the line to the home station, once */
    if (!reduce) {
      ['pointerdown', 'keydown', 'pointerover'].forEach(function (t) { map.addEventListener(t, function () { touched = true; }, { passive: true }); });
      var arrived = false;
      onScreen(canvas, function (on) {
        if (!on || arrived) return;
        arrived = true;
        setTimeout(function () { if (!touched) select(0); }, 500);
      });
    }
  });

  /* ---------------------------------------------------------------- gallery: open a photo large, walk along the wall */
  (function () {
    var box = $('dialog.lightbox'), shots = $$('.gallery .shot');
    if (!box || !box.showModal || !shots.length) return;
    var frame = $('.lightbox-frame', box), cap = $('.lightbox-cap', box), count = $('.count', box), at = 0, sx = null, sy = 0;
    function put(i, dir) {
      at = (i + shots.length) % shots.length;
      var im = $('img', shots[at]), old = $('img', frame), nu = new Image();
      nu.width = im.getAttribute('width'); nu.height = im.getAttribute('height');
      nu.alt = im.alt; nu.draggable = false; nu.src = im.src;
      frame.replaceChild(nu, old);
      if (dir && !reduce && canAnimate) nu.animate([{ transform: 'translateX(' + 36 * dir + 'px)', opacity: 0 }, { transform: 'none', opacity: 1 }], { duration: 200, easing: EASE });
      cap.textContent = $('span', shots[at]).textContent;
      count.textContent = 'Photo ' + (at + 1) + ' of ' + shots.length;
      [at + 1, at - 1].forEach(function (k) { new Image().src = $('img', shots[(k + shots.length) % shots.length]).src; });
    }
    shots.forEach(function (b, i) {
      b.addEventListener('click', function () { put(i, 0); box.showModal(); root.classList.add('lightbox-open'); });
    });
    $('.lightbox-prev', box).addEventListener('click', function () { put(at - 1, -1); });
    $('.lightbox-next', box).addEventListener('click', function () { put(at + 1, 1); });
    $('.lightbox-close', box).addEventListener('click', function () { box.close(); });
    box.addEventListener('close', function () { root.classList.remove('lightbox-open'); shots[at].focus(); });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
    box.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') put(at + 1, 1); else if (e.key === 'ArrowLeft') put(at - 1, -1);
      else if (e.key === 'Home') put(0, -1); else if (e.key === 'End') put(shots.length - 1, 1); else return;
      e.preventDefault();
    });
    frame.addEventListener('pointerdown', function (e) { sx = e.button ? null : e.clientX; sy = e.clientY; });
    frame.addEventListener('pointercancel', function () { sx = null; });
    frame.addEventListener('pointerup', function (e) {
      if (sx === null) return;
      var dx = e.clientX - sx, dy = e.clientY - sy;
      sx = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy)) put(at + (dx < 0 ? 1 : -1), dx < 0 ? 1 : -1);
    });
  })();

  /* ---------------------------------------------------------------- articles: find a notice */
  (function () {
    var field = $('#find'), list = $('#notices'), out = $('.find-count');
    if (!field || !list) return;
    var items = $$('.nb', list), texts = items.map(function (n) { return n.textContent.toLowerCase(); });
    field.addEventListener('input', function () {
      var words = field.value.toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      items.forEach(function (it, i) {
        var hit = words.every(function (w) { return texts[i].indexOf(w) > -1; });
        it.hidden = !hit;
        if (hit) n++;
      });
      list.classList.toggle('is-filtered', words.length > 0);
      out.textContent = words.length ? (n ? n + (n === 1 ? ' article' : ' articles') : 'No article with these words') : '';
    });
  })();

  /* ---------------------------------------------------------------- article: the line fills while you read */
  (function () {
    var prose = $('.prose'), toc = $('.toc'), hdr = $('.hdr');
    if (!prose || !toc) return;
    var links = $$('a', toc), heads = links.map(function (a) { return doc.getElementById(a.getAttribute('href').slice(1)); });
    var ol = $('ol', toc), bar = el('div', 'readline'), raf = 0;
    bar.setAttribute('aria-hidden', 'true');
    bar.appendChild(el('i'));
    if (hdr) hdr.appendChild(bar);
    function draw() {
      raf = 0;
      var mark = win.innerHeight * 0.4, r = prose.getBoundingClientRect(), now = -1;
      bar.style.setProperty('--read', clamp((mark - r.top) / r.height, 0, 1).toFixed(3));
      heads.forEach(function (h, i) { if (h && h.getBoundingClientRect().top <= mark) now = i; });
      links.forEach(function (a, i) {
        a.classList.toggle('is-past', i < now); a.classList.toggle('is-now', i === now);
        if (i === now) a.setAttribute('aria-current', 'true'); else a.removeAttribute('aria-current');
      });
      /* between two stops the line fills in proportion to the text between their headings */
      var f = 0;
      if (now > -1 && links.length > 1) {
        var a = heads[now].getBoundingClientRect().top, b = heads[now + 1] ? heads[now + 1].getBoundingClientRect().top : a + 1;
        f = clamp((now + (heads[now + 1] ? (mark - a) / (b - a) : 0)) / (links.length - 1), 0, 1);
      }
      ol.style.setProperty('--read', f.toFixed(3));
    }
    function ask() { if (!raf) raf = requestAnimationFrame(draw); }
    win.addEventListener('scroll', ask, { passive: true });
    win.addEventListener('resize', ask);
    draw();
  })();

  /* ---------------------------------------------------------------- 404: the number on the flaps */
  $$('[data-flaps]').forEach(function (f) {
    var t = f.getAttribute('data-flaps');
    f.setAttribute('aria-label', t);
    f.setAttribute('role', 'img');
    f.textContent = '';
    t.split('').forEach(function (ch, i) { var c = makeFlap(); f.appendChild(c); setFlap(c, reduce || !canAnimate ? ch : '9'); flipTo(c, ch, 250 + i * 160, 6, 110); });
  });
})();
