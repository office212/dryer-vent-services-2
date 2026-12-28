/* 10 · THE RUN. Behaviour: header brush, menu, the scroll story, before/after, lightbox.
   Everything on the page stays readable when this file does not run. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement, win = window;
  var img = doc.body.getAttribute('data-img') || '../img/';
  var calm = win.matchMedia('(prefers-reduced-motion: reduce)');
  function each(sel, fn, ctx) { Array.prototype.forEach.call((ctx || doc).querySelectorAll(sel), fn); }
  function clamp(v, a, b) { return v < a ? a : v > b ? b : v; }
  function span(v, a, b) { return clamp((v - a) / (b - a), 0, 1); }          // where v sits between a and b, 0..1
  function soft(t) { return t * t * (3 - 2 * t); }
  function scrollTop() { return win.pageYOffset || root.scrollTop || 0; }

  /* ---------------------------------------------------------------- the brush under the header follows the reading */
  var run = doc.querySelector('.run'), runTick = false;
  function readProgress() {
    runTick = false;
    var max = root.scrollHeight - win.innerHeight;
    run.style.setProperty('--prog', max > 40 ? clamp(scrollTop() / max, 0, 1).toFixed(4) : 0);
  }
  function askProgress() { if (!runTick) { runTick = true; requestAnimationFrame(readProgress); } }
  if (run) {
    win.addEventListener('scroll', askProgress, { passive: true });
    win.addEventListener('resize', askProgress);
    askProgress();
  }

  /* ---------------------------------------------------------------- menu sheet on small screens */
  var btn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  if (btn && nav) {
    var behind = [doc.getElementById('main'), doc.querySelector('.ftr')];
    var setMenu = function (open) {
      btn.setAttribute('aria-expanded', String(open));
      nav.classList.toggle('open', open);
      root.classList.toggle('menu-open', open);
      behind.forEach(function (el) { if (el) el.inert = open; });
    };
    btn.addEventListener('click', function () { setMenu(btn.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && nav.classList.contains('open')) { setMenu(false); btn.focus(); }
    });
    win.matchMedia('(min-width: 1200px)').addEventListener('change', function (m) { if (m.matches) setMenu(false); });
  }

  /* ---------------------------------------------------------------- loops run only while they are on screen */
  if ('IntersectionObserver' in win) {
    var seen = new IntersectionObserver(function (es) {
      es.forEach(function (e) { e.target.classList.toggle('in-view', e.isIntersecting && !doc.hidden); });
    });
    each('.cta, .proof-duct, .wrong, main .duct.flow', function (el) { seen.observe(el); });
  }

  /* ---------------------------------------------------------------- before / after: the brush is the handle */
  each('.ba', function (ba) {
    var pairs = (ba.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var view = ba.querySelector('.ba-view'), range = ba.querySelector('input[type="range"]');
    var before = ba.querySelector('.ba-before'), after = ba.querySelector('.ba-after'), count = ba.querySelector('.ba-count');
    var i = 0;
    function set(v) { view.style.setProperty('--pos', v + '%'); view.style.setProperty('--turn', (v * 9).toFixed(0)); }
    function show(n) {
      i = (n + pairs.length) % pairs.length;
      before.src = img + pairs[i] + '-before.webp';
      after.src = img + pairs[i] + '-after.webp';
      before.alt = 'Before: job ' + (i + 1); after.alt = 'After: job ' + (i + 1);
      if (count) count.textContent = 'Job ' + (i + 1) + ' of ' + pairs.length;
      var next = pairs[(i + 1) % pairs.length];
      new Image().src = img + next + '-before.webp'; new Image().src = img + next + '-after.webp';
    }
    if (range) { range.addEventListener('input', function () { set(range.value); }); set(range.value); }
    var p = ba.querySelector('.ba-prev'), n = ba.querySelector('.ba-next');
    if (p) p.addEventListener('click', function () { show(i - 1); });
    if (n) n.addEventListener('click', function () { show(i + 1); });
  });

  /* ---------------------------------------------------------------- the scroll story
     p runs 0..4: 0 the dryer struggles · 1 assessment · 2 brushing · 3 verification · 4 done.
     Scroll sets p; dragging the brush, its arrow keys and the step buttons set the scroll. */
  function story(box) {
    var stage = box.querySelector('[data-stage]'), world = stage.querySelector('.world');
    var chapters = Array.prototype.slice.call(box.querySelectorAll('.chapter'));
    var list = box.querySelector('.chapters'), panel = box.querySelector('.chapters-in');
    var line = world.querySelector('#rw-centre'), len = line.getTotalLength();
    var grip = stage.querySelector('[data-grip]'), hint = stage.querySelector('[data-hint]');
    var gauge = stage.querySelector('[data-gauge]'), needle = gauge.querySelector('.gauge-needle'), tag = gauge.querySelector('[data-gauge-tag]');
    var brush = world.querySelector('.rw-brush'), spin = brush.querySelector('.spin'), rod = world.querySelector('.rw-rod');
    var clean = world.querySelector('.rw-clean'), fill = world.querySelector('.rw-airfill');
    var flap = world.querySelector('.rw-flap'), flapLint = world.querySelectorAll('.rw-flaplint');
    var puff = world.querySelector('.rw-puff'), heat = world.querySelector('.rw-heat');
    var airs = world.querySelectorAll('.rw-air'), marks = world.querySelectorAll('.rw-mark');
    var buttons = stage.querySelectorAll('[data-go]');
    var clumps = Array.prototype.map.call(world.querySelectorAll('.rw-clump'), function (g) {
      var d = g.dataset;
      return { g: g, s: +d.s, x: +d.x, y: +d.y, r: +d.r, k: +d.k, tx: +d.tx, ty: +d.ty, was: -1 };
    });
    var PARK = 66, END = len - 26, HINGE = '1546 84', FULL = 3.8;
    var anchors = [0, 1, 2, 3, 4], scale = 1, seenW = 600, maxCam = 1400, endCam = 1300;
    var shown = 0, target = 0, frame = 0, last = 0, visible = true;
    var drag = null, glide = null, current = -1, touched = false;

    function measure() {
      var top = scrollTop(), vh = win.innerHeight, wide = win.innerWidth >= 1100;
      var hdr = parseFloat(getComputedStyle(stage).top) || 76, h = stage.clientHeight, w = stage.clientWidth;
      var zoneTop = wide ? hdr : hdr + h, zone = vh - zoneTop, enter = zoneTop + zone * (wide ? .7 : .72);
      scale = h / 640; seenW = w / scale;
      maxCam = Math.max(0, 2200 - seenW);
      endCam = clamp(1610 - seenW * .43, 0, maxCam);
      anchors[0] = 0;
      if (wide && panel && getComputedStyle(panel).position === 'sticky' && panel.offsetHeight < list.offsetHeight - 40) {
        // the three steps stand still beside the drawing: the length of their column sets the pace
        var from = list.getBoundingClientRect().top + top - hdr, way = list.offsetHeight - panel.offsetHeight;
        anchors[1] = from - vh * .22; anchors[2] = from + way * .2; anchors[3] = from + way * .72; anchors[4] = from + way * .97;
        return;
      }
      chapters.forEach(function (c, i) {
        anchors[i + 1] = c.querySelector('.step-n').getBoundingClientRect().top + top - enter;
      });
      var bottom = box.getBoundingClientRect().bottom + top;
      anchors[4] = wide ? bottom - vh : bottom - zoneTop - zone * .34;
      for (var i = 1; i < 5; i++) anchors[i] = Math.max(anchors[i], anchors[i - 1] + 40);
    }
    function toP(y) {
      for (var i = 0; i < 4; i++) if (y < anchors[i + 1]) return i + clamp((y - anchors[i]) / (anchors[i + 1] - anchors[i]), 0, 1);
      return 4;
    }
    function toY(p) { var i = Math.min(3, Math.floor(p)); return anchors[i] + (anchors[i + 1] - anchors[i]) * (p - i); }
    function runOf(p) { return PARK + (END - PARK) * span(p, 2.06, 2.96); }   // how far the brush has been
    function pOf(s) { return 2.06 + .9 * clamp((s - PARK) / (END - PARK), 0, 1); }

    function draw(p) {
      var reach = runOf(p), back = soft(span(p, 3.04, 3.42));
      var s = reach - back * 900, pt = line.getPointAtLength(Math.max(s, 0)), at = line.getPointAtLength(reach);
      // camera: rests on the dryer, follows the brush, ends on the hood
      var cam = clamp(at.x - seenW * .44, 0, maxCam);
      cam = cam + (endCam - cam) * soft(span(reach, END - 420, END));
      world.style.transform = 'translate3d(' + (-cam * scale).toFixed(1) + 'px,0,0)';
      // the tool
      brush.setAttribute('transform', 'translate(' + pt.x.toFixed(1) + ' ' + pt.y.toFixed(1) + ')');
      spin.setAttribute('transform', 'rotate(' + (s * 2.6).toFixed(1) + ')');
      brush.style.opacity = back < 1 ? 1 : 0;
      rod.style.strokeDasharray = (back < 1 ? Math.max(s - 8, 0) : 0).toFixed(1) + ' 4000';
      clean.style.strokeDasharray = (p > 2.05 ? reach : 0).toFixed(1) + ' 4000';
      // lint: caught by the bristles, drawn back along the duct
      clumps.forEach(function (c) {
        var t = p < 2.05 ? 0 : span(reach + 16, Math.min(c.s, END - 62), Math.min(c.s + 74, END + 12));
        if (t === c.was) return;
        c.was = t;
        var pull = 46 * t * t, k = c.k * (1 - .75 * t);
        c.g.setAttribute('transform', 'translate(' + (c.x - c.tx * pull).toFixed(1) + ' ' + (c.y - c.ty * pull).toFixed(1) + ') rotate(' + (c.r - 150 * t).toFixed(1) + ') scale(' + k.toFixed(3) + ')');
        c.g.style.opacity = (1 - t * t).toFixed(2);
      });
      Array.prototype.forEach.call(marks, function (m, i) {
        m.style.opacity = (span(p, 1.12 + i * .2, 1.24 + i * .2) * (1 - span(p, 2.0, 2.1))).toFixed(2);
      });
      // the hood
      var nudge = 12 * span(reach, END - 60, END) * (1 - back), open = soft(span(p, 3.14, 3.5));
      flap.setAttribute('transform', 'rotate(' + (-(nudge + 64 * open)).toFixed(1) + ' ' + HINGE + ')');
      Array.prototype.forEach.call(flapLint, function (l) { l.style.opacity = 1 - span(p, 2.92, 3.04); });
      var burst = span(p, 2.94, 3.3);
      puff.style.opacity = (burst > 0 && burst < 1 ? Math.sin(burst * Math.PI) : 0).toFixed(2);
      puff.setAttribute('transform', 'translate(' + (burst * 70).toFixed(1) + ' ' + (burst * burst * 60).toFixed(1) + ')');
      // air
      fill.style.strokeDasharray = (len * soft(span(p, 3.1, 3.46))).toFixed(1) + ' 4000';
      airs[0].style.opacity = span(p, 3.36, 3.5).toFixed(2);
      airs[1].style.opacity = span(p, 3.44, 3.6).toFixed(2);
      heat.style.opacity = (1 - span(p, 2.1, 2.5)).toFixed(2);
      // the gauge: a word, never a number. A small swing when the test starts, a full one when the air returns
      var test = span(p, 1.0, 1.6), swing = Math.sin(test * Math.PI * 4) * (1 - test) * 15;
      var clear = span(p, 3.3, 3.74), over = Math.sin(clear * Math.PI) * 10 * clear;
      needle.setAttribute('transform', 'rotate(' + (-48 + swing + 96 * soft(clear) + over).toFixed(1) + ' 88 96)');
      var isClear = clear > .55;
      if (gauge.classList.contains('is-clear') !== isClear) {
        gauge.classList.toggle('is-clear', isClear);
        gauge.setAttribute('aria-label', 'Airflow gauge: ' + (isClear ? 'clear' : 'restricted'));
        tag.textContent = isClear ? 'After' : 'Before';
      }
      // the grip sits on the brush
      var g = line.getPointAtLength(reach);
      grip.style.transform = 'translate(' + ((g.x - cam) * scale).toFixed(1) + 'px,' + (g.y * scale).toFixed(1) + 'px)';
      grip.classList.toggle('on', p < 3.04);
      grip.classList.toggle('idle', !touched && p < 2.05);
      var value = Math.round((reach - PARK) / (END - PARK) * 100);
      grip.setAttribute('aria-valuenow', value);
      grip.setAttribute('aria-valuetext', p > 3.5 ? 'Vent clear, air running' : value < 3 ? 'At the dryer' : value < 14 ? 'In the elbow' : value < 97 ? 'Along the run' : 'At the exterior hood');
      hint.classList.toggle('on', p < 2.9);
      var step = Math.min(3, Math.floor(p + .001));
      if (step !== current) {
        current = step;
        chapters.forEach(function (c, i) { c.classList.toggle('is-current', i + 1 === step); });
        Array.prototype.forEach.call(buttons, function (b, i) { if (i + 1 === step) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current'); });
      }
      live(p);
    }
    function live(p) {
      var on = visible && !doc.hidden && !calm.matches;
      stage.classList.toggle('is-live', on && p < 2.6);
      stage.classList.toggle('is-flowing', on && p > 3.3);
    }
    var STILL = [0, 1.7, 2.5, FULL];

    function tick(now) {
      frame = 0;
      var dt = Math.min(50, now - last || 16); last = now;
      if (drag) {
        // the brush chases the pointer along the duct; the camera follows, so holding it ahead keeps it running
        var r = stage.getBoundingClientRect(), a = line.getPointAtLength(drag.s), b = line.getPointAtLength(Math.min(drag.s + 150, len));
        var bx = drag.s > len - 150 ? 1 : b.x - a.x, by = drag.s > len - 150 ? 0 : b.y - a.y, n = Math.hypot(bx, by) || 1;
        var cam = -parseFloat((world.style.transform.match(/\(([-\d.]+)px/) || [0, 0])[1]);
        var ox = drag.x - r.left - (a.x * scale - cam), oy = drag.y - drag.top - a.y * scale;   // the strip may slide up to its pinned place meanwhile
        if (!drag.moved) { ox = oy = 0; }
        var pull = clamp((ox * bx + oy * by) / n / scale, -170, 170);
        drag.s = clamp(drag.s + pull * dt / 150, PARK, END);
        shown = target = pOf(drag.s);
        glide = target;
        if (drag.s >= END - 1) finish();
      }
      if (glide !== null) {
        var y = toY(glide), cur = scrollTop(), step = (y - cur) * (1 - Math.exp(-dt / 130));
        if (Math.abs(y - cur) < 2) { win.scrollTo(0, y); if (!drag) glide = null; }
        else win.scrollTo(0, cur + (Math.abs(step) < 1 ? (step < 0 ? -1 : 1) : step));
      }
      if (!drag) {
        // after a drag the picture holds until the page has caught up
        var now2 = toP(scrollTop());
        target = held !== null && glide !== null ? Math.max(held, glide) : now2;
        if (glide === null) held = null;
        shown += (target - shown) * (1 - Math.exp(-dt / 95));
        if (Math.abs(target - shown) < .0008) shown = target;
      }
      draw(shown);
      if (drag || glide !== null || shown !== target) ask();
    }
    var held = null;
    function ask() { if (!frame && (visible || drag || glide !== null)) { if (!last) last = performance.now(); frame = requestAnimationFrame(tick); } }

    function follow() {
      if (calm.matches && !drag) { shown = target = STILL[Math.min(3, Math.floor(toP(scrollTop())))]; draw(shown); return; }
      if (!frame) last = 0;
      ask();
    }
    function go(p) {                                              // move the page to a moment of the story
      if (calm.matches) { win.scrollTo(0, toY(p)); follow(); return; }
      held = null; glide = p; if (!frame) last = 0; ask();
    }
    function finish() { if (drag) release(); held = shown; glide = FULL; }
    function release() {
      if (!drag) return;
      var d = drag; drag = null; held = shown;
      grip.classList.remove('dragging');
      if (grip.hasPointerCapture && grip.hasPointerCapture(d.id)) grip.releasePointerCapture(d.id);
    }

    grip.tabIndex = 0;
    grip.addEventListener('pointerdown', function (e) {
      if (e.button) return;
      touched = true;
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY, x0: e.clientX, y0: e.clientY, top: stage.getBoundingClientRect().top, s: runOf(shown), moved: false };
      try { grip.setPointerCapture(e.pointerId); } catch (err) { /* the pointer is already gone */ }
      grip.classList.add('dragging');
    });
    grip.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      drag.x = e.clientX; drag.y = e.clientY;
      if (!drag.moved && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) > 5) { drag.moved = true; if (!frame) last = 0; ask(); }
    });
    grip.addEventListener('pointerup', function () { var still = drag && !drag.moved; if (still) { drag = null; grip.classList.remove('dragging'); go(shown < 2.4 ? 2.5 : shown < 2.8 ? 2.93 : FULL); } else release(); });
    grip.addEventListener('pointercancel', function () { if (drag && !drag.moved) { drag = null; grip.classList.remove('dragging'); } else release(); });
    grip.addEventListener('dragstart', function (e) { e.preventDefault(); });
    grip.addEventListener('keydown', function (e) {
      var base = glide !== null ? glide : toP(scrollTop()), v = clamp((base - 2.06) / .9, 0, 1), to = null;
      if (e.key === 'ArrowRight' || e.key === 'ArrowUp') to = v + .06;
      else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') to = (base > 3 ? 1.06 : v) - .06;
      else if (e.key === 'PageUp') to = v + .25;
      else if (e.key === 'PageDown') to = v - .25;
      else if (e.key === 'Home') to = 0;
      else if (e.key === 'End') to = 2;
      if (to === null) return;
      e.preventDefault(); touched = true;
      go(v >= .999 && to > 1 || to === 2 ? FULL : 2.06 + .9 * clamp(to, 0, 1));
    });
    Array.prototype.forEach.call(buttons, function (b) {
      b.addEventListener('click', function () { go([0, 1.75, 2.5, FULL][+b.getAttribute('data-go')]); });
    });
    var cue = box.querySelector('.cue');
    if (cue) cue.addEventListener('click', function (e) { e.preventDefault(); go(1.5); });

    // the visitor always wins over an automatic glide
    ['wheel', 'touchstart'].forEach(function (t) {
      win.addEventListener(t, function (e) { if (!drag && glide !== null && !(e.target.closest && e.target.closest('[data-grip]'))) { glide = null; held = null; } }, { passive: true });
    });
    win.addEventListener('keydown', function (e) { if (glide !== null && e.target !== grip && /^(Arrow|Page|Home|End| )/.test(e.key)) { glide = null; held = null; } });

    win.addEventListener('scroll', function () { if (!drag) follow(); }, { passive: true });
    var redo = function () { measure(); follow(); };
    win.addEventListener('resize', redo);
    win.addEventListener('load', redo);
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(redo);
    if (calm.addEventListener) calm.addEventListener('change', redo);
    doc.addEventListener('visibilitychange', function () { live(shown); });
    if ('IntersectionObserver' in win) new IntersectionObserver(function (es) {
      visible = es[es.length - 1].isIntersecting; live(shown); if (visible) follow();
    }).observe(stage);

    measure();
    shown = target = calm.matches ? STILL[Math.min(3, Math.floor(toP(scrollTop())))] : toP(scrollTop());
    draw(shown);
  }
  each('[data-story]', story);

  /* ---------------------------------------------------------------- inner pages: things that follow the scroll */
  var followers = [];
  each('[data-steprun]', function (el) {                          // the brush clears the run while the section passes
    var items = el.querySelectorAll('li');
    followers.push(function (vh) {
      var r = el.getBoundingClientRect(), tall = win.innerWidth < 900;
      var p = calm.matches ? 1 : tall ? clamp((vh * .62 - r.top) / r.height, 0, 1) : clamp((vh * .84 - r.top) / (vh * .56), 0, 1);
      el.style.setProperty('--p', p.toFixed(4));
      var reach = tall ? r.top + 24 + p * (r.height - 24) : p * win.innerWidth;
      Array.prototype.forEach.call(items, function (li) {
        var b = li.getBoundingClientRect();
        li.classList.toggle('done', p >= 1 || reach > (tall ? b.top + 20 : b.left + 30));
      });
    });
  });
  each('[data-rail]', function (el) {                             // the article rail fills up as you read
    var links = Array.prototype.slice.call(el.querySelectorAll('a'));
    var heads = links.map(function (a) { return doc.getElementById(a.getAttribute('href').slice(1)); });
    followers.push(function (vh) {
      if (!el.offsetHeight) return;
      var line = vh * .42, now = -1, end = doc.querySelector('.prose').getBoundingClientRect();
      heads.forEach(function (h, i) { if (h.getBoundingClientRect().top < line) now = i; });
      links.forEach(function (a, i) { a.classList.toggle('past', i <= now); if (i === now) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current'); });
      // the clean part ends between the current heading and the next one, in step with the text
      var box = el.querySelector('ol').getBoundingClientRect();
      function mid(i) { var b = links[i].getBoundingClientRect(); return b.top + b.height / 2 - box.top; }
      var a0 = now < 0 ? 0 : mid(now), a1 = now + 1 < links.length ? mid(now + 1) : box.height;
      var t0 = now < 0 ? end.top : heads[now].getBoundingClientRect().top, t1 = now + 1 < heads.length ? heads[now + 1].getBoundingClientRect().top : end.bottom;
      el.style.setProperty('--p', clamp((a0 + (a1 - a0) * clamp((line - t0) / (t1 - t0 || 1), 0, 1)) / box.height, 0, 1).toFixed(4));
    });
  });
  if (followers.length) {
    var due = false, runAll = function () { due = false; var vh = win.innerHeight; followers.forEach(function (f) { f(vh); }); };
    var askAll = function () { if (!due) { due = true; requestAnimationFrame(runAll); } };
    win.addEventListener('scroll', askAll, { passive: true });
    win.addEventListener('resize', askAll);
    win.addEventListener('load', askAll);
    runAll();
  }

  /* ---------------------------------------------------------------- booking: the row of reviews */
  each('[data-row]', function (row) {
    var bar = row.nextElementSibling, prev = bar.querySelector('[data-row-prev]'), next = bar.querySelector('[data-row-next]');
    function by(d) { row.scrollBy({ left: d * (row.firstElementChild.offsetWidth + 20) * (row.clientWidth > 900 ? 2 : 1), behavior: calm.matches ? 'auto' : 'smooth' }); }
    prev.addEventListener('click', function () { by(-1); });
    next.addEventListener('click', function () { by(1); });
  });

  /* ---------------------------------------------------------------- contact: the duct clears as the form fills up */
  each('[data-formrun]', function (duct) {
    var form = duct.parentNode.querySelector('form'), need = form.querySelectorAll('[required]'), picks = form.querySelectorAll('[name="service"]');
    function count() {
      var n = 0;
      Array.prototype.forEach.call(need, function (f) { if (f.value.trim() && f.checkValidity()) n++; });
      if (Array.prototype.some.call(picks, function (p) { return p.checked; })) n++;
      duct.style.setProperty('--prog', (n / (need.length + 1)).toFixed(3));
    }
    form.addEventListener('input', count); form.addEventListener('change', count);
    count();
  });

  /* ---------------------------------------------------------------- gallery: filters, and a photo at full size */
  var shots = Array.prototype.slice.call(doc.querySelectorAll('.gallery .shot'));
  if (shots.length) {
    var showing = shots, tabs = doc.querySelectorAll('.filters button');
    var arrange = function (key) {
      showing = shots.filter(function (s) { var on = !key || s.dataset.k === key; s.hidden = !on; return on; });
      showing.forEach(function (s, i) { s.classList.toggle('big', i % 11 === 0 || i % 11 === 6); });
    };
    Array.prototype.forEach.call(tabs, function (b) {
      b.addEventListener('click', function () {
        Array.prototype.forEach.call(tabs, function (x) { x.setAttribute('aria-pressed', String(x === b)); });
        arrange(b.dataset.f);
      });
    });
    arrange('');
    var box = doc.querySelector('dialog.lightbox');
    if (box && box.showModal) {
      var pic = box.querySelector('img'), cap = box.querySelector('.lb-cap'), num = box.querySelector('.lb-count'), at = 0;
      var open = function (i) {
        at = (i + showing.length) % showing.length;
        var im = showing[at].querySelector('img');
        pic.width = im.getAttribute('width'); pic.height = im.getAttribute('height');
        pic.src = im.src; pic.alt = im.alt;
        cap.textContent = showing[at].querySelector('.shot-cap').textContent;
        num.textContent = 'Photo ' + (at + 1) + ' of ' + showing.length;
        [1, showing.length - 1].forEach(function (d) { new Image().src = showing[(at + d) % showing.length].querySelector('img').src; });
        if (!box.open) { box.showModal(); root.classList.add('menu-open'); }
      };
      shots.forEach(function (b) { b.addEventListener('click', function () { open(showing.indexOf(b)); }); });
      box.querySelector('.lb-prev').addEventListener('click', function () { open(at - 1); });
      box.querySelector('.lb-next').addEventListener('click', function () { open(at + 1); });
      box.querySelector('.lb-close').addEventListener('click', function () { box.close(); });
      box.addEventListener('keydown', function (e) {
        if (e.key === 'ArrowLeft') { e.preventDefault(); open(at - 1); }
        if (e.key === 'ArrowRight') { e.preventDefault(); open(at + 1); }
      });
      box.addEventListener('close', function () { root.classList.remove('menu-open'); if (showing[at]) { showing[at].focus(); } });
      var view = box.querySelector('.lb-view'), x0 = null, y0 = 0;
      view.addEventListener('pointerdown', function (e) { x0 = e.clientX; y0 = e.clientY; });
      view.addEventListener('pointerup', function (e) {
        if (x0 === null) return;
        var dx = e.clientX - x0; x0 = null;
        if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(e.clientY - y0)) open(at + (dx < 0 ? 1 : -1));
      });
      view.addEventListener('pointercancel', function () { x0 = null; });
      view.addEventListener('dragstart', function (e) { e.preventDefault(); });
    }
  }
})();
