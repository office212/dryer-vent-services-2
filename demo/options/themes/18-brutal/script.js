/* 18 · BRUTAL: behaviour. Plain JavaScript, no library.
   Everything on the page stays readable and usable when this file does not run.
   Parts: menu · pile (the desk of windows, and the deck on phones) · ba (before/after) · bands · rail · dock · lightbox */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement;
  var imgDir = doc.body.getAttribute('data-img') || '../img/';   // the photo folder, right for the current page depth
  var mqReduce = window.matchMedia('(prefers-reduced-motion: reduce)');
  var mqDesk = window.matchMedia('(min-width: 760px)');

  function reduce() { return mqReduce.matches; }
  function arr(list) { return Array.prototype.slice.call(list); }
  function clamp(v, a, b) { return Math.max(a, Math.min(b, v)); }
  function onChange(mq, fn) { if (mq.addEventListener) mq.addEventListener('change', fn); else if (mq.addListener) mq.addListener(fn); }

  /* ---------- menu: a <dialog> window on phones and tablets ---------- */
  (function () {
    var menu = doc.getElementById('menu'), btn = doc.querySelector('.menu-button');
    if (!menu || !btn) return;
    function closed() { btn.setAttribute('aria-expanded', 'false'); root.classList.remove('menu-open'); }
    function open() {
      if (menu.open) return;
      if (menu.showModal) menu.showModal(); else menu.setAttribute('open', '');
      btn.setAttribute('aria-expanded', 'true');
      root.classList.add('menu-open');
    }
    function close() {
      if (menu.close) menu.close(); else menu.removeAttribute('open');
      closed();
    }
    btn.addEventListener('click', function () { if (menu.open) close(); else open(); });
    menu.addEventListener('close', closed);
    menu.addEventListener('click', function (e) {
      if (e.target === menu || (e.target.closest && e.target.closest('[data-menu-close]'))) close();
    });
    onChange(window.matchMedia('(min-width: 1100px)'), function (e) { if (e.matches && menu.open) close(); });
  })();

  /* ---------- pile: windows you can carry (760px and up), a deck you can swipe (phones) ---------- */
  arr(doc.querySelectorAll('[data-pile]')).forEach(function (pile) {
    var stage = pile.closest('.hero') || pile.parentNode;
    var things = arr(pile.querySelectorAll('[data-win]'));
    var cards = things.filter(function (w) { return w.classList.contains('win'); });
    var tidy = pile.querySelector('[data-pile-tidy]');
    var hint = pile.querySelector('[data-pile-hint]');
    var nav = stage.querySelector('[data-deck-nav]');
    var count = stage.querySelector('[data-deck-count]');
    var z = 10;

    /* --- the desk --- */
    function front(w) { z += 1; w.style.zIndex = String(z); }
    function range(w) {
      // how far this thing may travel from its resting place and still be inside the hero
      var s = stage.getBoundingClientRect(), r = w.getBoundingClientRect(), p = w._pos, m = 10, sh = 10;
      var bx = r.left - p.x, by = r.top - p.y;
      return { x0: s.left + m - bx, x1: s.right - m - sh - (bx + r.width), y0: s.top + m - by, y1: s.bottom - m - sh - (by + r.height) };
    }
    function put(w, x, y) {
      w._pos.x = x; w._pos.y = y;
      w.style.setProperty('--dx', Math.round(x) + 'px');
      w.style.setProperty('--dy', Math.round(y) + 'px');
    }
    function moved() {
      var any = things.some(function (w) { return w._pos.x || w._pos.y; });
      if (tidy) tidy.hidden = !any;
      if (hint) hint.hidden = any;
    }
    function reset() {
      things.forEach(function (w) { put(w, 0, 0); w.style.removeProperty('z-index'); w.style.removeProperty('--tilt'); });
      z = 10;
      moved();
    }

    things.forEach(function (w) {
      w._pos = { x: 0, y: 0 };
      var handle = w.hasAttribute('data-handle') ? w : w.querySelector('[data-handle]');
      var grip = w.querySelector('[data-grip]');

      w.addEventListener('pointerdown', function () { if (mqDesk.matches) front(w); });

      if (handle) handle.addEventListener('pointerdown', function (e) {
        if (!mqDesk.matches || (e.pointerType === 'mouse' && e.button !== 0)) return;
        var lim = range(w), sx = e.clientX, sy = e.clientY, ox = w._pos.x, oy = w._pos.y;
        var lastX = sx, lastT = e.timeStamp, tilt = 0, id = e.pointerId;
        try { handle.setPointerCapture(id); } catch (err) { /* older browsers */ }
        w.classList.add('is-dragging');
        e.preventDefault();
        function move(ev) {
          if (ev.pointerId !== id) return;
          put(w, clamp(ox + ev.clientX - sx, Math.min(lim.x0, ox), Math.max(lim.x1, ox)), clamp(oy + ev.clientY - sy, Math.min(lim.y0, oy), Math.max(lim.y1, oy)));
          if (!reduce()) {
            var v = (ev.clientX - lastX) / Math.max(1, ev.timeStamp - lastT);
            tilt += (clamp(v * 3.2, -2.5, 2.5) - tilt) * 0.35;
            w.style.setProperty('--tilt', tilt.toFixed(2) + 'deg');
          }
          lastX = ev.clientX; lastT = ev.timeStamp;
        }
        function up(ev) {
          if (ev.pointerId !== id) return;
          handle.removeEventListener('pointermove', move);
          handle.removeEventListener('pointerup', up);
          handle.removeEventListener('pointercancel', up);
          try { handle.releasePointerCapture(id); } catch (err) { /* already released */ }
          w.classList.remove('is-dragging');
          w.style.setProperty('--tilt', '0deg');
          moved();
        }
        handle.addEventListener('pointermove', move);
        handle.addEventListener('pointerup', up);
        handle.addEventListener('pointercancel', up);
      });

      if (grip) {
        grip.addEventListener('focus', function () { if (mqDesk.matches) front(w); });
        grip.addEventListener('keydown', function (e) {
          if (!mqDesk.matches) return;
          var step = e.shiftKey ? 64 : 16, dx = 0, dy = 0;
          if (e.key === 'ArrowLeft') dx = -step;
          else if (e.key === 'ArrowRight') dx = step;
          else if (e.key === 'ArrowUp') dy = -step;
          else if (e.key === 'ArrowDown') dy = step;
          else if (e.key === 'Enter' || e.key === ' ') { front(w); e.preventDefault(); return; }
          else if (e.key === 'Home') { put(w, 0, 0); moved(); e.preventDefault(); return; }
          else return;
          e.preventDefault();
          var lim = range(w);
          put(w, clamp(w._pos.x + dx, Math.min(lim.x0, w._pos.x), Math.max(lim.x1, w._pos.x)), clamp(w._pos.y + dy, Math.min(lim.y0, w._pos.y), Math.max(lim.y1, w._pos.y)));
          moved();
        });
      }
    });
    if (tidy) tidy.addEventListener('click', reset);

    /* --- the deck --- */
    var order = cards.slice(), busy = false;
    function deal() {
      order.forEach(function (c, i) {
        c.style.setProperty('--i', String(i));
        c.classList.toggle('is-last', i === order.length - 1);
        if (i === 0) c.removeAttribute('inert'); else c.setAttribute('inert', '');
      });
      if (count) count.textContent = (cards.indexOf(order[0]) + 1) + ' / ' + cards.length;
    }
    function undeal() {
      cards.forEach(function (c) {
        c.removeAttribute('inert');
        c.classList.remove('is-last', 'is-held', 'no-anim');
        c.style.removeProperty('--i'); c.style.removeProperty('--sx'); c.style.removeProperty('--sr');
      });
    }
    function toBack(dir) {
      // the top card flies off to one side and comes back under the others
      if (busy || order.length < 2) return;
      var top = order[0];
      busy = true;
      top.classList.remove('is-held');
      top.style.setProperty('--sx', (dir * 115) + '%');
      top.style.setProperty('--sr', (dir * 9) + 'deg');
      setTimeout(function () {
        order.push(order.shift());
        top.classList.add('no-anim');
        top.style.removeProperty('--sx'); top.style.removeProperty('--sr');
        deal();
        void top.offsetWidth;
        top.classList.remove('no-anim');
        busy = false;
      }, reduce() ? 0 : 190);
    }
    function toFront() {
      // the bottom card comes back on top, from the left
      if (busy || order.length < 2) return;
      var last = order[order.length - 1];
      busy = true;
      last.classList.add('no-anim');
      order.unshift(order.pop());
      deal();
      last.style.setProperty('--sx', '-115%'); last.style.setProperty('--sr', '-9deg');
      void last.offsetWidth;
      last.classList.remove('no-anim');
      last.style.removeProperty('--sx'); last.style.removeProperty('--sr');
      setTimeout(function () { busy = false; }, reduce() ? 0 : 200);
    }
    if (nav) {
      var nx = nav.querySelector('[data-deck-next]'), pv = nav.querySelector('[data-deck-prev]');
      if (nx) nx.addEventListener('click', function () { toBack(-1); });
      if (pv) pv.addEventListener('click', toFront);
    }
    pile.addEventListener('pointerdown', function (e) {
      if (mqDesk.matches || busy || (e.pointerType === 'mouse' && e.button !== 0)) return;
      var top = order[0];
      if (!top || !top.contains(e.target) || e.target.closest('.ba-view, a, button, input')) return;
      var sx = e.clientX, sy = e.clientY, id = e.pointerId, held = false, dx = 0, t0 = e.timeStamp;
      function move(ev) {
        if (ev.pointerId !== id) return;
        dx = ev.clientX - sx;
        if (!held) {
          if (Math.abs(dx) < 8 || Math.abs(dx) < Math.abs(ev.clientY - sy)) return;
          held = true;
          top.classList.add('is-held');
          try { pile.setPointerCapture(id); } catch (err) { /* fine */ }
        }
        top.style.setProperty('--sx', dx + 'px');
        top.style.setProperty('--sr', clamp(dx / 22, -9, 9).toFixed(2) + 'deg');
      }
      function up(ev) {
        if (ev.pointerId !== id) return;
        pile.removeEventListener('pointermove', move);
        pile.removeEventListener('pointerup', up);
        pile.removeEventListener('pointercancel', up);
        if (!held) return;
        var fast = Math.abs(dx) / Math.max(1, ev.timeStamp - t0) > 0.5 && Math.abs(dx) > 30;
        if (ev.type === 'pointerup' && (Math.abs(dx) > 84 || fast)) { toBack(dx < 0 ? -1 : 1); return; }
        top.classList.remove('is-held');
        top.style.removeProperty('--sx'); top.style.removeProperty('--sr');
      }
      pile.addEventListener('pointermove', move);
      pile.addEventListener('pointerup', up);
      pile.addEventListener('pointercancel', up);
    });

    /* --- which of the two --- */
    function mode() {
      if (mqDesk.matches) { undeal(); things.forEach(function (w) { var lim = range(w); put(w, clamp(w._pos.x, Math.min(lim.x0, 0), Math.max(lim.x1, 0)), clamp(w._pos.y, Math.min(lim.y0, 0), Math.max(lim.y1, 0))); }); moved(); }
      else { reset(); order = cards.slice(); deal(); }
    }
    onChange(mqDesk, mode);
    var rt;
    window.addEventListener('resize', function () { clearTimeout(rt); rt = setTimeout(function () { if (mqDesk.matches) mode(); }, 160); });
    if (!mqDesk.matches) deal();
  });

  /* ---------- ba: before / after ---------- */
  arr(doc.querySelectorAll('[data-ba]')).forEach(function (ba) {
    var pairs = (ba.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var view = ba.querySelector('.ba-view'), slider = ba.querySelector('.ba-range');
    var before = ba.querySelector('.ba-before'), after = ba.querySelector('.ba-after'), count = ba.querySelector('.ba-count');
    var scope = ba.closest('[data-ba-scope]') || ba;
    var keys = arr(scope.querySelectorAll('.ba-key'));
    var n = pairs.length, i = clamp(parseInt(ba.getAttribute('data-start'), 10) || 0, 0, Math.max(0, n - 1)), token = 0;
    if (!view || !slider || !before || !after) return;

    function set(v) {
      v = clamp(v, 0, 100);
      view.style.setProperty('--pos', v + '%');
      slider.value = String(Math.round(v));
    }
    slider.addEventListener('input', function () { set(parseFloat(slider.value)); });
    view.addEventListener('pointerdown', function (e) {
      if (e.pointerType === 'mouse' && e.button !== 0) return;
      var r = view.getBoundingClientRect(), id = e.pointerId;
      function at(ev) { set((ev.clientX - r.left) / r.width * 100); }
      function move(ev) { if (ev.pointerId === id) at(ev); }
      function up(ev) {
        if (ev.pointerId !== id) return;
        view.removeEventListener('pointermove', move);
        view.removeEventListener('pointerup', up);
        view.removeEventListener('pointercancel', up);
        view.classList.remove('is-sliding');
      }
      try { view.setPointerCapture(id); } catch (err) { /* fine */ }
      view.classList.add('is-sliding');
      at(e);
      view.addEventListener('pointermove', move);
      view.addEventListener('pointerup', up);
      view.addEventListener('pointercancel', up);
      if (e.pointerType === 'mouse') e.preventDefault();
    });

    function label(k) {
      if (count) count.textContent = 'Job ' + (k + 1) + ' of ' + n;
      keys.forEach(function (b, j) { b.setAttribute('aria-pressed', j === k ? 'true' : 'false'); });
      var on = keys[k], strip = on && on.parentNode;
      if (strip && strip.scrollWidth > strip.clientWidth + 4) strip.scrollTo({ left: on.offsetLeft - strip.offsetLeft - (strip.clientWidth - on.offsetWidth) / 2, behavior: reduce() ? 'auto' : 'smooth' });
      before.alt = k === 0 ? (ba.getAttribute('data-alt-before') || 'Before') : 'Before, job ' + (k + 1) + ' of ' + n;
      after.alt = k === 0 ? (ba.getAttribute('data-alt-after') || 'After') : 'After, job ' + (k + 1) + ' of ' + n;
    }
    function show(k) {
      if (!n) return;
      k = (k + n) % n;
      if (k === i) return;
      var mine = ++token, b = new Image(), a = new Image(), left = 2;
      i = k;
      label(k);
      view.classList.add('is-swapping');
      function done() {
        left -= 1;
        if (left || mine !== token) return;
        before.src = b.src; after.src = a.src;
        view.classList.remove('is-swapping');
        set(50);
      }
      b.onload = b.onerror = a.onload = a.onerror = done;
      b.src = imgDir + pairs[k] + '-before.webp';
      a.src = imgDir + pairs[k] + '-after.webp';
    }
    var p = ba.querySelector('.ba-prev'), nx = ba.querySelector('.ba-next');
    if (p) p.addEventListener('click', function () { show(i - 1); });
    if (nx) nx.addEventListener('click', function () { show(i + 1); });
    keys.forEach(function (b, j) { b.addEventListener('click', function () { show(j); }); });
    set(parseFloat(slider.value) || 50);
    if (keys[i] && keys[i].parentNode.scrollWidth > keys[i].parentNode.clientWidth + 4) keys[i].parentNode.scrollLeft = keys[i].offsetLeft - keys[i].parentNode.offsetLeft - (keys[i].parentNode.clientWidth - keys[i].offsetWidth) / 2;
  });

  /* ---------- bands: the marquees rest while they are off screen ---------- */
  (function () {
    var bands = arr(doc.querySelectorAll('[data-band]'));
    if (!bands.length || !('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { en.target.classList.toggle('is-paused', !en.isIntersecting); });
    }, { rootMargin: '60px 0px' });
    bands.forEach(function (b) { io.observe(b); });
  })();

  /* ---------- rail: drag with the mouse, swipe by touch, arrow keys when focused, two buttons ---------- */
  arr(doc.querySelectorAll('[data-rail]')).forEach(function (rail) {
    var sec = rail.closest('section') || doc;
    var prev = sec.querySelector('[data-rail-prev]'), next = sec.querySelector('[data-rail-next]');
    function stepSize() {
      var c = rail.querySelector('.quote');
      return c ? c.getBoundingClientRect().width + 28 : 320;
    }
    function go(dir) { rail.scrollBy({ left: dir * stepSize(), behavior: reduce() ? 'auto' : 'smooth' }); }
    function ends() {
      var max = rail.scrollWidth - rail.clientWidth - 2;
      if (prev) prev.disabled = rail.scrollLeft <= 2;
      if (next) next.disabled = rail.scrollLeft >= max;
    }
    if (prev) prev.addEventListener('click', function () { go(-1); });
    if (next) next.addEventListener('click', function () { go(1); });
    rail.addEventListener('scroll', ends, { passive: true });
    window.addEventListener('resize', ends);
    ends();
    rail.addEventListener('pointerdown', function (e) {
      if (e.pointerType !== 'mouse' || e.button !== 0) return;
      var sx = e.clientX, sl = rail.scrollLeft, id = e.pointerId;
      function move(ev) {
        if (ev.pointerId !== id) return;
        if (!rail.classList.contains('is-dragging')) {
          if (Math.abs(ev.clientX - sx) < 4) return;
          rail.classList.add('is-dragging');
          try { rail.setPointerCapture(id); } catch (err) { /* fine */ }
        }
        rail.scrollLeft = sl - (ev.clientX - sx);
      }
      function up(ev) {
        if (ev.pointerId !== id) return;
        rail.removeEventListener('pointermove', move);
        rail.removeEventListener('pointerup', up);
        rail.removeEventListener('pointercancel', up);
        rail.classList.remove('is-dragging');
      }
      rail.addEventListener('pointermove', move);
      rail.addEventListener('pointerup', up);
      rail.addEventListener('pointercancel', up);
    });
  });

  /* ---------- dock: Call and Book at the thumb once the first screen is gone (phones) ---------- */
  (function () {
    var dock = doc.querySelector('[data-dock]'), foot = doc.querySelector('.foot-call');
    if (!dock) return;
    var ticking = false;
    function update() {
      ticking = false;
      var on = window.scrollY > 520;
      if (on && foot) on = foot.getBoundingClientRect().top > window.innerHeight - 40;
      dock.classList.toggle('is-on', on);
      root.classList.toggle('dock-on', on && !mqDesk.matches);
    }
    window.addEventListener('scroll', function () { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
    update();
  })();

  /* phones start with the three questions closed, so all of them are in view */
  if (!mqDesk.matches) arr(doc.querySelectorAll('.page-home .faq details[open]')).forEach(function (d) { d.open = false; });

  /* ---------- accordions: one open at a time, also where <details name> is not supported yet ---------- */
  arr(doc.querySelectorAll('details[name]')).forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (!d.open) return;
      arr(doc.querySelectorAll('details[name="' + d.getAttribute('name') + '"]')).forEach(function (o) { if (o !== d) o.open = false; });
    });
  });

  /* ---------- gallery: open a photo large, in a window ---------- */
  (function () {
    var box = doc.querySelector('dialog.lightbox');
    if (!box || !box.showModal) return;
    var big = box.querySelector('.win-body img'), cap = box.querySelector('.win-foot p');
    arr(doc.querySelectorAll('.gallery .shot')).forEach(function (b) {
      b.addEventListener('click', function () {
        var im = b.querySelector('img');
        if (!im || !big) return;
        big.src = im.currentSrc || im.src;
        big.alt = im.alt;
        if (cap) cap.textContent = im.alt;
        box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  })();
})();
