/* BENTO: phone menu, before/after, services that open in place, process stepper, turning reviews, areas switch, gallery.
   The page reads completely without this file. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var img = doc.body.getAttribute('data-img') || '../img/';
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var $ = function (s, c) { return (c || doc).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || doc).querySelectorAll(s)); };

  // calls fn(true/false) as el enters and leaves the screen
  function onScreen(el, fn, threshold) {
    if (!('IntersectionObserver' in window)) { fn(true); return; }
    new IntersectionObserver(function (es) { fn(es[es.length - 1].isIntersecting); }, { threshold: threshold || 0 }).observe(el);
  }

  /* ---- phone menu ---- */
  var btn = $('.menu-button'), nav = $('#site-nav'), wide = window.matchMedia('(min-width: 1240px)');
  function menu(open, focus) {
    btn.setAttribute('aria-expanded', String(open));
    btn.setAttribute('aria-label', open ? 'Close menu' : 'Menu');
    nav.classList.toggle('open', open);
    root.classList.toggle('menu-open', open);
    $$('main, .site-footer').forEach(function (e) { e.inert = open; });
    if (focus) (open ? $('a', nav) : btn).focus({ preventScroll: true });
  }
  btn.addEventListener('click', function (e) { menu(btn.getAttribute('aria-expanded') !== 'true', e.detail === 0); });
  doc.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) menu(false, true); });
  wide.addEventListener('change', function () { menu(false); });

  /* ---- before / after ---- */
  $$('.ba').forEach(function (ba) {
    var pairs = ba.getAttribute('data-pairs').split(',');
    var view = $('.ba-view', ba), range = $('input', ba), before = $('.ba-before', ba), after = $('.ba-after', ba), count = $('.ba-count', ba);
    var i = 0, touched = false, raf = 0;
    function set(v) { view.style.setProperty('--pos', v + '%'); }
    function preload(n) { ['-before', '-after'].forEach(function (k) { new Image().src = img + pairs[(n + pairs.length) % pairs.length] + k + '.webp'; }); }
    function show(n) {
      touched = true;
      i = (n + pairs.length) % pairs.length;
      before.src = img + pairs[i] + '-before.webp'; after.src = img + pairs[i] + '-after.webp';
      count.textContent = 'Job ' + (i + 1) + ' of ' + pairs.length;
      preload(i + 1);
    }
    range.addEventListener('input', function () { touched = true; cancelAnimationFrame(raf); set(range.value); });
    range.addEventListener('pointerdown', function () { touched = true; cancelAnimationFrame(raf); });
    range.addEventListener('keydown', function (e) {      // steps big enough to see
      var d = { ArrowLeft: -4, ArrowDown: -4, ArrowRight: 4, ArrowUp: 4 }[e.key];
      if (!d) return;
      e.preventDefault(); touched = true; cancelAnimationFrame(raf);
      range.value = +range.value + d; set(range.value);
    });
    $('.ba-prev', ba).addEventListener('click', function () { show(i - 1); });
    $('.ba-next', ba).addEventListener('click', function () { show(i + 1); });
    set(range.value);
    // one small nudge the first time the tile is seen: it says "this moves"
    var done = false;
    onScreen(ba, function (seen) {
      if (!seen || done || touched || reduce.matches) return;
      done = true;
      var t0 = 0;
      raf = requestAnimationFrame(function tick(t) {
        t0 = t0 || t;
        var p = Math.min(1, Math.max(0, (t - t0 - 700) / 1500));
        set(50 + Math.sin(p * Math.PI * 2) * 20 * (1 - p * .35));
        if (p < 1) raf = requestAnimationFrame(tick); else set(range.value);
      });
    }, .5);
  });

  /* ---- services: tiles open in place ---- */
  $$('[data-svcs]').forEach(function (grid) {
    var tiles = $$('.svc', grid), open = null, flip = null;
    var canFlip = window.gsap && window.Flip;
    if (canFlip) gsap.registerPlugin(Flip);
    function apply(t) {
      tiles.forEach(function (x) {
        x.classList.toggle('is-open', x === t);
        $('.svc-toggle', x).setAttribute('aria-expanded', String(x === t));
      });
      grid.classList.toggle('has-open', !!t);
      open = t;
      if (t) {                                             // on the phone the open tile takes as many rows as its text needs
        var cs = getComputedStyle(grid), more = $('.svc-more', t), gap = parseFloat(cs.rowGap);
        var need = more.getBoundingClientRect().bottom - t.getBoundingClientRect().top + 18;
        t.style.setProperty('--span', Math.ceil((need + gap) / (parseFloat(cs.gridAutoRows) + gap)) || 12);
      }
    }
    function set(t) {
      if (flip) { flip.progress(1); flip = null; }
      if (!canFlip || reduce.matches) { apply(t); after(t); return; }
      var was = open, state = Flip.getState(tiles.concat($$('.svc-photo', grid)));
      var h0 = grid.offsetHeight;
      apply(t);
      var h1 = grid.offsetHeight;
      grid.style.height = h1 + 'px';                       // tiles leave the flow while they travel
      if (h0 !== h1) gsap.fromTo(grid, { height: h0 }, { height: h1, duration: .4, ease: 'power3.out' });
      [t, was].forEach(function (x) { if (x) x.style.zIndex = x === t ? 3 : 2; });
      flip = Flip.from(state, {
        duration: .48, ease: 'back.out(1.05)', absolute: tiles, nested: true, scale: false,
        onComplete: function () { flip = null; gsap.killTweensOf(grid); grid.style.height = ''; tiles.forEach(function (x) { x.style.zIndex = ''; }); after(t); }
      });
      // words change size at once, so they come in with the new shape
      tiles.forEach(function (x) { gsap.fromTo($('h3', x), { opacity: 0 }, { opacity: 1, duration: .28, delay: x === t ? .1 : .06, clearProps: 'opacity' }); });
      if (t) gsap.fromTo($('.svc-more', t).children, { opacity: 0, y: 14 }, { opacity: 1, y: 0, duration: .3, stagger: .05, delay: .18, ease: 'power2.out', clearProps: 'opacity,transform' });
    }
    function after(t) {
      if (!t) return;
      var r = t.getBoundingClientRect(), top = $('.site-header').offsetHeight + 8;
      if (r.top < top || r.bottom > innerHeight) window.scrollBy({ top: r.height > innerHeight - top || r.top < top ? r.top - top : Math.min(r.top - top, r.bottom - innerHeight + 12), behavior: reduce.matches ? 'auto' : 'smooth' });
    }
    tiles.forEach(function (t) {
      var a = $('.svc-toggle', t), b = doc.createElement('button');
      b.type = 'button'; b.className = 'svc-toggle'; b.textContent = a.textContent;
      b.setAttribute('aria-expanded', 'false'); b.setAttribute('aria-controls', $('.svc-more', t).id);
      a.replaceWith(b);
      b.addEventListener('click', function () { set(open === t ? null : t); });
    });
    doc.addEventListener('keydown', function (e) {
      if (e.key !== 'Escape' || !open) return;
      var b = $('.svc-toggle', open);
      if (grid.contains(doc.activeElement)) b.focus({ preventScroll: true });
      set(null);
    });
  });

  /* ---- process: three steps drive one drawing ---- */
  var proc = $('.process');
  if (proc) {
    var items = $$('.proc li', proc), step = 0;
    var go = function (n) {
      step = (n + items.length) % items.length;
      proc.setAttribute('data-step', step);
      items.forEach(function (li, k) {
        li.classList.toggle('on', k === step);
        var b = $('button', li); if (k === step) b.setAttribute('aria-current', 'step'); else b.removeAttribute('aria-current');
      });
    };
    items.forEach(function (li, k) { $('button', li).addEventListener('click', function () { go(k); }); });
    $$('[data-next]').forEach(function (b) { b.addEventListener('click', function () { go(step + 1); }); });
    onScreen(proc, function (seen) { proc.classList.toggle('live-on', seen); });
  }

  /* ---- reviews: one tile that turns ---- */
  $$('.live').forEach(function (live) {
    var track = $('.live-track', live), n = track.children.length, pause = $('.live-pause', live), timer = 0;
    var seen = false, hover = false, focus = false, stopped = reduce.matches;
    function at() { return Math.round(track.scrollLeft / track.clientWidth); }
    function to(k) { track.scrollTo({ left: ((k + n) % n) * track.clientWidth, behavior: reduce.matches ? 'auto' : 'smooth' }); }
    function plan() {
      clearInterval(timer);
      if (seen && !hover && !focus && !stopped && !doc.hidden) timer = setInterval(function () { to(at() + 1); }, 7000);
    }
    function mark() { pause.setAttribute('aria-pressed', String(stopped)); }
    $('.live-prev', live).addEventListener('click', function () { to(at() - 1); plan(); });
    $('.live-next', live).addEventListener('click', function () { to(at() + 1); plan(); });
    pause.addEventListener('click', function () { stopped = !stopped; mark(); plan(); });
    live.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') { hover = true; plan(); } });
    live.addEventListener('pointerleave', function () { hover = false; plan(); });
    track.addEventListener('touchstart', function () { stopped = true; mark(); plan(); }, { passive: true });
    live.addEventListener('focusin', function () { focus = live.matches(':has(:focus-visible)'); plan(); });
    live.addEventListener('focusout', function () { focus = false; plan(); });
    doc.addEventListener('visibilitychange', plan);
    window.addEventListener('resize', function () { track.scrollTo({ left: at() * track.clientWidth, behavior: 'auto' }); });
    onScreen(live, function (v) { seen = v; plan(); }, .4);
    mark();
  });

  /* ---- areas: the chosen state takes the wide place; its picture follows the pointer ---- */
  var zones = $$('.zone');
  if (zones.length) {
    var tabs = $$('.switch button');
    var pick = function (k) {
      zones.forEach(function (z, j) { z.classList.toggle('on', j === k); });
      tabs.forEach(function (b, j) { b.setAttribute('aria-pressed', String(j === k)); });
    };
    tabs.forEach(function (b, k) { b.addEventListener('click', function () { pick(k); }); });
    onScreen(zones[0].parentNode, function (v) { if (v && innerWidth > 999) $$('.zone-photo img').forEach(function (m) { m.loading = 'eager'; }); });
    zones.forEach(function (z, k) {
      var photo = $('.zone-photo img', z), text = $('.zone-photo figcaption', z);
      z.addEventListener('click', function (e) { if (!e.target.closest('a')) pick(k); });
      $$('.pill', z).forEach(function (a) {
        var on = function () {
          if (!z.classList.contains('on')) return;
          photo.src = img + a.getAttribute('data-photo'); photo.alt = a.textContent; text.textContent = a.getAttribute('data-text');
        };
        a.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') on(); });
        a.addEventListener('focus', function () { if (a.matches(':focus-visible')) { pick(k); on(); } });
      });
    });
  }

  /* ---- gallery: open a photo large ---- */
  var box = $('dialog.lightbox');
  if (box && box.showModal) {
    $$('.gallery .shot').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = $('img', b);
        $('img', box).src = im.currentSrc || im.src; $('img', box).alt = im.alt; $('p', box).textContent = im.alt;
        box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }
})();
