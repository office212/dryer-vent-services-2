/* CASEBOOK. Things on the table are handled: the loupe, the print viewer, the stack of index cards.
   Everything stays readable when this file does not run (see DESIGN.md, 5 and 7). */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement, body = doc.body;
  var IMG = body.getAttribute('data-img') || '../img/';
  var calmQuery = matchMedia('(prefers-reduced-motion: reduce)');
  var mouse = matchMedia('(hover: hover) and (pointer: fine)').matches;
  function calm() { return calmQuery.matches; }
  function $(sel, el) { return (el || doc).querySelector(sel); }
  function $$(sel, el) { return Array.prototype.slice.call((el || doc).querySelectorAll(sel)); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }

  /* ------------------------------------------------------------ frames that only wide screens show */
  var wide = matchMedia('(min-width: 700px)').matches;
  if (wide) $$('img[data-wide-eager]').forEach(function (im) { im.loading = 'eager'; });

  /* ------------------------------------------------------------ photos further down the page
     Browsers start on lazy photos two or three screens early. On a phone these wait until they are half a screen away. */
  (function () {
    var waiting = $$('.later');
    function near(el) { el.classList.add('near'); }
    if (!('IntersectionObserver' in window)) { waiting.forEach(near); return; }
    var watch = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { watch.unobserve(e.target); near(e.target); } });
    }, { rootMargin: (wide ? 1000 : 420) + 'px 0px' });
    waiting.forEach(function (el) { watch.observe(el); });
  })();

  /* ------------------------------------------------------------ menu */
  var header = $('.site-header'), nav = doc.getElementById('site-nav');
  var toggles = $$('[aria-controls="site-nav"]'), opener = null, closing = 0;
  var word = $('.menu-word'), behind = [doc.getElementById('main'), $('.site-footer'), $('.dock')].filter(Boolean);
  function menuIsOpen() { return root.classList.contains('menu-open'); }
  function setMenu(open, instant) {
    if (!nav || open === menuIsOpen()) return;
    clearTimeout(closing);
    toggles.forEach(function (b) { b.setAttribute('aria-expanded', String(open)); });
    behind.forEach(function (el) { el.inert = open; });
    if (word) word.textContent = open ? 'Close' : 'Menu';
    if (open) {
      root.style.setProperty('--header-h', header.offsetHeight + 'px');
      nav.classList.remove('is-closing');
      nav.classList.add('is-open');
      root.classList.add('menu-open');
      nav.scrollTop = 0;
      $('.menu-button').focus({ preventScroll: true });
    } else {
      nav.classList.remove('is-open');
      if (!instant && !calm()) nav.classList.add('is-closing');
      closing = setTimeout(function () {
        nav.classList.remove('is-closing');
        root.classList.remove('menu-open');
        if (opener) opener.focus({ preventScroll: true });
      }, instant || calm() ? 0 : 240);
    }
  }
  toggles.forEach(function (b) {
    b.addEventListener('click', function () {
      var open = b.getAttribute('aria-expanded') !== 'true';
      if (open) opener = b;
      setMenu(open);
    });
  });
  doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && menuIsOpen()) setMenu(false); });
  var wideNav = matchMedia('(min-width: 1180px)');
  if (wideNav.addEventListener) wideNav.addEventListener('change', function () { opener = null; setMenu(false, true); });

  /* ------------------------------------------------------------ header and dock */
  var dock = $('.dock'), footer = $('.site-footer'), ticking = false;
  function onScroll() {
    ticking = false;
    var y = window.scrollY;
    header.classList.toggle('is-stuck', y > 90);
    if (dock) dock.classList.toggle('is-up', y > innerHeight * .75 && footer.getBoundingClientRect().top > innerHeight - 40);
  }
  addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
  onScroll();

  /* ------------------------------------------------------------ grease marks draw themselves once */
  $$('.typed-list--checks').forEach(function (l) { l.setAttribute('data-draw', ''); });
  var marks = $$('[data-draw]');
  if ('IntersectionObserver' in window) {
    var draw = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        draw.unobserve(e.target);
        e.target.classList.add('is-drawn');
        doc.dispatchEvent(new CustomEvent('drawn', { detail: e.target }));
      });
    }, { threshold: .5 });
    marks.forEach(function (m) { draw.observe(m); });
  } else marks.forEach(function (m) { m.classList.add('is-drawn'); });

  /* ------------------------------------------------------------ the loupe
     A lens holding a clone of the sheet, enlarged and shifted so that the point under the lens sits at its centre.
     With a mouse it follows the pointer. On the hero sheet it also lies on the sheet at rest, and on a touch screen
     a finger can pick it up and slide it over the frames. */
  function Loupe(sheet) {
    var src = $('.sheet-body', sheet), strip = $('.strip', sheet);
    var hero = sheet.classList.contains('sheet--hero');
    if (!src || (!mouse && !hero)) return;
    var zoom = 2.2, el, lens, view, r = 98, box = {}, built = false, raf = 0, last = 0;
    var x = 0, y = 0, tx = 0, ty = 0, over = false, held = false, touched = false;

    function build() {
      if (built) return;
      built = true;
      el = doc.createElement('div'); el.className = 'loupe'; el.setAttribute('aria-hidden', 'true');
      lens = doc.createElement('div'); lens.className = 'loupe-lens';
      view = doc.createElement('div'); view.className = 'loupe-view'; view.inert = true;
      // copied inside a <template>, where images do not start to load
      var bench = doc.createElement('template'); bench.innerHTML = src.outerHTML;
      var copy = bench.content.firstElementChild;
      // frames that this screen does not show would only cost a download 
      if (!matchMedia('(min-width: 700px)').matches) $$('.wide-only', copy).forEach(function (li) { li.remove(); });
      // the copy is only a picture: no links in it, and no second set of alt texts
      $$('a', copy).forEach(function (a) {
        var s = doc.createElement('span'); s.className = a.className; s.innerHTML = a.innerHTML; a.replaceWith(s);
      });
      $$('img', copy).forEach(function (i) { i.loading = 'eager'; i.alt = ''; });
      view.appendChild(copy); lens.appendChild(view); el.appendChild(lens); sheet.appendChild(el);
      measure();
      if (!mouse) hold();
    }
    function measure() {
      if (!built) return;
      r = el.offsetWidth / 2;
      box = { x: src.offsetLeft, y: src.offsetTop, w: src.offsetWidth, h: src.offsetHeight };
      box.stripBottom = box.y + (strip.getBoundingClientRect().bottom - src.getBoundingClientRect().top);
      view.style.width = box.w + 'px';
    }
    function rest() { return { x: box.x + box.w - r * .7, y: box.stripBottom - r * .96 }; }
    function paint() {
      el.style.transform = 'translate3d(' + x.toFixed(1) + 'px,' + y.toFixed(1) + 'px,0)';
      view.style.transform = 'translate3d(' + (r - (x - box.x) * zoom).toFixed(1) + 'px,' + (r - (y - box.y) * zoom).toFixed(1) + 'px,0) scale(' + zoom + ')';
    }
    function tick(t) {
      var dt = Math.min(48, t - last || 16); last = t;
      var k = 1 - Math.exp(-dt / (over || held ? 46 : 190));   // quick under the hand, slow when it is put back
      x += (tx - x) * k; y += (ty - y) * k;
      if (Math.abs(tx - x) + Math.abs(ty - y) < .3) { x = tx; y = ty; raf = 0; paint(); return; }
      paint();
      raf = requestAnimationFrame(tick);
    }
    function go(px, py, jump) {
      tx = px; ty = py;
      if (jump || calm()) { cancelAnimationFrame(raf); raf = 0; x = tx; y = ty; paint(); return; }
      if (!raf) { last = performance.now(); raf = requestAnimationFrame(tick); }
    }
    function at(e) { var b = sheet.getBoundingClientRect(); return { x: e.clientX - b.left, y: e.clientY - b.top }; }
    function putBack() {
      sheet.classList.remove('is-louping');
      if (hero) { var p = rest(); go(p.x, p.y); } else if (el) el.classList.remove('is-on');
    }

    if (mouse) {
      src.addEventListener('pointerenter', function (e) {
        if (e.pointerType === 'touch') return;
        build(); measure(); touched = over = true;
        var p = at(e), shown = el.classList.contains('is-on');
        el.classList.add('is-on'); sheet.classList.add('is-louping');
        go(p.x, p.y, !shown);
      });
      src.addEventListener('pointermove', function (e) { if (over) { var p = at(e); go(p.x, p.y); } });
      src.addEventListener('pointerleave', function () { if (over) { over = false; putBack(); } });
    }
    // keyboard: the loupe goes to the frame that has the focus
    src.addEventListener('focusin', function (e) {
      var f = e.target.closest('.frame');
      if (!f || over || !mouse || !f.matches(':focus-visible')) return;
      build(); measure(); touched = true;
      var a = f.getBoundingClientRect(), b = sheet.getBoundingClientRect(), shown = el.classList.contains('is-on');
      el.classList.add('is-on');
      go(a.left - b.left + a.width / 2, a.top - b.top + a.height / 2, !shown);
    });
    src.addEventListener('focusout', function (e) { if (el && !over && !src.contains(e.relatedTarget)) putBack(); });

    // touch: pick the loupe up; it rides above the finger so the finger never covers the picture
    function hold() {
      var ox = 0, oy = 0, sx = 0, sy = 0, moved = false;
      el.classList.add('is-loose');
      el.addEventListener('pointerdown', function (e) {
        e.preventDefault(); measure();
        try { el.setPointerCapture(e.pointerId); } catch (err) { /* a pointer that is already gone */ }
        held = touched = true; moved = false; sx = e.clientX; sy = e.clientY;
        var p = at(e); ox = x - p.x; oy = y - p.y;
      });
      el.addEventListener('pointermove', function (e) {
        if (!held) return;
        if (!moved && Math.hypot(e.clientX - sx, e.clientY - sy) < 6) return;
        if (!moved) { moved = true; el.classList.add('is-held'); }
        var p = at(e);
        go(clamp(p.x + ox, box.x + 6, box.x + box.w - 6), clamp(p.y + Math.min(oy, -r * .7), box.y + 10, box.stripBottom - 10));
      });
      function drop(e) {
        if (!held) return;
        held = false; el.classList.remove('is-held');
        if (moved || e.type === 'pointercancel') return;
        // a tap on the lens is a tap on the frame below it
        el.style.pointerEvents = 'none';
        var below = doc.elementFromPoint(e.clientX, e.clientY), f = below && below.closest('.frame');
        el.style.pointerEvents = '';
        if (f) f.click();
      }
      el.addEventListener('pointerup', drop);
      el.addEventListener('pointercancel', drop);
    }

    if (hero) {
      // the invitation: the loupe passes once over the ringed pair, then lies down in the corner
      var start = function () {
        build();
        var p = rest(), ringed = $('.mark--ring', sheet);
        if (!touched && !calm() && ringed && scrollY < innerHeight * .4) {
          var a = ringed.closest('.frame').getBoundingClientRect(), b = sheet.getBoundingClientRect();
          go(a.right - b.left, a.top - b.top + a.height * .52, true);
          el.classList.add('is-on');
          setTimeout(function () { if (!touched) { var q = rest(); go(q.x, q.y); } }, 1500);
        } else if (!touched) { go(p.x, p.y, true); el.classList.add('is-on'); }
      };
      var soon = function () { setTimeout(start, calm() ? 0 : 900); };
      if (doc.readyState === 'complete') soon(); else addEventListener('load', soon);
    }
    addEventListener('resize', function () {
      if (!built) return;
      measure();
      if (hero && !over && !held) { var p = rest(); go(p.x, p.y, true); }
    });
    doc.addEventListener('drawn', function (e) {
      if (view && sheet.contains(e.detail)) $$('.mark', view).forEach(function (m) { m.classList.add('is-drawn'); });
    });
  }
  $$('.sheet[data-loupe]').forEach(Loupe);

  // arrow keys walk the frames of a sheet
  $$('.strip').forEach(function (strip) {
    strip.addEventListener('keydown', function (e) {
      var frames = $$('.frame', strip).filter(function (f) { return f.offsetWidth; }), i = frames.indexOf(e.target);
      var cols = getComputedStyle(strip).gridTemplateColumns.split(' ').length;
      var step = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -cols, ArrowDown: cols }[e.key];
      if (i < 0 || !step || !frames[i + step]) return;
      e.preventDefault(); frames[i + step].focus();
    });
  });

  /* ------------------------------------------------------------ the before/after divider */
  function Divider(el) {
    var range = $('.compare-range', el), run = 0, down = false;
    function set(v) { v = clamp(v, 0, 100); el.style.setProperty('--pos', v + '%'); range.value = v; }
    function stop() { cancelAnimationFrame(run); }
    function fromX(e) { var b = el.getBoundingClientRect(); set((e.clientX - b.left) / b.width * 100); }
    range.addEventListener('input', function () { stop(); set(+range.value); });
    el.addEventListener('pointerdown', function (e) {
      if (e.button || el.classList.contains('is-single')) return;
      stop(); down = true;
      try { el.setPointerCapture(e.pointerId); } catch (err) { /* synthetic pointer */ }
      fromX(e); range.focus({ preventScroll: true });
    });
    el.addEventListener('pointermove', function (e) { if (down) fromX(e); });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (n) { el.addEventListener(n, function () { down = false; }); });
    return {
      set: set, stop: stop,
      // all before, then the divider crosses once and settles in the middle
      sweep: function () {
        stop();
        if (calm()) { set(50); return; }
        var t0 = performance.now() + 420, stops = [[0, 100], [900, 8], [1500, 50]];
        set(100);
        (function step(t) {
          var p = Math.max(0, t - t0), i = p < 900 ? 0 : 1, a = stops[i], b = stops[i + 1];
          var k = clamp((p - a[0]) / (b[0] - a[0]), 0, 1);
          k = k < .5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
          set(a[1] + (b[1] - a[1]) * k);
          if (p < 1500) run = requestAnimationFrame(step);
        })(performance.now());
      }
    };
  }

  // the inline print: arrows change the job
  $$('[data-proof]').forEach(function (p) {
    var pairs = p.getAttribute('data-pairs').split(','), total = p.getAttribute('data-total'), i = 0, divider = Divider($('.compare', p));
    if (pairs.length < 2) return;
    function show(n) {
      i = (n + pairs.length) % pairs.length;
      var b = $('.compare-before', p), a = $('.compare-after', p), job = 'Job ' + parseInt(pairs[i].slice(2), 10) + ' of ' + total;
      b.src = IMG + pairs[i] + '-before.webp'; a.src = IMG + pairs[i] + '-after.webp';
      b.alt = job + ', before'; a.alt = job + ', after';
      $('.proof-count', p).textContent = job;
      divider.stop(); divider.set(50);
    }
    $('.proof-prev', p).addEventListener('click', function () { show(i - 1); });
    $('.proof-next', p).addEventListener('click', function () { show(i + 1); });
  });

  /* ------------------------------------------------------------ the print viewer */
  var viewer = doc.getElementById('viewer');
  if (viewer && viewer.showModal) (function () {
    var stage = $('.compare', viewer), print = $('.viewer-print', viewer), count = $('.viewer-count', viewer);
    var prev = $('.viewer-prev', viewer), next = $('.viewer-next', viewer), divider = Divider(stage);
    var pairs = viewer.getAttribute('data-pairs').split(','), list = [], i = 0, ticket = 0;
    var firstAlt = { before: viewer.getAttribute('data-alt-before'), after: viewer.getAttribute('data-alt-after') };

    function picture(src, alt, cls) { var im = new Image(); im.className = cls; im.alt = alt; im.src = src; return im; }
    function pairItem(name, n) {
      return {
        cap: 'Job ' + (n + 1) + ' of ' + pairs.length, pair: true,
        make: function () {
          return ['after', 'before'].map(function (s) {
            return picture(IMG + name + '-' + s + '.webp', n ? 'Job ' + (n + 1) + ' of ' + pairs.length + ', ' + s : firstAlt[s], 'compare-' + s);
          });
        }
      };
    }
    function photoItem(f) {
      return { cap: f.getAttribute('data-caption'), pair: false, make: function () { return [picture(f.href, f.getAttribute('data-caption'), 'compare-photo')]; } };
    }
    function show(n, done) {
      i = (n + list.length) % list.length;
      var item = list[i], pics = item.make(), mine = ++ticket, shown = false;
      divider.stop();
      function place() {
        if (shown || mine !== ticket) return;
        shown = true;
        $$('img, .compare-clip', stage).forEach(function (x) { x.remove(); });
        stage.classList.toggle('is-single', !item.pair);
        viewer.classList.toggle('is-single-view', !item.pair);
        if (item.pair) {
          var clip = doc.createElement('span'); clip.className = 'compare-clip'; clip.appendChild(pics[1]);
          stage.insertBefore(clip, stage.firstChild); stage.insertBefore(pics[0], clip);
          print.style.setProperty('--ar', '.6667');
        } else {
          stage.insertBefore(pics[0], stage.firstChild);
          print.style.setProperty('--ar', (pics[0].naturalWidth || 2) / (pics[0].naturalHeight || 3));
        }
        count.textContent = item.cap;
        prev.setAttribute('aria-label', item.pair ? 'Previous job' : 'Previous photo');
        next.setAttribute('aria-label', item.pair ? 'Next job' : 'Next photo');
        prev.hidden = next.hidden = list.length < 2;
        if (done) done();
        if (item.pair) divider.sweep();
      }
      Promise.all(pics.map(function (p) { return p.decode ? p.decode().catch(function () {}) : 0; })).then(place);
      setTimeout(place, 900);   // a slow line still gets the print, developing as it arrives
    }
    function open(frame) {
      var name = frame.getAttribute('data-pair'), at = 0;
      if (name) { list = pairs.map(pairItem); at = pairs.indexOf(name); }
      else {
        var same = $$('.frame[data-group="' + frame.getAttribute('data-group') + '"]').filter(function (f) { return f.offsetWidth; });
        list = same.map(photoItem); at = same.indexOf(frame);
      }
      show(at, function () {
        var bar = innerWidth - root.clientWidth;
        root.classList.add('viewer-open'); body.style.paddingRight = bar ? bar + 'px' : '';
        viewer.showModal(); viewer.scrollTop = 0;
        // the print starts where the frame lies on the sheet
        var a = $('.frame-pic', frame).getBoundingClientRect(), b = print.getBoundingClientRect();
        var w = print.offsetWidth, h = print.offsetHeight;
        print.style.animation = 'none'; b = print.getBoundingClientRect();
        print.style.setProperty('--fx', (a.left + a.width / 2 - b.left - w / 2) + 'px');
        print.style.setProperty('--fy', (a.top + a.height / 2 - b.top - h / 2) + 'px');
        print.style.setProperty('--fs', a.width / w);
        void print.offsetWidth; print.style.animation = '';
      });
    }
    doc.addEventListener('click', function (e) {
      var f = e.target.closest && e.target.closest('a.frame');
      if (!f || e.metaKey || e.ctrlKey || e.shiftKey || e.button) return;
      e.preventDefault(); open(f);
    });
    prev.addEventListener('click', function () { show(i - 1); });
    next.addEventListener('click', function () { show(i + 1); });
    $('.viewer-close', viewer).addEventListener('click', function () { viewer.close(); });
    viewer.addEventListener('click', function (e) { if (e.target === viewer || e.target.classList.contains('viewer-in')) viewer.close(); });
    viewer.addEventListener('keydown', function (e) {
      if (!viewer.classList.contains('is-single-view')) return;   // on a pair the arrow keys move the divider
      if (e.key === 'ArrowLeft') show(i - 1); else if (e.key === 'ArrowRight') show(i + 1);
    });
    viewer.addEventListener('close', function () {
      ticket++; divider.stop();
      root.classList.remove('viewer-open'); body.style.paddingRight = '';
    });
  })();

  /* ------------------------------------------------------------ the stack of index cards */
  $$('[data-stack]').forEach(function (stack) {
    var order = $$('.index-card', stack), all = order.slice(), n = all.length;
    var wrap = stack.parentNode, count = $('.stack-count', wrap), busy = false, drag = null;
    function lay() {
      order.forEach(function (c, k) {
        c.setAttribute('data-pos', k);
        c.setAttribute('aria-hidden', String(k > 0));
        c.style.transform = '';
      });
      count.textContent = (all.indexOf(order[0]) + 1) + ' / ' + n;
    }
    function away(dir, dy) { return 'translate(' + dir * (stack.offsetWidth * 1.15) + 'px,' + (dy || -20) + 'px) rotate(' + dir * 14 + 'deg)'; }
    function flick(dir, dy) {
      if (busy) return;
      var top = order[0];
      if (calm()) { order.push(order.shift()); lay(); return; }
      busy = true;
      top.classList.remove('is-dragging'); top.classList.add('is-leaving');
      top.style.transform = away(dir, dy);
      setTimeout(function () {
        // it goes under the pile, without crossing it
        top.classList.remove('is-leaving'); top.classList.add('is-dragging');
        order.push(order.shift()); lay();
        void top.offsetWidth; top.classList.remove('is-dragging');
        busy = false;
      }, 300);
    }
    function back() {
      if (busy) return;
      var card = order[n - 1];
      order.unshift(order.pop());
      if (calm()) { lay(); return; }
      card.classList.add('is-entering'); lay();
      card.style.transform = away(-1);
      void card.offsetWidth;
      card.classList.remove('is-entering'); card.style.transform = '';
    }
    $('.stack-next', wrap).addEventListener('click', function () { flick(1); });
    $('.stack-prev', wrap).addEventListener('click', back);
    stack.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowRight') flick(1); else if (e.key === 'ArrowLeft') back(); else return;
      e.preventDefault();
    });
    stack.addEventListener('pointerdown', function (e) {
      if (busy || e.button || !order[0].contains(e.target)) return;
      drag = { id: e.pointerId, x: e.clientX, y: e.clientY, dx: 0, dy: 0, t: performance.now() };
    });
    stack.addEventListener('pointermove', function (e) {
      if (!drag || e.pointerId !== drag.id) return;
      drag.dx = e.clientX - drag.x; drag.dy = e.clientY - drag.y;
      if (!drag.on) {
        if (Math.abs(drag.dx) < 6) return;
        drag.on = true; order[0].classList.add('is-dragging');
        try { stack.setPointerCapture(e.pointerId); } catch (err) { /* synthetic pointer */ }
      }
      order[0].style.transform = 'translate(' + drag.dx + 'px,' + drag.dy * .35 + 'px) rotate(' + drag.dx / 28 + 'deg)';
    });
    function up(e) {
      if (!drag || e.pointerId !== drag.id) return;
      var d = drag; drag = null;
      if (!d.on) return;
      var speed = Math.abs(d.dx) / (performance.now() - d.t);
      order[0].classList.remove('is-dragging');
      if (e.type === 'pointerup' && (Math.abs(d.dx) > 90 || (speed > .5 && Math.abs(d.dx) > 24))) flick(d.dx < 0 ? -1 : 1, d.dy * .6);
      else order[0].style.transform = '';
    }
    stack.addEventListener('pointerup', up);
    stack.addEventListener('pointercancel', up);
    lay();
  });

  /* ------------------------------------------------------------ the typed line under a sheet names the frame you are on */
  $$('.sheet').forEach(function (sh) {
    var line = $('[data-cap]', sh); if (!line || !mouse) return;
    var idle = line.textContent;
    function name(e) { var f = e.target.closest('a.frame'); if (f) line.textContent = f.getAttribute('data-caption') || idle; }
    sh.addEventListener('pointerover', name); sh.addEventListener('focusin', name);
    sh.addEventListener('pointerleave', function () { line.textContent = idle; });
  });

  /* which of a list of headings is being read: marks its link in the list */
  function follow(links, targets) {
    if (!links.length) return;
    var busy = false;
    function look() {
      busy = false;
      var at = -1;
      targets.forEach(function (t, i) { if (t && t.getBoundingClientRect().top < innerHeight * .34) at = i; });
      links.forEach(function (a, i) { a.classList.toggle('is-here', i === at); });
    }
    addEventListener('scroll', function () { if (!busy) { busy = true; requestAnimationFrame(look); } }, { passive: true });
    look();
  }
  function target(a) { return doc.getElementById(decodeURIComponent(a.hash.slice(1))); }

  /* ------------------------------------------------------------ article: progress and contents */
  var text = $('.reading .prose'), bar = $('.progress');
  if (text && bar) {
    var toc = $('.toc'), links = $$('.toc a'), due = false;
    if (toc && !matchMedia('(min-width: 1180px)').matches) toc.open = false;
    var read = function () {
      due = false;
      var b = text.getBoundingClientRect();
      bar.style.setProperty('--read', clamp((innerHeight * .6 - b.top) / b.height, 0, 1).toFixed(4));
    };
    addEventListener('scroll', function () { if (!due) { due = true; requestAnimationFrame(read); } }, { passive: true });
    addEventListener('resize', read); read();
    follow(links, links.map(target));
  }

  /* ------------------------------------------------------------ FAQ: everything open beside the index; one at a time on a phone */
  var faq = $('.interview .faq');
  if (faq) {
    var qs = $$('.qa', faq), jumps = $$('.q-index a');
    if (!matchMedia('(min-width: 960px)').matches) qs.forEach(function (q, i) { q.open = i === 0 || '#' + q.id === location.hash; });
    jumps.forEach(function (a) { a.addEventListener('click', function () { var q = target(a); if (q) q.open = true; }); });
    follow(jumps, qs);
  }

  /* ------------------------------------------------------------ find an article */
  var find = doc.getElementById('find'), list = $('[data-find]');
  if (find && list) {
    var stories = $$('.story', list), total = stories.length;
    var words = stories.map(function (s) { return s.textContent.toLowerCase(); });
    find.addEventListener('input', function () {
      var q = find.value.toLowerCase().split(/\s+/).filter(Boolean), n = 0;
      stories.forEach(function (s, i) {
        // "towels" also finds "towel"
        var hit = q.every(function (w) { return words[i].indexOf(w.length > 3 ? w.replace(/s$/, '') : w) > -1; });
        s.hidden = !hit; if (hit) n++;
      });
      list.classList.toggle('is-finding', q.length > 0);
      $('.find-count').textContent = q.length ? n + ' of ' + total + ' articles' : total + ' articles';
      $('.find-none').hidden = n > 0;
    });
  }

  /* ------------------------------------------------------------ contact form: says what is missing, beside the field */
  var form = doc.getElementById('contact-form');
  if (form) (function () {
    var ids = ['name', 'email', 'zip', 'phone', 'phone2'], boxes = $$('[name="service"]', form);
    function digits(v) { return v.replace(/\D/g, ''); }
    function problem(id) {
      var v = form.elements[id].value.trim();
      if (!v) return { name: 'Enter your full name.', email: 'Enter your email.', zip: 'Enter your ZIP code.', phone: 'Enter your phone number.', phone2: 'Enter your phone number again.' }[id];
      if (id === 'email' && !/^\S+@\S+\.\S+$/.test(v)) return 'Check the email: it should look like name@example.com.';
      if (id === 'zip' && digits(v).length < 5) return 'A ZIP code has 5 digits.';
      if (id === 'phone' && digits(v).length < 10) return 'A phone number has 10 digits.';
      if (id === 'phone2' && digits(v) !== digits(form.elements.phone.value)) return 'The two phone numbers are different.';
      return '';
    }
    function say(id, msg) {
      var p = doc.getElementById(id + '-err'); p.textContent = msg; p.hidden = !msg;
      if (id !== 'service') form.elements[id].setAttribute('aria-invalid', String(!!msg));
      return !msg;
    }
    function services() { return say('service', boxes.some(function (b) { return b.checked; }) ? '' : 'Select at least one service.'); }
    ids.forEach(function (id) {
      var f = form.elements[id];
      f.addEventListener('blur', function () { if (f.value.trim()) say(id, problem(id)); });
      f.addEventListener('input', function () { if (f.getAttribute('aria-invalid') === 'true') say(id, problem(id)); });
    });
    boxes.forEach(function (b) { b.addEventListener('change', function () { if (b.checked) services(); }); });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var bad = ids.filter(function (id) { return !say(id, problem(id)); }), ok = services();
      if (bad.length) form.elements[bad[0]].focus(); else if (!ok) boxes[0].focus();
    });
  })();
})();
