/* Shared behaviour for every demo page: menu, smooth scroll, text reveals, sliders, and the demo safety switches.
   Every effect starts from finished, readable markup. If a library fails to load, the page simply stays still. */
(function () {
  'use strict';
  var doc = document.documentElement;
  var gsap = window.gsap, ScrollTrigger = window.ScrollTrigger;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = window.matchMedia('(hover: hover) and (pointer: fine)').matches;
  var wide = window.matchMedia('(min-width: 1101px)');
  var motion = !!(gsap && ScrollTrigger) && !reduce;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  if (gsap && ScrollTrigger) gsap.registerPlugin(ScrollTrigger);

  /* ---------- demo safety: nothing is booked, nothing is sent ---------- */
  var toast = $('.toast'), toastTimer = 0;
  function say(msg) {
    if (!toast) return;
    toast.textContent = msg; toast.classList.add('is-on');
    clearTimeout(toastTimer); toastTimer = setTimeout(function () { toast.classList.remove('is-on'); }, 4200);
  }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('[data-demo-book]');
    if (b) { e.preventDefault(); say('Demo: online booking is switched off here. Nothing was booked.'); }
  });
  document.addEventListener('submit', function (e) {
    e.preventDefault(); say('Demo: this form is not sent. Nothing was submitted.');
  }, true);

  /* ---------- smooth scroll (desktop pointers only, never with reduced motion) ---------- */
  var lenis = null;
  if (motion && fine && window.Lenis) {
    lenis = new window.Lenis({ lerp: 0.11, wheelMultiplier: 1 });
    lenis.on('scroll', ScrollTrigger.update);
    gsap.ticker.add(function (t) { lenis.raf(t * 1000); });
    gsap.ticker.lagSmoothing(0);
  }

  /* ---------- top bar + menu ---------- */
  var top = $('.top'), lastY = 0;
  function onScroll() {
    var y = window.scrollY;
    if (top) {
      top.classList.toggle('is-solid', y > 30);
      top.classList.toggle('is-hidden', y > 500 && y > lastY && !doc.classList.contains('menu-open'));
    }
    lastY = y;
    var pr = $('.progress');
    if (pr) {
      var a = $('[data-progress-for]'), r = a ? a.getBoundingClientRect() : null;
      var p = r ? Math.min(1, Math.max(0, (window.innerHeight * 0.5 - r.top) / r.height)) : 0;
      pr.style.setProperty('--p', p.toFixed(4));
    }
  }
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  var menuBtn = $('.menu-btn'), menu = $('.menu');
  function setMenu(open) {
    doc.classList.toggle('menu-open', open);
    if (menuBtn) { menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false'); $('.menu-btn-label', menuBtn).textContent = open ? 'Close' : 'Menu'; }
    if (menu) { if (open) menu.removeAttribute('inert'); else menu.setAttribute('inert', ''); }
    if (lenis) { if (open) lenis.stop(); else lenis.start(); }
    document.body.style.overflow = open ? 'hidden' : '';
  }
  if (menuBtn && menu) {
    menu.setAttribute('inert', '');
    menuBtn.addEventListener('click', function () { setMenu(!doc.classList.contains('menu-open')); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && doc.classList.contains('menu-open')) { setMenu(false); menuBtn.focus(); } });
  }

  /* ---------- page transition: an ember curtain between pages ---------- */
  var curtain = $('.curtain');
  if (curtain && !reduce) {
    if (sessionStorage.getItem('dvs-curtain') === '1') {
      sessionStorage.removeItem('dvs-curtain');
      curtain.style.transition = 'none'; curtain.style.transform = 'translateY(0)';
      requestAnimationFrame(function () { requestAnimationFrame(function () { curtain.style.transition = ''; curtain.style.transform = ''; curtain.classList.add('is-out'); }); });
    }
    document.addEventListener('click', function (e) {
      var a = e.target.closest('a[href]');
      if (!a || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || a.target === '_blank' || a.hasAttribute('data-demo-book')) return;
      var href = a.getAttribute('href');
      if (!href || href.charAt(0) === '#' || /^(tel:|mailto:|https?:)/.test(href)) return;
      e.preventDefault();
      setMenu(false);
      curtain.classList.remove('is-out'); curtain.classList.add('is-in');
      try { sessionStorage.setItem('dvs-curtain', '1'); } catch (err) {}
      setTimeout(function () { window.location.href = a.href; }, 480);
    });
    window.addEventListener('pageshow', function (e) { if (e.persisted) { curtain.classList.remove('is-in'); curtain.classList.add('is-out'); } });
  }

  /* ---------- text: split into masked words without touching inline markup ---------- */
  function split(el, cls) {
    if (el.dataset.done) return $$('.' + cls + ' > i, .' + cls, el);
    el.dataset.done = '1';
    if (!el.hasAttribute('aria-label')) el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
    var walker = document.createTreeWalker(el, NodeFilter.SHOW_TEXT, null), nodes = [], n;
    while ((n = walker.nextNode())) nodes.push(n);
    var out = [];
    nodes.forEach(function (node) {
      var parts = node.nodeValue.split(/(\s+)/), frag = document.createDocumentFragment();
      parts.forEach(function (part) {
        if (!part) return;
        if (/^\s+$/.test(part)) { frag.appendChild(document.createTextNode(' ')); return; }
        var w = document.createElement('span'); w.className = cls; w.setAttribute('aria-hidden', 'true');
        if (cls === 'w') { var i = document.createElement('i'); i.textContent = part; w.appendChild(i); out.push(i); }
        else { w.textContent = part; out.push(w); }
        frag.appendChild(w);
      });
      node.parentNode.replaceChild(frag, node);
    });
    return out;
  }

  if (motion) {
    /* headings rise through a mask, word by word */
    $$('[data-split]').forEach(function (el) {
      var words = split(el, 'w');
      var first = el.getBoundingClientRect().top < window.innerHeight;
      gsap.set(words, { yPercent: 108 });
      gsap.to(words, { yPercent: 0, duration: 1.05, ease: 'expo.out', stagger: 0.045, delay: first ? 0.25 : 0,
        scrollTrigger: first ? null : { trigger: el, start: 'top 86%', once: true } });
    });
    /* blocks fade up in small groups */
    ScrollTrigger.batch('[data-reveal]', { start: 'top 90%', once: true,
      onEnter: function (els) { gsap.to(els, { opacity: 1, y: 0, duration: 1, ease: 'power3.out', stagger: 0.07, overwrite: true }); } });
    $$('[data-reveal]').forEach(function (el) { if (el.getBoundingClientRect().top > window.innerHeight * 0.9) gsap.set(el, { opacity: 0, y: 36 }); });
    /* the statement lights up word by word as you read down the page */
    $$('[data-scrub]').forEach(function (el) {
      var words = split(el, 'sw');
      words.forEach(function (w) { w.style.setProperty('--o', '.16'); });
      ScrollTrigger.create({ trigger: el, start: 'top 82%', end: 'bottom 45%', scrub: true,
        onUpdate: function (self) { var p = self.progress * words.length; words.forEach(function (w, i) { w.style.setProperty('--o', (0.16 + 0.84 * Math.min(1, Math.max(0, p - i))).toFixed(3)); }); } });
    });
    /* photos drift inside their frames */
    $$('[data-parallax]').forEach(function (el) {
      gsap.fromTo(el, { yPercent: -10 }, { yPercent: 0, ease: 'none', scrollTrigger: { trigger: el.parentElement, start: 'top bottom', end: 'bottom top', scrub: true } });
    });
    /* the porthole on the homepage opens as you leave the hero */
    var port = $('.port');
    if (port) gsap.to(port, { scale: 1.25, yPercent: 16, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });
    /* counters */
    $$('[data-count]').forEach(function (el) {
      var raw = el.textContent.trim(), m = raw.match(/^(\D*)([\d,]*\.?\d+)(.*)$/);
      if (!m) return;
      var target = parseFloat(m[2].replace(/,/g, '')), dec = (m[2].split('.')[1] || '').length, grouped = m[2].indexOf(',') > -1;
      if (target >= 1900 && target <= 2100 && !grouped) return; // a year is not counted up
      var o = { v: 0 };
      gsap.to(o, { v: target, duration: 1.8, ease: 'power3.out', scrollTrigger: { trigger: el, start: 'top 90%', once: true },
        onUpdate: function () { var s = o.v.toFixed(dec); if (grouped) s = Number(s).toLocaleString('en-US'); el.textContent = m[1] + s + m[3]; },
        onComplete: function () { el.textContent = raw; } });
    });
    /* horizontal services: on wide screens the row is pinned and scrolls sideways */
    var hs = $('.hs');
    if (hs) {
      var mm = gsap.matchMedia();
      mm.add('(min-width: 1101px) and (min-height: 620px)', function () {
        var track = $('.hs-track', hs);
        hs.classList.add('is-pinned');
        var dist = function () { return Math.max(0, track.scrollWidth - window.innerWidth); };
        var tw = gsap.to(track, { x: function () { return -dist(); }, ease: 'none',
          scrollTrigger: { trigger: hs, start: 'top top', end: function () { return '+=' + dist(); }, pin: true, scrub: 0.6, invalidateOnRefresh: true, anticipatePin: 1 } });
        return function () { tw.scrollTrigger && tw.scrollTrigger.kill(); tw.kill(); hs.classList.remove('is-pinned'); gsap.set(track, { clearProps: 'transform' }); };
      });
    }
    /* process steps: the line fills as you pass each step */
    $$('.steps').forEach(function (st) {
      var line = $('.steps-line', st), items = $$('.step', st);
      if (!line) return;
      line.style.setProperty('--p', '0');
      ScrollTrigger.create({ trigger: st, start: 'top 70%', end: 'bottom 60%', scrub: true,
        onUpdate: function (self) { line.style.setProperty('--p', self.progress.toFixed(3)); items.forEach(function (it, i) { it.classList.toggle('is-on', self.progress >= i / Math.max(1, items.length - 1) - 0.02); }); } });
    });
    /* buttons lean toward the pointer */
    if (fine) $$('.btn.big, .hs-go').forEach(function (b) {
      b.addEventListener('pointermove', function (e) { var r = b.getBoundingClientRect(); gsap.to(b, { x: (e.clientX - r.left - r.width / 2) * 0.18, y: (e.clientY - r.top - r.height / 2) * 0.3, duration: 0.5, ease: 'power3.out' }); });
      b.addEventListener('pointerleave', function () { gsap.to(b, { x: 0, y: 0, duration: 0.7, ease: 'elastic.out(1, .5)' }); });
    });
    window.addEventListener('load', function () { ScrollTrigger.refresh(); });
    if (document.fonts && document.fonts.ready) document.fonts.ready.then(function () { ScrollTrigger.refresh(); });
  } else {
    $$('.step').forEach(function (s) { s.classList.add('is-on'); });
  }

  /* ---------- hover list: a photo follows the pointer ---------- */
  var hl = $('.hl'), hlImg = $('.hl-img');
  if (hl && hlImg && fine && !reduce) {
    var pic = $('img', hlImg);
    hl.addEventListener('pointermove', function (e) { hlImg.style.left = e.clientX + 'px'; hlImg.style.top = e.clientY + 'px'; });
    $$('a[data-img]', hl).forEach(function (a) {
      a.addEventListener('pointerenter', function () { pic.src = a.dataset.img; hlImg.classList.add('is-on'); });
      a.addEventListener('pointerleave', function () { hlImg.classList.remove('is-on'); });
    });
  }

  /* ---------- before / after ---------- */
  $$('.ba').forEach(function (ba) {
    var view = $('.ba-view', ba), range = $('input[type=range]', view), before = $('.ba-before', view), after = $('.ba-after', view);
    function set(v) { view.style.setProperty('--pos', v + '%'); }
    range.addEventListener('input', function () { set(range.value); });
    set(range.value);
    $$('.ba-thumbs button', ba).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('.ba-thumbs button', ba).forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
        before.src = b.dataset.base + '-before.webp'; after.src = b.dataset.base + '-after.webp';
        range.value = 50; set(50);
      });
    });
    if (motion) {
      var o = { v: 82 }; set(82); range.value = 82;
      gsap.to(o, { v: 38, duration: 1.8, ease: 'power3.inOut', scrollTrigger: { trigger: view, start: 'top 70%', once: true }, onUpdate: function () { set(o.v); range.value = o.v; } });
    }
  });

  /* ---------- gallery lightbox ---------- */
  var lb = $('.lightbox');
  if (lb) {
    var lbImg = $('img', lb), lbCap = $('p', lb), lastFocus = null;
    function closeLb() { lb.classList.remove('is-on'); if (lastFocus) lastFocus.focus(); }
    $$('.masonry button').forEach(function (b) {
      b.addEventListener('click', function () { lastFocus = b; var im = $('img', b); lbImg.src = im.currentSrc || im.src; lbImg.alt = im.alt; lbCap.textContent = im.alt; lb.classList.add('is-on'); $('button', lb).focus(); });
    });
    lb.addEventListener('click', function (e) { if (e.target === lb || e.target.closest('button')) closeLb(); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && lb.classList.contains('is-on')) closeLb(); });
  }

  /* ---------- outside frames (reviews, maps) load only when they come near the screen ---------- */
  var frames = $$('iframe[data-src]');
  if (frames.length && 'IntersectionObserver' in window) {
    var fio = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) { x.target.src = x.target.dataset.src; fio.unobserve(x.target); } }); }, { rootMargin: '300px' });
    frames.forEach(function (f) { fio.observe(f); });
  }

  var yr = $('[data-year]'); if (yr) yr.textContent = new Date().getFullYear();
  window.__site = { motion: motion, lenis: function () { return !!lenis; }, reduce: reduce };
})();
