/* KINETIC behaviour: the wind engine, fitted type, and the homepage's interactions. See DESIGN.md. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var coarse = matchMedia('(pointer: coarse)').matches;
  var tallQ = matchMedia('(max-width: 700px), (max-aspect-ratio: 1/1)');
  var phoneQ = matchMedia('(max-width: 899px)');
  var img = doc.body.getAttribute('data-img') || '../img/';
  var paused = false;
  function all(s, r) { return Array.prototype.slice.call((r || doc).querySelectorAll(s)); }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function onScreen(el, fn, margin) {
    new IntersectionObserver(function (es) { fn(es[es.length - 1].isIntersecting); }, { rootMargin: margin || '0px' }).observe(el);
  }

  /* ---- advance widths of Anybody, measured once: em per glyph at two widths and five weights (both axes run straight between them) */
  var WG = [100, 250, 400, 650, 900], table = {};
  function learn(text) {
    var need = [], host, spans = [];
    text.split('').forEach(function (c) { if (!table[c] && need.indexOf(c) < 0) need.push(c); });
    if (!need.length) return;
    host = doc.createElement('div');
    host.className = 'k'; host.setAttribute('aria-hidden', 'true');
    host.style.cssText = 'position:absolute;left:0;top:0;height:0;width:0;overflow:hidden;visibility:hidden;font-size:200px;white-space:pre';
    need.forEach(function (c) {
      [50, 150].forEach(function (w) { WG.forEach(function (g) {
        var s = doc.createElement('span'); s.textContent = c;
        s.style.cssText = 'position:absolute;font-variation-settings:"wdth" ' + w + ',"wght" ' + g;
        host.appendChild(s); spans.push(s);
      }); });
    });
    doc.body.appendChild(host);
    var ws = spans.map(function (s) { return s.getBoundingClientRect().width / 200; });
    need.forEach(function (c, i) { table[c] = [ws.slice(i * 10, i * 10 + 5), ws.slice(i * 10 + 5, i * 10 + 10)]; });
    host.remove();
  }
  function ends(c, g) {                                    // [em at width 50, em at width 150] for this weight
    var t = table[c], i = 0; while (i < 3 && g > WG[i + 1]) i++;
    var f = (g - WG[i]) / (WG[i + 1] - WG[i]);
    return [t[0][i] + (t[0][i + 1] - t[0][i]) * f, t[1][i] + (t[1][i + 1] - t[1][i]) * f];
  }
  function wordEnds(text, g) { var a = 0, b = 0; text.split('').forEach(function (c) { var e = ends(c, g); a += e[0]; b += e[1]; }); return [a, b]; }
  function fitWidth(text, em, g) { var e = wordEnds(text, g); return clamp(50 + 100 * (em - e[0]) / (e[1] - e[0]), 50, 150); }
  function px(el) { return parseFloat(getComputedStyle(el).fontSize); }

  /* ---- wind: the letters of a line always add up to the line */
  var stepW = coarse ? 2 : 1, stepG = coarse ? 20 : 10;
  function Wind(el) {
    this.el = el; this.hero = el.getAttribute('data-wind') === 'breath'; this.tel = el.classList.contains('cta-tel');
    this.text = (el.getAttribute('aria-label') && !this.tel ? el.getAttribute('aria-label') : el.textContent).trim();
    if (!this.tel) el.setAttribute('aria-label', this.text);
    this.base = this.tel ? 820 : 780; this.seen = false; this.px = null; this.strength = 0; this.gust = null; this.t = 0; this.last = 0; this.key = null;
    this.from = this.tel ? [255, 255, 255] : [14, 14, 16]; this.to = this.tel ? [170, 187, 255] : [31, 63, 255];
    this.layout();
    var me = this;
    onScreen(el, function (v) { me.seen = v; if (v) me.run(); });
    if (!still) this.listen();
  }
  Wind.prototype.breakLines = function () {
    var fixed = this.el.getAttribute('data-lines');
    if (fixed) return ((tallQ.matches && this.el.getAttribute('data-lines-tall')) || fixed).split('|');
    // inner page titles: break where every line comes out closest to a comfortable width, without stretching or crushing any
    var words = this.text.replace(/\s+([?!:;,.]+)(?=\s|$)/g, '\u00a0$1').split(/ +/), em = this.W / this.F, base = this.base, best = [{ cost: 0, lines: [] }];
    for (var i = 1; i <= words.length; i++) {
      for (var j = 0; j < i; j++) {
        var t = words.slice(j, i).join(' '), e = wordEnds(t, base), w = 50 + 100 * (em - e[0]) / (e[1] - e[0]);
        var cost = best[j].cost + Math.pow((w - 82) / 30, 2) + (w < 53 || w > 145 ? 60 : 1);
        if (!best[i] || cost < best[i].cost) best[i] = { cost: cost, lines: best[j].lines.concat([t]) };
      }
    }
    return best[words.length].lines;
  };
  Wind.prototype.layout = function () {
    var el = this.el, cs = getComputedStyle(el);
    this.W = el.clientWidth; this.F = parseFloat(cs.fontSize); this.L = parseFloat(cs.lineHeight);
    learn(this.text + ' \u00a0');
    var me = this, box = doc.createElement('span'); box.setAttribute('aria-hidden', 'true');
    this.lines = this.breakLines().map(function (t) {
      var ln = doc.createElement('span'); ln.className = 'ln';
      var ls = t.split('').map(function (c) { var s = doc.createElement('span'); s.textContent = c; ln.appendChild(s); return { c: c, el: s, u: 0, w: 0, x: 0, k: '' }; });
      box.appendChild(ln);
      return { ls: ls, act: 0, dirty: true };
    });
    el.textContent = ''; el.appendChild(box);
    if (still && this.hero) this.freeze(1, .72);
    this.lines.forEach(function (l) { me.solve(l); });
  };
  Wind.prototype.solve = function (line) {
    var ls = line.ls, em = this.W / this.F, push = this.hero ? 78 : 60, base = this.base, act = line.act, i, l;
    for (i = 0; i < ls.length; i++) {
      l = ls[i];
      l.g = clamp(Math.round((base + (900 - base) * l.u - 250 * act * (1 - l.u)) / stepG) * stepG, 100, 900);
      l.e = l.c === ' ' ? null : ends(l.c, l.g);
      if (!l.e) em -= (l.sp = .16);
    }
    var lo = -80, hi = 160, n, s, mid;
    for (n = 0; n < 12; n++) {
      mid = (lo + hi) / 2; s = 0;
      for (i = 0; i < ls.length; i++) if ((l = ls[i]).e) s += l.e[0] + (l.e[1] - l.e[0]) * (clamp(mid + push * l.u, 50, 150) - 50) / 100;
      if (s > em) hi = mid; else lo = mid;
    }
    var x = 0;
    for (i = 0; i < ls.length; i++) {
      l = ls[i];
      if (!l.e) { if (!l.w) { l.w = 1; l.el.style.cssText = 'width:.16em;overflow:hidden'; } x += .16 * this.F; continue; }
      var w = Math.floor(clamp(lo + push * l.u, 50, 150) / stepW) * stepW;
      var adv = (l.e[0] + (l.e[1] - l.e[0]) * (w - 50) / 100) * this.F;
      l.x = x + adv / 2; x += adv;
      var m = Math.round(clamp(l.u * 1.7 - .25, 0, 1) * 12) / 12, k = w + '|' + l.g + '|' + m;
      if (k === l.k) continue;
      l.k = k;
      l.el.style.fontVariationSettings = '"wdth" ' + w + ',"wght" ' + l.g;
      var a = this.from, b = this.to;
      l.el.style.color = m ? 'rgb(' + [0, 1, 2].map(function (j) { return Math.round(a[j] + (b[j] - a[j]) * m); }).join(',') + ')' : '';
    }
    line.dirty = false;
  };
  Wind.prototype.freeze = function (row, at) {             // reduce motion: one still gust
    var F = this.F, W = this.W;
    this.lines.forEach(function (line, r) {
      var n = line.ls.length, d = r === row ? 1 : 0; line.act = d;
      line.ls.forEach(function (l, i) { var x = (i + .5) / n * W - at * W; l.u = d * Math.exp(-(x * x) / (F * F * .9)); });
    });
  };
  Wind.prototype.listen = function () {
    var me = this, el = this.el;
    function at(x, y) { var r = el.getBoundingClientRect(); me.px = [x - r.left, y - r.top]; me.key = null; me.run(); }
    if (matchMedia('(hover: hover)').matches) {
      doc.addEventListener('pointermove', function (e) {
        if (e.pointerType === 'touch' || !me.seen) return;
        var r = el.getBoundingClientRect(), pad = me.F * .35;
        if (e.clientY > r.top - pad && e.clientY < r.bottom + pad) at(e.clientX, e.clientY); else me.px = null;
      }, { passive: true });
      doc.addEventListener('pointerleave', function () { me.px = null; });
    }
    ['touchstart', 'touchmove'].forEach(function (t) { el.addEventListener(t, function (e) { at(e.touches[0].clientX, e.touches[0].clientY); }, { passive: true }); });
    ['touchend', 'touchcancel'].forEach(function (t) { el.addEventListener(t, function () { me.px = null; }, { passive: true }); });
  };
  Wind.prototype.blow = function () {
    if (still) { this.n = ((this.n || 0) + 1) % (this.lines.length * 3); this.freeze(Math.floor(this.n / 3), .2 + .3 * (this.n % 3)); var me = this; this.lines.forEach(function (l) { me.solve(l); }); return; }
    this.gust = 0; this.key = null; this.run();
  };
  Wind.prototype.walk = function (d) {                     // arrow keys: the wind steps from letter to letter
    var flat = []; this.lines.forEach(function (l, r) { l.ls.forEach(function (x) { if (x.e) flat.push([r, x]); }); });
    this.kn = ((this.kn === undefined ? (d > 0 ? -1 : 0) : this.kn) + d + flat.length) % flat.length;
    var f = flat[this.kn];
    if (still) { this.freeze(f[0], f[1].x / this.W); var me = this; this.lines.forEach(function (l) { me.solve(l); }); return; }
    this.key = [f[1].x, (f[0] + .5) * this.L]; this.keyT = performance.now(); this.run();
  };
  Wind.prototype.run = function () {
    if (still || this.on || !this.seen || doc.hidden) return;
    this.on = true; this.last = performance.now();
    var me = this;
    requestAnimationFrame(function f(now) {
      if (!me.seen || doc.hidden) { me.on = false; return; }
      if (coarse && now - me.last < 30) return requestAnimationFrame(f);
      var busy = me.frame(now, Math.min(60, now - me.last)); me.last = now;
      if (busy) requestAnimationFrame(f); else me.on = false;
    });
  };
  Wind.prototype.frame = function (now, dt) {
    var F = this.F, W = this.W, L = this.L, me = this, busy = false, rows = this.lines.length;
    if (this.key && now - this.keyT > 1600) this.key = null;
    var p = this.key || this.px, idle = this.hero && !paused && !p && this.gust === null;
    // the idle breath: 3.4 seconds along each line, then a rest
    if (idle) this.t += dt; else if (p) this.t = 0;
    var span = 3400, cycle = rows * span + 1500, tt = this.t % cycle - 700, row = Math.floor(tt / span), prog = (tt / span - row) * (W + 2.6 * F) - 1.3 * F;
    var gx = null;
    if (this.gust !== null) { this.gust += dt; gx = this.gust / 1500 * (W + 3 * F) - 1.5 * F; if (this.gust > 1500 + rows * 130) { this.gust = null; } }
    var up = 1 - Math.exp(-dt / 70), down = 1 - Math.exp(-dt / 420);
    this.lines.forEach(function (line, r) {
      var peak = 0, moving = false;
      line.ls.forEach(function (l) {
        if (l.c === ' ') return;
        var want = 0, dx, dy;
        if (p) { dx = (l.x - p[0]) / (F * .72); dy = ((r + .5) * L - p[1]) / (L * .78); want = Math.exp(-dx * dx - dy * dy); }
        if (gx !== null) { dx = (l.x - gx + r * F * .5) / (F * .8); want = Math.max(want, Math.exp(-dx * dx)); }
        if (idle && r === row) { dx = (l.x - prog) / (F * .8); want = Math.max(want, .8 * Math.exp(-dx * dx)); }
        if (want < .004) want = 0;
        if (Math.abs(want - l.u) > .002) { l.u += (want - l.u) * (want > l.u ? up : down); moving = true; } else l.u = want;
        if (l.u > peak) peak = l.u;
      });
      if (Math.abs(peak - line.act) > .001 || moving) { line.act = peak; me.solve(line); busy = true; }
    });
    return busy || idle || this.gust !== null || !!p;
  };

  /* ---- whole words fitted to a box */
  function fitAll() {
    var jobs = all('.fit, .word, .wall a'); learn(jobs.map(function (e) { return e.textContent; }).join('') + 'BeforeAfter');
    all('.fit').forEach(function (e) { e.style.setProperty('--wd', fitWidth(e.textContent, e.clientWidth / px(e), 850)); });
    all('.word').forEach(function (e) { e.style.setProperty('--fit', fitWidth(e.textContent, e.clientWidth / px(e) - .02, 850)); });
    all('.wall-row').forEach(function (r) { if (r.offsetWidth) wallRow(r); });
  }
  function wallRow(row, hot) {                             // names in a row share its width; the hot one takes from the others
    var as = all('a', row), F = px(row), em = row.clientWidth / F - .3 * (as.length - 1) - .02, lo = -40, hi = 150, n;
    var es = as.map(function (a) { return wordEnds(a.textContent, a === hot ? 900 : hot ? 560 : 720); });
    for (n = 0; n < 14; n++) {
      var mid = (lo + hi) / 2, s = 0;
      es.forEach(function (e, i) { s += e[0] + (e[1] - e[0]) * (clamp(mid + (as[i] === hot ? 34 : 0), 50, 150) - 50) / 100; });
      if (s > em) hi = mid; else lo = mid;
    }
    as.forEach(function (a, i) {
      a.classList.toggle('hot', a === hot);
      a.style.setProperty('--wg', a === hot ? 900 : hot ? 560 : 720);
      a.style.setProperty('--wd', clamp(lo + (a === hot ? 34 : 0), 50, 150).toFixed(1));
    });
  }
  all('.wall-row').forEach(function (row) {
    all('a', row).forEach(function (a) {
      a.addEventListener('pointerenter', function () { wallRow(row, a); });
      a.addEventListener('focus', function () { if (a.matches(':focus-visible')) wallRow(row, a); });
      a.addEventListener('blur', function () { wallRow(row); });
    });
    row.addEventListener('pointerleave', function () { wallRow(row); });
  });

  /* ---- phone menu */
  var mb = doc.querySelector('.menu-btn'), menu = doc.getElementById('menu');
  function setMenu(open) {
    mb.setAttribute('aria-expanded', String(open)); menu.classList.toggle('open', open);
    mb.firstElementChild.textContent = open ? 'Close' : 'Menu'; doc.body.style.overflow = open ? 'hidden' : '';
    if (open) all('.wall-row', menu).forEach(function (r) { wallRow(r); });
  }
  if (mb && menu) {
    mb.addEventListener('click', function () { setMenu(!menu.classList.contains('open')); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menu.classList.contains('open')) { setMenu(false); mb.focus(); } });
    menu.addEventListener('focusout', function (e) { if (e.relatedTarget && !menu.contains(e.relatedTarget) && !e.relatedTarget.closest('.top')) mb.focus(); });
    matchMedia('(min-width: 1180px)').addEventListener('change', function (e) { if (e.matches) setMenu(false); });
  }

  /* ---- services: one word open at a time */
  all('.words').forEach(function (list) {
    var items = all('li', list), timer;
    function open(li, hold) {
      if (li.classList.contains('on')) return;
      var b = li.querySelector('.word'), y = b.getBoundingClientRect().top;
      items.forEach(function (x) { var on = x === li; x.classList.toggle('on', on); x.querySelector('.word').setAttribute('aria-expanded', String(on)); });
      if (hold) window.scrollBy(0, b.getBoundingClientRect().top - y);   // the tapped word stays under the finger
    }
    items.forEach(function (li) {
      var b = li.querySelector('.word');
      b.addEventListener('click', function () { open(li, phoneQ.matches); });
      b.addEventListener('focus', function () { if (!phoneQ.matches && b.matches(':focus-visible')) open(li); });
      b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && !phoneQ.matches) { clearTimeout(timer); timer = setTimeout(function () { open(li); }, 70); } });
      b.addEventListener('pointerleave', function () { clearTimeout(timer); });
    });
    // photos of the closed words load once the list comes near
    var near = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { near.disconnect(); all('img', list).forEach(function (im) { im.loading = 'eager'; }); } }, { rootMargin: '300px' });
    near.observe(list);
  });

  /* ---- before and after: the two words share the line with the divider */
  all('.ba').forEach(function (ba) {
    var pairs = ba.getAttribute('data-pairs').split(','), range = ba.querySelector('input'), words = all('.ba-words span', ba), box = words[0].parentNode;
    var before = ba.querySelector('.ba-before'), after = ba.querySelector('.ba-after'), count = ba.querySelector('.ba-count'), i = 0, W = 0, F = 1, touched = false;
    function size() { W = box.clientWidth; F = px(box); set(+range.value); }
    function set(v) {
      ba.style.setProperty('--pos', v + '%');
      if (!W || !table.B) return;
      var room = W / F - .12;
      words.forEach(function (w, n) {
        var share = clamp(n ? 100 - v : v, 27, 73) / 100, g = Math.round(330 + 570 * clamp((share - .2) / .4, 0, 1));
        w.style.fontVariationSettings = '"wdth" ' + fitWidth(w.textContent, room * share, g).toFixed(1) + ',"wght" ' + g;
      });
    }
    function show(n) {
      i = (n + pairs.length) % pairs.length;
      var a = new Image(), b = new Image(), k = i, left = 2;
      a.onload = b.onload = function () { if (--left || k !== i) return; before.src = a.src; after.src = b.src; };
      a.src = img + pairs[i] + '-before.webp'; b.src = img + pairs[i] + '-after.webp';
      count.textContent = 'Job ' + (i + 1) + ' of ' + pairs.length;
    }
    range.addEventListener('input', function () { touched = true; set(+range.value); });
    range.addEventListener('pointerdown', function () { touched = true; });
    range.addEventListener('keydown', function (e) {
      var d = { ArrowLeft: -5, ArrowDown: -5, ArrowRight: 5, ArrowUp: 5 }[e.key];
      if (d) { e.preventDefault(); touched = true; range.value = +range.value + d; set(+range.value); }
    });
    ba.querySelector('.ba-prev').addEventListener('click', function () { show(i - 1); });
    ba.querySelector('.ba-next').addEventListener('click', function () { show(i + 1); });
    ba.resize = size;
    if (!still) {                                          // one invitation: the divider sways once when it first comes into view
      var io = new IntersectionObserver(function (es) {
        if (!es[0].isIntersecting) return; io.disconnect();
        var t0 = performance.now();
        requestAnimationFrame(function f(t) {
          if (touched) return;
          var q = Math.min(1, (t - t0) / 2200), v = 50 + Math.sin(q * Math.PI * 2) * 24 * (1 - q * .35);
          range.value = v; set(q < 1 ? v : 50); if (q < 1) requestAnimationFrame(f); else range.value = 50;
        });
      }, { threshold: .55 });
      io.observe(ba.querySelector('.ba-view'));
    }
  });

  /* ---- process numerals: the one being read is wide */
  all('.steps').forEach(function (ol) {
    var li = all('li', ol), hover = false, seen = false;
    function on(n) { li.forEach(function (x, i) { x.classList.toggle('on', i === n); }); }
    li.forEach(function (x, i) {
      x.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { hover = true; on(i); } });
      x.addEventListener('click', function () { on(i); });
    });
    ol.addEventListener('pointerleave', function () { hover = false; });
    function pick() {
      if (!seen || hover) return;
      var h = innerHeight, r = ol.getBoundingClientRect(), n;
      if (phoneQ.matches) n = (h * .55 - r.top) / r.height; else n = (h * .82 - r.top - r.height * .3) / (h * .62);
      on(clamp(Math.floor(n * li.length), 0, li.length - 1));
    }
    onScreen(ol, function (v) { seen = v; pick(); });
    addEventListener('scroll', pick, { passive: true });
  });

  /* ---- reviews */
  all('.quotes').forEach(function (q) {
    var strip = q.querySelector('.quotes-strip'), n = strip.children.length, c = q.querySelector('.q-count');
    function at() { return Math.round(strip.scrollLeft / strip.clientWidth); }
    function go(i) { strip.scrollTo({ left: ((i + n) % n) * strip.clientWidth, behavior: still ? 'auto' : 'smooth' }); }
    strip.addEventListener('scroll', function () { var t = 'Review ' + (at() + 1) + ' of ' + n; if (c.textContent !== t) c.textContent = t; }, { passive: true });
    q.querySelector('.q-prev').addEventListener('click', function () { go(at() - 1); });
    q.querySelector('.q-next').addEventListener('click', function () { go(at() + 1); });
  });

  /* ---- band: a slow drift whose speed and slant follow the scroll */
  all('.band').forEach(function (band) {
    var run = band.firstElementChild, ul = run.firstElementChild;
    if (still) { band.classList.add('flat'); return; }
    var x = 0, v = 0, w = 0, y = scrollY, seen = false, on = false, last = 0, hold = false;
    for (var i = 0; i < 2; i++) { var c = ul.cloneNode(true); c.setAttribute('aria-hidden', 'true'); run.appendChild(c); }
    function size() { w = ul.getBoundingClientRect().width; } band.resize = size;
    band.addEventListener('pointerenter', function (e) { hold = e.pointerType === 'mouse'; });
    band.addEventListener('pointerleave', function () { hold = false; });
    function f(t) {
      if (!seen || doc.hidden) { on = false; return; }
      var dt = Math.min(50, t - last) || 16; last = t;
      var s = (scrollY - y) / dt; y = scrollY;
      v += (clamp(s, -3, 3) - v) * (Math.abs(s) > Math.abs(v) ? .3 : .05);
      x -= ((paused || hold ? 0 : .035) + v * .28) * dt;
      if (w) { x = x % w; if (x > 0) x -= w; }
      run.style.transform = 'translate3d(' + x.toFixed(1) + 'px,0,0) skewX(' + (-v * 7).toFixed(2) + 'deg)';
      requestAnimationFrame(f);
    }
    function start() { if (!on && seen) { on = true; last = performance.now(); y = scrollY; requestAnimationFrame(f); } }
    onScreen(band, function (s) { seen = s; start(); });
    doc.addEventListener('visibilitychange', start);
  });

  /* ---- gallery: open a photo large */
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) {
    all('.gallery .shot').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = b.querySelector('img'), big = box.querySelector('img');
        big.src = im.currentSrc || im.src; big.alt = im.alt; box.querySelector('p').textContent = im.alt; box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }

  /* ---- start once the display face is there; refit when the width changes */
  var winds = [];
  function refit() { fitAll(); winds.forEach(function (w) { w.layout(); w.run(); }); all('.ba, .band').forEach(function (e) { if (e.resize) e.resize(); }); }
  function start() {
    if (start.done) return; start.done = true;
    fitAll();
    winds = all('[data-wind]').map(function (e) { return new Wind(e); });
    all('.ba, .band').forEach(function (e) { if (e.resize) e.resize(); });
    var size = innerWidth, t;
    addEventListener('resize', function () { if (innerWidth === size && coarse) return; size = innerWidth; clearTimeout(t); t = setTimeout(refit, 120); });
    var hero = winds.filter(function (w) { return w.hero; })[0], g = doc.querySelector('.gust'), s = doc.querySelector('.still');
    if (hero && g) {
      g.addEventListener('click', function () { hero.blow(); });
      g.addEventListener('keydown', function (e) { var d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); hero.walk(d); } });
    }
    if (s) s.addEventListener('click', function () { paused = !paused; s.setAttribute('aria-pressed', String(paused)); winds.forEach(function (w) { w.run(); }); });
    doc.addEventListener('visibilitychange', function () { winds.forEach(function (w) { w.run(); }); });
  }
  if (doc.fonts && doc.fonts.load) doc.fonts.load('100px Anybody', 'Dryer').then(function (f) { if (f.length) start(); }, function () {});
})();
