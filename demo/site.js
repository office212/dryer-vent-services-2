/* Dryer Vent Services demo. Plain script, no libraries. */
(function () {
  'use strict';
  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  /* menu (small screens) */
  var btn = $('.menu-btn');
  function setNav(open) { doc.classList.toggle('nav-open', open); btn.setAttribute('aria-expanded', open ? 'true' : 'false'); btn.textContent = open ? 'Close' : 'Menu'; }
  btn.addEventListener('click', function () { setNav(!doc.classList.contains('nav-open')); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && doc.classList.contains('nav-open')) { setNav(false); btn.focus(); } });

  /* airflow drawing: thin streamlines. value 1 = clear line, 0 = clogged line (the lines squeeze around a blockage and slow down) */
  var flows = [];
  function Flow(cv) {
    var ctx = cv.getContext('2d'), phone = window.innerWidth < 720;
    var hero = cv.dataset.flow === 'hero';
    var n = phone ? 5 : (window.innerWidth < 1100 ? 7 : 9);
    if (hero) n = phone ? 10 : (window.innerWidth < 1100 ? 16 : 24);
    var ox = .64, oy = .46, tx = ox, ty = oy;   /* where the blockage sits, as a share of the canvas */
    if (cv.closest('.closing')) n = Math.round(n * 1.5);
    if (cv.dataset.flow === 'proc') n = Math.round(n * 1.3);
    var W = 0, H = 0, t = 0, v = 1, target = 1, seen = false, raf = 0, last = 0, self = this;
    function size() { var r = cv.getBoundingClientRect(), d = Math.min(window.devicePixelRatio || 1, phone ? 1.5 : 2); W = r.width; H = r.height; cv.width = Math.round(W * d); cv.height = Math.round(H * d); ctx.setTransform(d, 0, 0, d, 0, 0); }
    function draw() {
      ctx.clearRect(0, 0, W, H);
      ctx.strokeStyle = getComputedStyle(cv).color; ctx.lineWidth = 1.2;
      var clog = 1 - v, step = phone ? 12 : 7;
      var cx = hero ? W * ox : W * .58, cy = hero ? H * oy : H / 2;
      var r = hero ? Math.min(W, H) * (.05 + .13 * clog) : H * .42 * clog, sw = hero ? r * 2.1 : Math.max(40, H * 1.3), amp = hero ? 2.4 : 1;
      for (var i = 0; i < n; i++) {
        var y0 = H * (i + .5) / n, ph = i * 1.7, d = y0 - cy, dy = hero ? 0 : d / (H / 2);
        var side = (d >= 0 ? 1 : -1) * (hero ? Math.exp(-Math.abs(d) / (r * 1.5 + 1)) : (1 - Math.abs(dy)));
        ctx.beginPath();
        for (var x = -step; x <= W + step; x += step) {
          var wob = amp * (.5 + 2.2 * clog) * (Math.sin(x * .013 / amp + t * .9 + ph) + .5 * Math.sin(x * .034 / amp - t * .6 + ph * 2.3));
          var push = r * Math.exp(-Math.pow((x - cx) / sw, 2)) * side;
          var y = y0 + wob * (1 - Math.abs(dy) * .6) + push;
          if (x < 0) ctx.moveTo(x, y); else ctx.lineTo(x, y);
        }
        ctx.setLineDash([46 + (i % 3) * 22, 12]); ctx.lineDashOffset = -(t * (10 + 60 * v)) - i * 13; ctx.globalAlpha = .45 + .4 * ((i * 7) % 5) / 4;
        ctx.stroke();
      }
    }
    function frame(now) {
      raf = requestAnimationFrame(frame);
      if (phone && now - last < 32) return;
      var dt = Math.min(.05, (now - last) / 1000 || .016); last = now;
      v += (target - v) * .12; ox += (tx - ox) * .09; oy += (ty - oy) * .09; t += dt; draw();
    }
    this.lines = n;
    this.value = function () { return target; };
    this.running = function () { return !!raf; };
    this.set = function (x) { target = Math.max(0, Math.min(1, x)); if (reduce || !raf) { v = target; draw(); } };
    this.start = function () { if (!reduce && !raf && seen && !document.hidden) { last = performance.now(); raf = requestAnimationFrame(frame); } };
    this.stop = function () { cancelAnimationFrame(raf); raf = 0; };
    if (hero && !reduce && window.matchMedia('(hover: hover)').matches) {
      var host = cv.parentNode;
      host.addEventListener('pointermove', function (e) { var b = cv.getBoundingClientRect(); tx = (e.clientX - b.left) / b.width; ty = (e.clientY - b.top) / b.height; });
      host.addEventListener('pointerleave', function () { tx = .64; ty = .46; });
    }
    size(); draw();
    window.addEventListener('resize', function () { size(); draw(); });
    if ('IntersectionObserver' in window) new IntersectionObserver(function (en) { seen = en[0].isIntersecting; if (seen) self.start(); else self.stop(); }).observe(cv);
    else { seen = true; this.start(); }
    document.addEventListener('visibilitychange', function () { if (document.hidden) self.stop(); else self.start(); });
  }
  $$('canvas[data-flow]').forEach(function (cv) { var f = new Flow(cv); f.cv = cv; flows.push(f); });
  window.__flow = flows;

  /* before / after: one pair of photos loaded at a time; the slider also steers the airflow drawing under it */
  $$('.ba').forEach(function (fig) {
    var view = $('.ba-view', fig), range = $('input', view), before = $('.ba-before', view), after = $('.ba-after', view), count = $('.ba-count', fig);
    var pairs = fig.dataset.pairs.split(','), i = 0;
    var panel = fig.closest('.hero') || fig;
    var mine = flows.filter(function (f) { return panel.contains(f.cv); });
    function set(val) { view.style.setProperty('--pos', val + '%'); mine.forEach(function (f) { f.set(1 - val / 100); }); }
    function show(k) { i = (k + pairs.length) % pairs.length; before.src = pairs[i] + '-before.webp'; after.src = pairs[i] + '-after.webp'; count.textContent = 'Job ' + (i + 1) + ' of ' + pairs.length; range.value = 50; set(50); }
    range.addEventListener('input', function () { set(+range.value); });
    $('.ba-prev', fig).addEventListener('click', function () { show(i - 1); });
    $('.ba-next', fig).addEventListener('click', function () { show(i + 1); });
    set(50);
  });

  /* quiet reveals, only below the first screen */
  if (!reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) { x.target.classList.remove('pre'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -6% 0px' });
    $$('[data-reveal]').forEach(function (el) { if (el.getBoundingClientRect().top > window.innerHeight) { el.classList.add('pre'); io.observe(el); } });
  }

  /* frames from other sites load only when they come near the screen */
  var frames = $$('iframe[data-src]');
  if (frames.length && 'IntersectionObserver' in window) {
    var fo = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) { x.target.src = x.target.dataset.src; fo.unobserve(x.target); } }); }, { rootMargin: '400px' });
    frames.forEach(function (f) { fo.observe(f); });
  }

  /* gallery lightbox */
  var box = $('.lightbox');
  if (box && box.showModal) $$('.masonry button').forEach(function (b) {
    b.addEventListener('click', function () { var im = $('img', b); $('img', box).src = im.currentSrc || im.src; $('img', box).alt = im.alt; $('p', box).textContent = $('span', b).textContent; box.showModal(); });
  });
  if (box) box.addEventListener('click', function (e) { if (e.target === box) box.close(); });

  /* reading progress on articles */
  var bar = $('.progress'), art = $('[data-progress-for]');
  if (bar && art) {
    var onScroll = function () { var r = art.getBoundingClientRect(); bar.style.transform = 'scaleX(' + Math.max(0, Math.min(1, -r.top / Math.max(1, r.height - window.innerHeight))) + ')'; };
    window.addEventListener('scroll', onScroll, { passive: true }); onScroll();
  }

  /* demo guard: nothing is booked and nothing is sent */
  var toast = $('.toast'), timer;
  function say(msg) { toast.textContent = msg; toast.classList.add('is-on'); clearTimeout(timer); timer = setTimeout(function () { toast.classList.remove('is-on'); }, 4200); }
  document.addEventListener('click', function (e) { if (e.target.closest('[data-demo-book]')) say('Demo: online booking is switched off here. Nothing was booked.'); });
  document.addEventListener('submit', function (e) { if (e.target.closest('dialog')) return; e.preventDefault(); say('Demo: this form is not sent. Nothing was submitted.'); });

  /* review rail: drag sideways with a mouse (touch scrolls natively) */
  $$('.rail').forEach(function (rail) {
    var down = false, x0 = 0, s0 = 0, moved = false;
    rail.addEventListener('pointerdown', function (e) { if (e.pointerType !== 'mouse') return; down = true; moved = false; x0 = e.clientX; s0 = rail.scrollLeft; });
    window.addEventListener('pointermove', function (e) { if (!down) return; var dx = e.clientX - x0; if (Math.abs(dx) > 4) { moved = true; rail.classList.add('is-drag'); } rail.scrollLeft = s0 - dx; });
    window.addEventListener('pointerup', function () { down = false; rail.classList.remove('is-drag'); });
    rail.addEventListener('click', function (e) { if (moved) e.preventDefault(); }, true);
  });

  /* process: scrolling (or pointing at a step) clears the airflow drawing step by step */
  $$('[data-proc]').forEach(function (box) {
    var steps = $$('.steps li', box), word = $('[data-proc-word]', box), held = -1, cur = -1;
    var mine = flows.filter(function (f) { return box.contains(f.cv); });
    var words = ['Restricted', 'Clearing', 'Clear'];
    function go(k) {
      if (k === cur) return; cur = k;
      steps.forEach(function (li, j) { li.classList.toggle('is-on', j === k); });
      var val = steps.length > 1 ? k / (steps.length - 1) : 1;
      mine.forEach(function (f) { f.set(.08 + .92 * val); });
      word.textContent = words[Math.min(2, Math.round(val * 2))];
    }
    function fromScroll() { if (held >= 0) return; var r = box.getBoundingClientRect(), vh = window.innerHeight; var p = (vh * .9 - r.top) / (vh * .55); go(Math.max(0, Math.min(steps.length - 1, Math.floor(p * steps.length)))); }
    steps.forEach(function (li, j) {
      li.addEventListener('pointerenter', function () { held = j; go(j); });
      li.addEventListener('pointerleave', function () { held = -1; fromScroll(); });
      li.addEventListener('click', function () { go(j); });
    });
    box.classList.add('is-live');
    window.addEventListener('scroll', fromScroll, { passive: true }); fromScroll();
  });

  /* service areas: the photo beside the list follows the link you point at */
  $$('.dir-pic').forEach(function (pic) {
    var im = $('img', pic), sec = pic.closest('.sec');
    $$('.dir a[data-img]', sec).forEach(function (a) {
      var show = function () { if (im.getAttribute('src') !== a.dataset.img) im.src = a.dataset.img; };
      a.addEventListener('pointerenter', show); a.addEventListener('focus', show);
    });
  });

  /* numbers count up once (years are left alone) */
  if (!reduce && 'IntersectionObserver' in window) {
    var co = new IntersectionObserver(function (en) { en.forEach(function (x) {
      if (!x.isIntersecting) return; co.unobserve(x.target);
      var el = x.target, m = el.textContent.match(/^([\d,.]+)(.*)$/); if (!m) return;
      var end = parseFloat(m[1].replace(/,/g, '')), dec = (m[1].split('.')[1] || '').length, comma = m[1].indexOf(',') > -1, t0 = performance.now();
      if (!dec && end >= 1900 && end <= 2100 && !comma) return;
      (function tick(now) { var k = Math.min(1, (now - t0) / 900), e = 1 - Math.pow(1 - k, 3), val = end * e;
        el.textContent = (dec ? val.toFixed(dec) : (comma ? Math.round(val).toLocaleString('en-US') : Math.round(val))) + m[2];
        if (k < 1) requestAnimationFrame(tick); })(t0);
    }); }, { threshold: .6 });
    $$('.nums dd').forEach(function (el) { co.observe(el); });
  }

  var yr = $('[data-year]'); if (yr) yr.textContent = new Date().getFullYear();
  window.__site = { reduce: reduce };
})();
