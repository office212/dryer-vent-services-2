/* 13 · POSTER. The behaviour, in the order of DESIGN.md:
   1 header, menu   2 grid lines, grid switch   3 figures: count once, drift   4 services: the cursor photo / tap to open
   5 diptych   6 quotes   7 questions   8 lightbox
   Everything is readable without this file. Loops run only while they have something to do, and never in a hidden tab. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement, body = doc.body;
  var IMG = body.getAttribute('data-img') || '../img/';
  var calm = window.matchMedia('(prefers-reduced-motion: reduce)');
  var wide = window.matchMedia('(min-width: 900px)');
  function $(s, c) { return (c || doc).querySelector(s); }
  function $$(s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); }
  function listen(mq, fn) { if (mq.addEventListener) mq.addEventListener('change', fn); else mq.addListener(fn); }
  function pad(n) { return (n < 10 ? '0' : '') + n; }
  function wipe(el, dir) {                                    // the one transition for anything that is swapped
    if (calm.matches || !el.animate) return;
    var from = dir < 0 ? 'inset(0 0 0 100%)' : dir > 0 ? 'inset(0 100% 0 0)' : 'inset(0 0 100% 0)';
    el.animate([{ clipPath: from }, { clipPath: 'inset(0 0 0 0)' }], { duration: 380, easing: 'cubic-bezier(.16, 1, .3, 1)' });
  }
  function swipe(el, fn) {                                    // horizontal only; vertical scrolling stays with the page
    var x = null, y = 0;
    el.addEventListener('pointerdown', function (e) { x = e.clientX; y = e.clientY; });
    window.addEventListener('pointerup', function (e) {
      if (x === null) return;
      var dx = e.clientX - x, dy = e.clientY - y; x = null;
      if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(dy) * 1.4) fn(dx < 0 ? 1 : -1);
    });
    window.addEventListener('pointercancel', function () { x = null; });
    el.addEventListener('dragstart', function (e) { e.preventDefault(); });
  }

  /* ------------------------------------------------ 1 header, menu */
  var header = $('[data-header]'), menuBtn = $('.menu-btn'), nav = $('#site-nav');
  if (menuBtn && nav && header) {
    var narrow = window.matchMedia('(max-width: 1099px)');
    $$('.nav-list li', nav).forEach(function (li, i) { li.style.setProperty('--i', i); });
    var setMenu = function (open, focus) {
      menuBtn.setAttribute('aria-expanded', String(open));
      $('.menu-txt', menuBtn).textContent = open ? 'Close' : 'Menu';
      nav.classList.toggle('is-open', open);
      header.classList.toggle('menu-open', open);
      root.style.overflow = open ? 'hidden' : '';
      ['main', '.site-footer', '.grid-float'].forEach(function (s) { var el = $(s); if (el) el.inert = open; });
      if (!open && focus) menuBtn.focus();
    };
    menuBtn.addEventListener('click', function () { setMenu(menuBtn.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setMenu(false); });
    doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('is-open')) setMenu(false, true); });
    listen(narrow, function () { setMenu(false); });
  }

  /* ------------------------------------------------ 2 grid lines, grid switch */
  $$('.gridlines, .grid-overlay').forEach(function (g) { $$('i', g).forEach(function (l, i) { l.style.setProperty('--i', i); }); });
  var fields = $$('.field').filter(function (f) { return $('.gridlines', f); });
  if ('IntersectionObserver' in window) {
    var arrive = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('is-in'); arrive.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -18% 0px' });
    fields.forEach(function (f) { arrive.observe(f); });
  } else fields.forEach(function (f) { f.classList.add('is-in'); });

  var switches = $$('[data-grid]');
  function setGrid(on) {
    root.classList.toggle('show-grid', on);
    switches.forEach(function (b) { b.setAttribute('aria-pressed', String(on)); });
  }
  switches.forEach(function (b) { b.addEventListener('click', function () { setGrid(!root.classList.contains('show-grid')); }); });
  doc.addEventListener('keydown', function (e) {
    if (e.key !== 'g' && e.key !== 'G' || e.metaKey || e.ctrlKey || e.altKey) return;
    if (e.target.closest && e.target.closest('input, textarea, select, [contenteditable]')) return;
    setGrid(!root.classList.contains('show-grid'));
  });

  /* ------------------------------------------------ 3 figures */
  // Count up once. The final value is in the HTML; years start close to their value so they never read as a wrong year for long.
  function count(el) {
    var final = el.getAttribute('data-count'), out = $('.num-v', el), m = /^([\d,.]+)(.*)$/.exec(final);
    if (!out || !m) return;
    var value = parseFloat(m[1].replace(/,/g, '')), decimals = (m[1].split('.')[1] || '').length, comma = m[1].indexOf(',') > -1;
    var year = !comma && !decimals && value > 1900 && value < 2100, from = year ? value - 20 : 0, t0 = null, D = 900;
    out.style.minWidth = out.getBoundingClientRect().width + 'px';       // the line never jumps while it counts
    requestAnimationFrame(function step(t) {
      if (t0 === null) t0 = t;
      var k = Math.min(1, (t - t0) / D), v = from + (value - from) * (k === 1 ? 1 : 1 - Math.pow(2, -10 * k));
      var s = decimals ? v.toFixed(decimals) : String(Math.round(v));
      if (comma) s = s.replace(/\B(?=(\d{3})+$)/g, ',');
      out.innerHTML = (k === 1 ? final : s + m[2]).replace(/,/g, '<span class="num-c">,</span>');
      if (k < 1) requestAnimationFrame(step); else out.style.minWidth = '';
    });
  }
  if ('IntersectionObserver' in window && !calm.matches) {
    var counter = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { counter.unobserve(e.target); count(e.target); } });
    }, { threshold: .35 });
    $$('.num[data-count]').forEach(function (n) { counter.observe(n); });
  }

  // Drift: giant numerals move a little against the scroll. Transform only, only while on screen.
  var drifters = [];
  $$('.hero-figs .num-v').forEach(function (el, i) { drifters.push({ el: el, box: el.closest('.fig'), kind: 'rise', by: [5, 16, 12][i] || 12 }); });
  $$('.step-no span').forEach(function (el, i) { drifters.push({ el: el, box: el.closest('.step'), kind: 'rise', by: 16 + i * 5 }); });
  $$('[data-drift]').forEach(function (el) { drifters.push({ el: el, box: el.closest('.field'), kind: 'pass', by: 100 * parseFloat(el.getAttribute('data-drift')) }); });
  if (drifters.length && 'IntersectionObserver' in window) {
    var live = [], asked = false;
    var drift = function () {
      asked = false;
      var vh = window.innerHeight;
      live.forEach(function (d) {
        var r = d.box.getBoundingClientRect(), y;
        if (calm.matches) { d.el.style.transform = ''; return; }
        if (d.kind === 'rise') {                              // starts sunk into its edge, stands clear once past the middle
          y = d.by * Math.max(0, Math.min(1, (r.bottom - vh * .3) / (vh * .7)));
        } else y = d.by * (2 * Math.max(0, Math.min(1, (vh - r.top) / (vh + r.height))) - 1);
        d.el.style.transform = 'translate3d(0,' + y.toFixed(2) + '%,0)';
      });
    };
    var ask = function () { if (!asked && live.length) { asked = true; requestAnimationFrame(drift); } };
    var seen = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        drifters.forEach(function (d) {
          if (d.box !== e.target) return;
          var at = live.indexOf(d);
          if (e.isIntersecting && at < 0) live.push(d); else if (!e.isIntersecting && at > -1) live.splice(at, 1);
        });
      });
      ask();
    });
    drifters.forEach(function (d) { seen.observe(d.box); });
    window.addEventListener('scroll', ask, { passive: true });
    window.addEventListener('resize', ask);
    listen(calm, ask);
  }

  // the header becomes a compact bar once the page has moved
  if (header) {
    var foot = $('.site-footer'), float = $('.grid-float'), stuck = false, onScroll = function () {
      var now = window.pageYOffset > (stuck ? 4 : 24);
      if (now !== stuck) { stuck = now; header.classList.toggle('is-stuck', stuck); }
      var end = foot && foot.getBoundingClientRect().bottom < window.innerHeight + 130;
      if (float) float.classList.toggle('is-off', !stuck || end);   // never on top of the hero figures or beside its twin in the footer
    };
    window.addEventListener('scroll', onScroll, { passive: true });
    onScroll();
  }

  /* ------------------------------------------------ 4 services: the signature */
  $$('[data-svc]').forEach(function (svc) {
    var rows = $$('.svc-row', svc), frame = $('.svc-frame', svc), hole = $('.svc-frame-ph', svc);
    var capNo = $('.svc-frame-cap b', svc), capText = $('.svc-frame-cap span', svc);
    var photos = [], active = -1, loose = false, focused = false, near = false, running = false, last = 0;
    var now = { x: 0, y: 0, s: .6, r: -3 }, aim = { x: 0, y: 0, s: .6, r: -3 }, mouse = { x: 0, y: 0 }, lean = 0, placed = false;
    var range = doc.createRange(), ruler = { t: null, w: 0 };

    /* the photo frame, 900px and up */
    function build() {                                        // the photos are the ones already in the rows
      if (photos.length) return;
      rows.forEach(function (row) {
        var src = $('.svc-ph img', row), im = doc.createElement('img');
        im.src = src.getAttribute('src'); im.alt = ''; im.width = src.width; im.height = src.height; im.decoding = 'async';
        im.style.objectPosition = src.style.objectPosition;
        hole.appendChild(im); photos.push(im);
      });
    }
    function show(i) {
      if (i === active || i < 0 || !photos.length) return;
      var dir = i > active ? 1 : -1, first = active < 0;
      rows.forEach(function (r, n) { r.classList.toggle('is-active', n === i); });
      photos.forEach(function (p, n) {
        p.classList.toggle('is-on', n === i || n === active);
        p.style.zIndex = n === i ? 2 : 1;
      });
      if (!first && !calm.matches && photos[i].animate) {
        photos[i].animate([{ clipPath: dir > 0 ? 'inset(100% 0 0 0)' : 'inset(0 0 100% 0)' }, { clipPath: 'inset(0 0 0 0)' }],
          { duration: 340, easing: 'cubic-bezier(.16, 1, .3, 1)' });
      }
      active = i;
      capNo.textContent = rows[i].getAttribute('data-no');
      capText.textContent = $('.svc-title', rows[i]).textContent;
    }
    function dock() {                                         // small, in the two empty columns beside the active row
      var W = svc.clientWidth, g = parseFloat(getComputedStyle(rows[0]).columnGap) || 20, col = (W - 11 * g) / 12;
      var fw = frame.offsetWidth, fh = frame.offsetHeight, s = Math.min(.8, (2 * col + g) / fw), row = rows[Math.max(0, active)];
      aim.s = s; aim.r = -3;
      aim.x = 7 * (col + g) + (2 * col + g - fw) / 2;
      var mid = row.offsetTop + row.offsetHeight / 2, half = fh * s / 2;
      mid = Math.max(half - row.offsetHeight * .2, Math.min(svc.clientHeight - half + row.offsetHeight * .2, mid));
      aim.y = mid - fh / 2;
    }
    function follow() {                                       // beside the pointer, always inside the screen
      var b = svc.getBoundingClientRect(), fw = frame.offsetWidth, fh = frame.offsetHeight;
      var title = $('.svc-title', rows[Math.max(0, active)]), text = $('.svc-panel', rows[Math.max(0, active)]).getBoundingClientRect().left;
      if (ruler.t !== title) { ruler.t = title; range.selectNodeContents(title); ruler.w = range.getBoundingClientRect().width; }
      var clear = b.left + title.offsetLeft + ruler.w + 44;    // never on top of the title you are pointing at
      var x = Math.max(mouse.x + 34, clear + Math.min(0, mouse.x - clear) * .06), y = mouse.y - fh * .56;
      if (mouse.x > text - 20 || x + fw > window.innerWidth - 22) x = mouse.x - fw - 34;   // over the text: the other side of the pointer
      y = Math.max(76, Math.min(window.innerHeight - fh - 26, y));
      aim.x = x - b.left; aim.y = y - b.top; aim.s = 1; aim.r = -3 + lean;
    }
    function paint() {
      frame.style.transform = 'translate3d(' + now.x.toFixed(1) + 'px,' + now.y.toFixed(1) + 'px,0) rotate(' + now.r.toFixed(2) + 'deg) scale(' + now.s.toFixed(4) + ')';
    }
    function tick(t) {
      if (!near || !wide.matches || doc.hidden) { running = false; return; }
      var dt = Math.min(50, t - last || 16); last = t;
      if (loose) follow(); else dock();
      var k = 1 - Math.pow(loose ? .0016 : .004, dt / 400), before = now.x;
      now.x += (aim.x - now.x) * k; now.y += (aim.y - now.y) * k; now.s += (aim.s - now.s) * k;
      lean += (Math.max(-7, Math.min(7, (now.x - before) / dt * 9)) - lean) * .12;
      now.r += (aim.r - now.r) * k;
      paint();
      if (Math.abs(aim.x - now.x) + Math.abs(aim.y - now.y) + Math.abs(aim.s - now.s) * 100 + Math.abs(aim.r - now.r) + Math.abs(lean) < .15) { running = false; return; }
      requestAnimationFrame(tick);
    }
    function wake() {
      if (!wide.matches || !near) return;
      if (!placed || calm.matches) {                          // first time, or reduce motion: straight to the dock
        loose = loose && !calm.matches;
        dock(); now.x = aim.x; now.y = aim.y; now.s = aim.s; now.r = -3; paint(); placed = true;
        frame.classList.add('is-ready');
      }
      if (!running && !calm.matches) { running = true; last = 0; requestAnimationFrame(tick); }
    }
    function nearest() {                                      // at rest the frame keeps to the row in the middle of the screen
      var best = 0, d = 1e9;
      rows.forEach(function (r, i) {
        var b = r.getBoundingClientRect(), v = Math.abs((b.top + b.bottom) / 2 - window.innerHeight * .5);
        if (v < d) { d = v; best = i; }
      });
      return best;
    }
    function setLoose(on) { loose = on && !calm.matches; frame.classList.toggle('is-loose', loose); }

    var list = $('.svc-list', svc);
    list.addEventListener('pointermove', function (e) {
      if (e.pointerType !== 'mouse' || !wide.matches) return;
      mouse.x = e.clientX; mouse.y = e.clientY;
      var row = e.target.closest('.svc-row');
      if (row) show(rows.indexOf(row));
      setLoose(true); wake();
    });
    list.addEventListener('pointerleave', function () { setLoose(false); wake(); });
    rows.forEach(function (row, i) {
      $('.svc-link', row).addEventListener('focus', function (e) {
        focused = e.target.matches(':focus-visible');
        if (focused && wide.matches) { build(); setLoose(false); show(i); wake(); }
      });
      $('.svc-link', row).addEventListener('blur', function () { focused = false; });
    });
    window.addEventListener('scroll', function () {
      if (!near || !wide.matches) return;
      if (loose) {                                            // the page moved under a still pointer
        var el = doc.elementFromPoint(mouse.x, mouse.y), row = el && el.closest('.svc-row');
        if (row && svc.contains(row)) show(rows.indexOf(row)); else setLoose(false);
      } else if (!focused) show(nearest());
      wake();
    }, { passive: true });
    window.addEventListener('resize', function () { ruler.t = null; placed = false; wake(); });
    doc.addEventListener('visibilitychange', wake);
    listen(calm, function () { setLoose(false); placed = false; wake(); });
    new IntersectionObserver(function (es) {
      near = es[0].isIntersecting;
      if (near && wide.matches) { build(); if (active < 0) show(nearest()); wake(); }
    }, { rootMargin: '200px 0px' }).observe(svc);
    listen(wide, function () { if (wide.matches && near) { build(); show(nearest()); placed = false; wake(); } });

    /* under 900px: a tap opens the row with its photo, one at a time; the row you touched stays under your thumb */
    function open(i, on) {
      var top = rows[i].getBoundingClientRect().top;
      rows.forEach(function (r, n) {
        var o = on && n === i;
        r.classList.toggle('is-open', o);
        $('.svc-toggle', r).setAttribute('aria-expanded', String(o));
      });
      window.scrollBy(0, rows[i].getBoundingClientRect().top - top);
    }
    rows.forEach(function (row, i) {
      $('.svc-toggle', row).addEventListener('click', function () { open(i, !row.classList.contains('is-open')); });
      $('.svc-link', row).addEventListener('click', function (e) {
        if (wide.matches || !e.detail || e.metaKey || e.ctrlKey || row.classList.contains('is-open')) return;  // Enter always follows the link
        e.preventDefault(); open(i, true);
      });
    });
  });

  /* ------------------------------------------------ 5 diptych */
  $$('[data-dip]').forEach(function (dip) {
    var pairs = (dip.getAttribute('data-pairs') || '').split(',').filter(Boolean), i = 0, turn = 0;
    var before = $('.dip-before', dip), after = $('.dip-after', dip), no = $('.dip-no', dip), stage = $('.dip-pair', dip), colour = $('.dip-colour', dip);
    var alts = [before.alt, after.alt];
    function load(src) {
      return new Promise(function (ok) { var im = new Image(); im.onload = im.onerror = ok; im.src = src; });
    }
    function go(step) {
      i = (i + step + pairs.length) % pairs.length;
      var mine = ++turn, a = IMG + pairs[i] + '-before.webp', b = IMG + pairs[i] + '-after.webp', job = i;
      no.textContent = pad(i + 1);
      wipe(no, 0);
      Promise.all([load(a), load(b)]).then(function () {      // both sides change together, so a pair is never mixed
        if (mine !== turn) return;
        before.src = a; after.src = b;
        before.alt = job ? 'Job ' + (job + 1) + ', before' : alts[0];
        after.alt = job ? 'Job ' + (job + 1) + ', after' : alts[1];
        wipe(before, step); wipe(after, step);
        load(IMG + pairs[(job + step + pairs.length) % pairs.length] + '-before.webp');
      });
    }
    $('.dip-prev', dip).addEventListener('click', function () { go(-1); });
    $('.dip-next', dip).addEventListener('click', function () { go(1); });
    stage.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') { e.preventDefault(); go(1); } else if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
    });
    swipe(stage, go);
    colour.addEventListener('click', function () {
      var on = colour.getAttribute('aria-pressed') !== 'true';
      colour.setAttribute('aria-pressed', String(on)); dip.classList.toggle('is-colour', on);
    });
  });

  /* ------------------------------------------------ 6 quotes */
  $$('[data-quotes]').forEach(function (box) {
    var items = $$('.quote', box), at = $('.quotes-i', box), i = 0;
    function go(step) {
      items[i].classList.remove('is-on');
      i = (i + step + items.length) % items.length;
      items[i].classList.add('is-on');
      at.textContent = i + 1;
      wipe($('blockquote', items[i]), step);
    }
    $('.quotes-prev', box).addEventListener('click', function () { go(-1); });
    $('.quotes-next', box).addEventListener('click', function () { go(1); });
    swipe($('.quotes-list', box), go);
  });

  /* ------------------------------------------------ 7 questions: one open at a time where <details name> is not supported */
  if (!('name' in doc.createElement('details'))) $$('.faq').forEach(function (faq) {
    faq.addEventListener('toggle', function (e) {
      if (e.target.open) $$('details[open]', faq).forEach(function (d) { if (d !== e.target) d.open = false; });
    }, true);
  });

  /* ------------------------------------------------ 8 gallery: open a photo large, in colour */
  var light = $('dialog.lightbox');
  if (light && light.showModal) {
    $$('.gallery .shot').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = $('img', b), big = $('img', light), text = $('p', light);
        big.src = im.currentSrc || im.src; big.alt = im.alt;
        if (text) text.textContent = im.alt;
        light.showModal();
      });
    });
    light.addEventListener('click', function (e) { if (e.target === light) light.close(); });
  }
})();
