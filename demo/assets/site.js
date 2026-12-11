/* Dryer Vent Services, design demo. One small script for every page. */
(function () {
  'use strict';

  /* ---- Menu ---- */
  var burger = document.getElementById('burger');
  var nav = document.getElementById('nav');
  if (burger && nav) {
    var setOpen = function (open) {
      nav.classList.toggle('open', open);
      burger.setAttribute('aria-expanded', open ? 'true' : 'false');
      document.body.classList.toggle('menu-open', open);
    };
    burger.addEventListener('click', function () {
      setOpen(burger.getAttribute('aria-expanded') !== 'true');
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') setOpen(false);
    });
    window.addEventListener('resize', function () {
      if (window.innerWidth > 1060) setOpen(false);
    });
  }

  /* ---- Before / after ---- */
  var SLIDES = 18;
  var ORDER = [18, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 1];
  function pad(n) { return (n < 10 ? '0' : '') + n; }

  document.querySelectorAll('.cmp').forEach(function (cmp) {
    var stage = cmp.querySelector('.cmp-stage');
    var range = cmp.querySelector('.cmp-range');
    var imgA = cmp.querySelector('.cmp-a');
    var imgB = cmp.querySelector('.cmp-b img');
    var count = cmp.querySelector('.cmp-count b');
    var base = cmp.getAttribute('data-base');
    var idx = 0;

    function setSplit(v) { stage.style.setProperty('--split', v + '%'); }
    range.addEventListener('input', function () { setSplit(range.value); });

    // Pointer drag anywhere on the photo, not only on the handle.
    var dragging = false;
    function fromEvent(e) {
      var r = stage.getBoundingClientRect();
      var x = Math.max(0, Math.min(r.width, e.clientX - r.left));
      var v = Math.round((x / r.width) * 100);
      range.value = v; setSplit(v);
    }
    stage.addEventListener('pointerdown', function (e) {
      dragging = true; fromEvent(e);
      try { stage.setPointerCapture(e.pointerId); } catch (err) {}
    });
    stage.addEventListener('pointermove', function (e) { if (dragging) fromEvent(e); });
    ['pointerup', 'pointercancel'].forEach(function (t) {
      stage.addEventListener(t, function () { dragging = false; });
    });

    function show(i) {
      idx = (i + SLIDES) % SLIDES;
      var n = 'ba' + pad(ORDER[idx]);
      imgA.src = base + n + '-after.webp';
      imgB.src = base + n + '-before.webp';
      if (count) count.textContent = pad(idx + 1);
      range.value = 50; setSplit(50);
    }
    var prev = cmp.querySelector('.cmp-prev');
    var next = cmp.querySelector('.cmp-next');
    if (prev) prev.addEventListener('click', function () { show(idx - 1); });
    if (next) next.addEventListener('click', function () { show(idx + 1); });
  });

  /* ---- Gallery: show the first photos, then the rest on request ---- */
  var grid = document.querySelector('.g-grid');
  if (grid) {
    var items = grid.querySelectorAll('.g-item');
    var step = parseInt(grid.getAttribute('data-more'), 10) || 12;
    var shown = step;
    var btn = document.querySelector('.g-more');
    function apply() {
      items.forEach(function (it, i) { it.classList.toggle('is-hidden', i >= shown); });
      if (btn) btn.hidden = shown >= items.length;
    }
    grid.classList.add('is-clipped');
    apply();
    if (btn) btn.addEventListener('click', function () { shown += step; apply(); });
  }

  /* ---- Booking: the live Housecall Pro window ---- */
  document.querySelectorAll('[data-book]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!window.HCP_SRC) { location.href = '../booking/index.html'; return; }
      if (!window.__hcpLoading) {
        window.__hcpLoading = true;
        var s = document.createElement('script');
        s.src = window.HCP_SRC; s.async = true;
        document.body.appendChild(s);
      }
      var tries = 0;
      var iv = setInterval(function () {
        tries++;
        if (window.HCPWidget && window.HCPWidget.openModal) {
          clearInterval(iv);
          try { window.HCPWidget.openModal(); } catch (e) {}
        } else if (tries > 40) { clearInterval(iv); }
      }, 250);
    });
  });

  /* ---- Contact form: not connected in the demo ---- */
  var form = document.getElementById('contactForm');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var note = form.querySelector('.f-demo');
      if (note) note.hidden = false;
    });
  }

  /* ---- Article contents: mark the section being read ---- */
  var toc = document.querySelectorAll('.toc a');
  if (toc.length && 'IntersectionObserver' in window) {
    var map = {};
    toc.forEach(function (a) { map[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) {
          toc.forEach(function (a) { a.classList.remove('is-on'); });
          var a = map[en.target.id];
          if (a) a.classList.add('is-on');
        }
      });
    }, { rootMargin: '-20% 0px -70% 0px' });
    Object.keys(map).forEach(function (id) {
      var h = document.getElementById(id);
      if (h) io.observe(h);
    });
  }

  /* ---- Quiet reveal on scroll ---- */
  if ('IntersectionObserver' in window && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    var els = document.querySelectorAll('.sh, .run, .rows, .svc-grid, .quotes, .qas, .board, .ticket, .stats, .areas, .arts, .speclist');
    var ro = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        if (en.isIntersecting) { en.target.classList.add('in'); ro.unobserve(en.target); }
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (el) {
      var r = el.getBoundingClientRect();
      if (r.top < window.innerHeight) return; // already on screen: leave as is
      el.classList.add('rv');
      ro.observe(el);
    });
  }
})();
