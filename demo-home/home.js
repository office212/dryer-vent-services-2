/* Homepage demo: menu, before/after slider, gentle reveals. No libraries. */
(function () {
  'use strict';
  var doc = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };

  var btn = $('.menu-btn'), menu = $('.menu'), top = $('.top');
  function setMenu(open) {
    doc.classList.toggle('menu-open', open);
    btn.setAttribute('aria-expanded', open ? 'true' : 'false');
    $('.menu-btn-label', btn).textContent = open ? 'Close' : 'Menu';
    if (open) menu.removeAttribute('inert'); else menu.setAttribute('inert', '');
    document.body.style.overflow = open ? 'hidden' : '';
  }
  menu.setAttribute('inert', '');
  btn.addEventListener('click', function () { setMenu(!doc.classList.contains('menu-open')); });
  document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && doc.classList.contains('menu-open')) { setMenu(false); btn.focus(); } });
  window.addEventListener('scroll', function () { top.classList.toggle('is-solid', window.scrollY > 30); }, { passive: true });

  /* before / after: one pair is loaded at a time */
  var view = $('.ba-view');
  if (view) {
    var range = $('input', view), before = $('.ba-before', view), after = $('.ba-after', view), count = $('#ba-count');
    var pairs = view.dataset.pairs.split(','), i = 0;
    var set = function (v) { view.style.setProperty('--pos', v + '%'); };
    range.addEventListener('input', function () { set(range.value); });
    var show = function (n) {
      i = (n + pairs.length) % pairs.length;
      before.src = pairs[i] + '-before.webp'; after.src = pairs[i] + '-after.webp';
      count.textContent = (i + 1) + ' / ' + pairs.length; range.value = 50; set(50);
    };
    $('#ba-prev').addEventListener('click', function () { show(i - 1); });
    $('#ba-next').addEventListener('click', function () { show(i + 1); });
  }

  /* reveals: only things below the first screen are held back, and only when motion is welcome */
  if (!reduce && 'IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (en) { en.forEach(function (x) { if (x.isIntersecting) { x.target.classList.remove('pre'); io.unobserve(x.target); } }); }, { rootMargin: '0px 0px -8% 0px' });
    $$('[data-reveal]').forEach(function (el) { if (el.getBoundingClientRect().top > window.innerHeight) { el.classList.add('pre'); io.observe(el); } });
  }
  var yr = $('[data-year]'); if (yr) yr.textContent = new Date().getFullYear();
})();
