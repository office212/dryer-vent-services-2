/* 19 · TICKET: what the paperwork does.
   Everything on the page stays readable and usable when this file does not run. */
(function () {
  'use strict';
  var doc = document, root = doc.documentElement, body = doc.body;
  var img = body.getAttribute('data-img') || '../img/';          // the photo folder, right for the current page depth
  var reduce = !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
  var small = window.matchMedia ? window.matchMedia('(max-width: 760px)') : { matches: false };
  function $(s, el) { return (el || doc).querySelector(s); }
  function $$(s, el) { return Array.prototype.slice.call((el || doc).querySelectorAll(s)); }
  var store = {
    get: function (k) { try { return window.sessionStorage.getItem(k); } catch (e) { return null; } },
    set: function (k, v) { try { window.sessionStorage.setItem(k, v); } catch (e) {} },
    del: function (k) { try { window.sessionStorage.removeItem(k); } catch (e) {} }
  };
  root.classList.add('js');

  /* ---------------------------------------------------------------- the phone menu: an index sheet */
  var menu = doc.getElementById('menu'), menuBtn = $('.menu-button');
  if (menu && menuBtn) {
    var menuClose = $('.menu-close', menu), menuTimer = 0, menuFrom = null;
    var openMenu = function () {
      clearTimeout(menuTimer);
      menuFrom = doc.activeElement;
      menu.hidden = false;
      void menu.offsetHeight;                                    // so the sheet slides instead of jumping
      menu.classList.add('is-open');
      menuBtn.setAttribute('aria-expanded', 'true');
      root.classList.add('menu-open');
      if (menuClose) menuClose.focus({ preventScroll: true });
    };
    var closeMenu = function () {
      if (menu.hidden) return;
      menu.classList.remove('is-open');
      menuBtn.setAttribute('aria-expanded', 'false');
      root.classList.remove('menu-open');
      menuTimer = setTimeout(function () { menu.hidden = true; }, reduce ? 0 : 340);
      if (menuFrom && menuFrom.focus) menuFrom.focus({ preventScroll: true });
    };
    menuBtn.addEventListener('click', function () { if (menu.hidden) openMenu(); else closeMenu(); });
    if (menuClose) menuClose.addEventListener('click', closeMenu);
    menu.addEventListener('click', function (e) { if (e.target === menu) closeMenu(); });
    menu.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') { e.preventDefault(); closeMenu(); return; }
      if (e.key !== 'Tab') return;
      var f = $$('a[href], button', menu).filter(function (el) { return el.offsetParent !== null; });
      if (!f.length) return;
      if (e.shiftKey && doc.activeElement === f[0]) { e.preventDefault(); f[f.length - 1].focus(); }
      else if (!e.shiftKey && doc.activeElement === f[f.length - 1]) { e.preventDefault(); f[0].focus(); }
    });
    window.addEventListener('resize', function () { if (!menu.hidden && window.innerWidth > 960) closeMenu(); });
  }

  /* ---------------------------------------------------------------- build your ticket */
  var TICKET = 'dvs-ticket', STUB = 'dvs-stub';
  var boxes = $$('input[data-svc]');
  var lists = $$('[data-ticket-list]'), sums = $$('[data-ticket-summary]'), outs = $$('[data-ticket-out]');
  var ticket = [];
  try { ticket = JSON.parse(store.get(TICKET) || '[]'); } catch (e) { ticket = []; }
  if (!Array.isArray(ticket)) ticket = [];
  ticket = ticket.filter(function (t) { return t && typeof t.s === 'string' && typeof t.n === 'string'; }).slice(0, 12);
  function onTicket(slug) { return ticket.some(function (t) { return t.s === slug; }); }

  function writeLine(ol, t, fresh) {
    var li = doc.createElement('li'), sp = doc.createElement('span');
    li.setAttribute('data-s', t.s);
    sp.textContent = t.n;
    li.appendChild(sp);
    if (fresh && !reduce) {
      li.className = 'is-writing';
      sp.style.animationTimingFunction = 'steps(' + Math.max(4, t.n.length) + ')';
      sp.style.animationDuration = Math.min(900, 120 + t.n.length * 26) + 'ms';
      sp.addEventListener('animationend', function () { li.className = ''; });
    }
    ol.appendChild(li);
  }

  function paintTicket(fresh) {
    lists.forEach(function (ol) {
      $$('li[data-s]', ol).forEach(function (li) {
        if (onTicket(li.getAttribute('data-s')) && !li.classList.contains('is-erasing')) return;
        if (reduce || li.classList.contains('is-erasing')) { if (!li.classList.contains('is-erasing')) li.remove(); return; }
        li.classList.add('is-erasing');
        setTimeout(function () { li.remove(); }, 190);
      });
      ticket.forEach(function (t) {
        var have = $$('li[data-s]', ol).some(function (li) { return li.getAttribute('data-s') === t.s && !li.classList.contains('is-erasing'); });
        if (!have) writeLine(ol, t, t.s === fresh);
      });
      var empty = $('.stub-empty', ol);
      if (empty) empty.hidden = ticket.length > 0;
    });
    var text = ticket.map(function (t) { return t.n; }).join(', ');
    var latest = ticket.map(function (t) { return t.n; }).reverse().join(', ');   // the newest entry first: the line may be cut short
    sums.forEach(function (el) { el.textContent = latest; });
    outs.forEach(function (el) { el.hidden = ticket.length === 0; });
    boxes.forEach(function (b) { b.checked = onTicket(b.getAttribute('data-svc')); });
    root.classList.toggle('has-ticket', ticket.length > 0);
  }

  boxes.forEach(function (b) {
    b.addEventListener('change', function () {
      var slug = b.getAttribute('data-svc'), name = b.getAttribute('data-name') || slug;
      ticket = ticket.filter(function (t) { return t.s !== slug; });
      if (b.checked) ticket.push({ s: slug, n: name });
      store.set(TICKET, JSON.stringify(ticket));
      if (stubState === 'off') { stubState = null; store.del(STUB); }       // a new tick may bring the strip back
      paintTicket(b.checked ? slug : '');
      judgePocket();
    });
  });

  /* ---------------------------------------------------------------- the tear-off strip and the pocket strip */
  var pocket = doc.getElementById('pocket');
  var tear = $('[data-tear]'), tearTop = tear && $('[data-tear-top]', tear), tearUnder = tear && $('.tear-under', tear);
  var stubState = store.get(STUB);                               // 'on' torn off by hand · 'off' put back by hand · null
  var pocketOn = false, pocketTimer = 0, stubInView = false, pastTop = false, flying = false;

  function setTorn(on) {
    if (!tear) return;
    tear.classList.toggle('is-torn', on);
    if (tearUnder) { tearUnder.tabIndex = on ? 0 : -1; if (on) tearUnder.removeAttribute('aria-hidden'); else tearUnder.setAttribute('aria-hidden', 'true'); }
    if (tearTop) { tearTop.tabIndex = on ? -1 : 0; }
  }
  function setPocket(on, instant) {
    if (!pocket || on === pocketOn) return;
    pocketOn = on;
    clearTimeout(pocketTimer);
    root.classList.toggle('has-pocket', on);
    setTorn(on);
    if (on) {
      pocket.classList.toggle('no-anim', !!instant);
      pocket.hidden = false;
      void pocket.offsetHeight;
      pocket.classList.add('is-on');
    } else {
      pocket.classList.remove('no-anim');
      pocket.classList.remove('is-on');
      pocketTimer = setTimeout(function () { pocket.hidden = true; }, reduce ? 0 : 330);
      if (tearTop && !reduce) { tearTop.classList.remove('is-back'); void tearTop.offsetHeight; tearTop.classList.add('is-back'); }
    }
  }
  function judgePocket() {
    if (!pocket || flying) return;
    pocket.classList.toggle('has-ticket', ticket.length > 0);
    var slim = small.matches && !pastTop && stubState !== 'on' && !!$('.ticket-stub') && ticket.length > 0;
    if (slim || pastTop || stubState === 'on') pocket.classList.toggle('is-slim', slim);
    var on = false;
    if (stubState === 'on') on = true;
    else if (stubState !== 'off') on = (ticket.length > 0 && !stubInView) || (small.matches && pastTop);
    setPocket(on, false);
  }

  if (tearTop && pocket) {
    tearTop.setAttribute('role', 'button');
    tearTop.setAttribute('aria-label', 'Tear off the phone number 347-244-9382 and keep it at the bottom of the screen');
    var tearOff = function (e) {
      e.preventDefault();
      if (pocketOn || flying) return;
      stubState = 'on'; store.set(STUB, 'on');
      var call = $('.pocket-call', pocket);
      if (reduce || !tearTop.animate) { setPocket(true, true); if (call) call.focus({ preventScroll: true }); return; }
      var r = tearTop.getBoundingClientRect();
      pocket.classList.add('no-anim'); pocket.hidden = false; pocket.classList.add('is-on');
      var pr = $('.pocket-strip', pocket).getBoundingClientRect();
      pocket.classList.remove('is-on'); pocket.hidden = true;
      var fly = tearTop.cloneNode(true);
      fly.removeAttribute('data-tear-top'); fly.removeAttribute('role'); fly.removeAttribute('href');
      fly.setAttribute('aria-hidden', 'true'); fly.tabIndex = -1;
      fly.className = 'tear-top tear-fly';
      fly.style.cssText = 'left:' + r.left + 'px;top:' + r.top + 'px;width:' + r.width + 'px;height:' + r.height + 'px';
      body.appendChild(fly);
      flying = true;
      setTorn(true);
      var dx = pr.left - r.left, dy = pr.top - r.top + (pr.height - r.height);
      var anim = fly.animate([
        { transform: 'translate(0,0) rotate(0deg)', easing: 'cubic-bezier(.3,0,.3,1)' },
        { transform: 'translate(0,2px) rotate(1.5deg)', offset: 0.24, easing: 'cubic-bezier(.55,0,.75,.5)' },
        { transform: 'translate(' + dx + 'px,' + (dy + 7) + 'px) rotate(-.5deg)', offset: 0.84, easing: 'ease-out' },
        { transform: 'translate(' + dx + 'px,' + dy + 'px) rotate(0deg)' }
      ], { duration: Math.min(980, 620 + Math.abs(dy) * 0.45), fill: 'forwards' });
      var land = function () {
        if (!flying) return;
        flying = false;
        setPocket(true, true);
        fly.remove();
        if (call && doc.activeElement === tearTop) call.focus({ preventScroll: true });
      };
      anim.onfinish = land; anim.oncancel = land;
      setTimeout(land, 1400);
    };
    tearTop.addEventListener('click', tearOff);
    tearTop.addEventListener('keydown', function (e) { if (e.key === ' ' || e.key === 'Spacebar') tearOff(e); });
  }
  if (pocket) {
    var closeBtn = $('.pocket-close', pocket);
    if (closeBtn) closeBtn.addEventListener('click', function () {
      stubState = 'off'; store.set(STUB, 'off');
      setPocket(false, false);
      if (tearTop && tearTop.getBoundingClientRect().bottom > 0) tearTop.focus({ preventScroll: true });
    });
    if ('IntersectionObserver' in window) {
      var stub = $('.ticket-stub');
      if (stub) new IntersectionObserver(function (es) { stubInView = es[es.length - 1].isIntersecting; judgePocket(); }, { threshold: 0.15 }).observe(stub);
      var first = $('main > section');
      if (first) new IntersectionObserver(function (es) {
        var e = es[es.length - 1];
        pastTop = !e.isIntersecting && e.boundingClientRect.bottom < 80;
        judgePocket();
      }, { rootMargin: '-80px 0px 0px 0px' }).observe(first);
    }
    if (small.addEventListener) small.addEventListener('change', judgePocket);
  }
  paintTicket('');
  if (pocket && stubState === 'on') setPocket(true, true);
  judgePocket();

  /* ---------------------------------------------------------------- stamps thump and ticks draw when their paper arrives */
  var arrivals = $$('.stamp:not(.ticket-stamp), .cb-box--done');
  if (!reduce && 'IntersectionObserver' in window) {
    var seen = new IntersectionObserver(function (es) {
      var k = 0;
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var el = e.target;
        if (el.classList.contains('cb-box--done')) el.style.setProperty('--d', (k++ * 0.13) + 's');
        el.classList.add('is-in');
        seen.unobserve(el);
      });
    }, { threshold: 0.6, rootMargin: '0px 0px -6% 0px' });
    arrivals.forEach(function (el) { seen.observe(el); });
  } else {
    arrivals.forEach(function (el) { el.classList.add('is-in'); });
  }

  /* ---------------------------------------------------------------- photos attached: two prints in a pile, eighteen jobs */
  $$('.prints').forEach(function (fig) {
    var pairs = (fig.getAttribute('data-pairs') || '').split(',').filter(Boolean), n = pairs.length;
    var before = $('.print--before', fig), after = $('.print--after', fig);
    if (!n || !before || !after) return;
    var bi = $('img', before), ai = $('img', after), count = $('[data-job-count]', fig), nos = $$('.job-no', fig), mark = $('.print-stamp', fig);
    var alt0 = [bi.alt, ai.alt], i = 0, turn = 0;

    function front(el) {
      before.classList.toggle('is-front', el === before);
      after.classList.toggle('is-front', el === after);
    }
    function flip() { front(after.classList.contains('is-front') ? before : after); }
    before.addEventListener('click', flip);
    after.addEventListener('click', flip);

    function show(k) {
      k = (k % n + n) % n;
      if (k === i) return;
      i = k;
      var mine = ++turn, t0 = Date.now(), left = 2;
      var bs = img + pairs[i] + '-before.webp', as = img + pairs[i] + '-after.webp';
      nos.forEach(function (b, j) { if (j === i) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
      var row = nos[i] && nos[i].closest('.job-index');                       // on phones the numbers are one row that slides
      if (row && row.scrollWidth > row.clientWidth + 2) row.scrollTo({ left: nos[i].parentNode.offsetLeft - row.offsetLeft - (row.clientWidth - nos[i].offsetWidth) / 2, behavior: reduce ? 'auto' : 'smooth' });
      if (count) count.textContent = 'Job ' + (i + 1) + ' of ' + n;
      fig.classList.add('is-leaving');
      var swap = function () {
        if (mine !== turn) return;
        bi.removeAttribute('loading'); ai.removeAttribute('loading');
        bi.src = bs; ai.src = as;
        bi.alt = i ? 'Before photo, job ' + (i + 1) + ' of ' + n : alt0[0];
        ai.alt = i ? 'After photo, job ' + (i + 1) + ' of ' + n : alt0[1];
        fig.classList.remove('is-leaving');
        if (mark && !reduce) { mark.classList.remove('is-in'); void mark.offsetWidth; mark.classList.add('is-in'); }
        var nb = new Image(), na = new Image(), nx = pairs[(i + 1) % n];          // have the next job ready
        nb.src = img + nx + '-before.webp'; na.src = img + nx + '-after.webp';
      };
      var ready = function () { if (--left > 0) return; setTimeout(swap, reduce ? 0 : Math.max(0, 170 - (Date.now() - t0))); };
      var pb = new Image(), pa = new Image();
      pb.onload = pb.onerror = ready; pa.onload = pa.onerror = ready;
      pb.src = bs; pa.src = as;
      setTimeout(function () { if (left > 0) { left = 0; swap(); } }, 2500);
    }
    nos.forEach(function (b, j) { b.addEventListener('click', function () { show(j); }); });
    var prev = $('.prints-prev', fig), next = $('.prints-next', fig);
    if (prev) prev.addEventListener('click', function () { show(i - 1); });
    if (next) next.addEventListener('click', function () { show(i + 1); });
    fig.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') return;
      e.preventDefault();
      var onNo = doc.activeElement && doc.activeElement.classList.contains('job-no');
      show(i + (e.key === 'ArrowRight' ? 1 : -1));
      if (onNo && nos[i]) nos[i].focus();
    });
  });

  /* ---------------------------------------------------------------- gallery: open a photo large */
  var box = $('dialog.lightbox');
  if (box && box.showModal) {
    $$('.gallery .shot').forEach(function (b) {
      b.addEventListener('click', function () {
        var im = $('img', b), big = $('img', box), cap = $('p', box);
        big.src = im.currentSrc || im.src;
        big.alt = im.alt;
        if (cap) cap.textContent = im.alt;
        box.showModal();
      });
    });
    box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
  }
})();
