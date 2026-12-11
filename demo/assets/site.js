/* Dryer Vent Services, design demo v2: "Clean the run". One script for every page. */
(function () {
  'use strict';
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var root = document.body.getAttribute('data-root') || '';

  /* ---------- header: menu, scroll state, flow bar ---------- */
  var burger = $('#burger'), nav = $('#nav');
  if (burger && nav) {
    burger.addEventListener('click', function () {
      var open = !nav.classList.contains('open');
      nav.classList.toggle('open', open);
      burger.setAttribute('aria-expanded', open);
      document.documentElement.style.overflow = open ? 'hidden' : '';
    });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) burger.click(); });
  }
  var flow = $('.flow'), mbar = $('.mbar'), readbar = $('.readbar'), art = $('.prose');
  function onScroll() {
    var y = window.scrollY, h = document.documentElement.scrollHeight - innerHeight;
    document.body.classList.toggle('is-scrolled', y > 20);
    if (flow) flow.style.setProperty('--p', h > 0 ? (y / h).toFixed(4) : 0);
    if (mbar) mbar.classList.toggle('on', y > 420);
    if (readbar && art) {
      var r = art.getBoundingClientRect();
      var p = Math.min(1, Math.max(0, (innerHeight * .4 - r.top) / r.height));
      readbar.style.setProperty('--p', p.toFixed(4));
    }
  }
  addEventListener('scroll', onScroll, { passive: true });
  onScroll();

  /* ---------- reveal and count-up ---------- */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      e.target.classList.add('in');
      if (e.target.__onIn) e.target.__onIn();
      io.unobserve(e.target);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: .08 }) : null;
  function whenIn(el, fn) { if (!io) { fn(); return; } el.__onIn = fn; io.observe(el); }
  if (io && !reduce) {
    $$('.sect .h2, .qt, .svl-i, .area, .art, .st, .chk, .rb, .an, .rm, .cmp, .nb, .flip, .way, .form, .ticks li, .big-say, .cols3, .pm-g').forEach(function (el, i) {
      el.classList.add('rv');
      el.style.transitionDelay = ((i % 3) * 70) + 'ms';
      io.observe(el);
    });
  }
  $$('[data-steps]').forEach(function (el) { whenIn(el, function () { el.classList.add('in'); }); });
  $$('[data-count]').forEach(function (el) {
    var n = +el.getAttribute('data-count'), from = n > 1900 && n < 2100 ? n - 25 : 0;
    if (reduce) return;
    var fmt = function (v) { return from ? String(v) : v.toLocaleString('en-US'); };
    el.textContent = fmt(from);
    whenIn(el, function () {
      var t0 = performance.now();
      (function step(t) {
        var k = Math.min(1, (t - t0) / 1400), e = 1 - Math.pow(1 - k, 3);
        el.textContent = fmt(Math.round(from + (n - from) * e));
        if (k < 1) requestAnimationFrame(step);
      })(t0);
    });
  });

  /* ---------- the duct: drag to clean ---------- */
  $$('.tun').forEach(function (tun) {
    var stage = $('.tun-stage', tun), cv = $('.tun-c', tun), ctx = cv.getContext('2d');
    var pctEl = $('.tun-pct', tun), bar = $('.tun-bar', tun), done = $('.tun-done', tun);
    var autoBtn = $('.tun-auto', tun), resetBtn = $('.tun-reset', tun);
    var lint = document.createElement('canvas'), lx = lint.getContext('2d');
    var probe = document.createElement('canvas'); probe.width = probe.height = 48;
    var px = probe.getContext('2d', { willReadFrequently: true });
    var S = 0, dpr = 1, clean = 0, shown = 0, finished = false, down = false, last = null;
    var t = 0, prev = 0, phase = 0, visible = true, dirty = true, frame = 0;
    var debris = [], air = [], autoRun = null;
    var LINT = ['#BDB6AA', '#A9A296', '#968F84', '#CFC9BE', '#857E73', '#B3AB9E', '#DAD4C9'];

    function rnd(a, b) { return a + Math.random() * (b - a); }
    function makeLint() {
      lint.width = lint.height = S;
      lx.globalCompositeOperation = 'source-over';
      var c = S / 2;
      lx.fillStyle = '#9C958A'; lx.fillRect(0, 0, S, S);
      var i, n = 700;
      lx.filter = 'blur(' + (3 * dpr) + 'px)';
      for (i = 0; i < n; i++) {           // clumps
        var a = Math.random() * Math.PI * 2, d = Math.sqrt(Math.random()) * c;
        lx.globalAlpha = rnd(.35, .9);
        lx.fillStyle = LINT[(Math.random() * LINT.length) | 0];
        lx.beginPath(); lx.arc(c + Math.cos(a) * d, c + Math.sin(a) * d, rnd(.012, .05) * S, 0, 7); lx.fill();
      }
      lx.filter = 'blur(' + (.4 * dpr) + 'px)';
      lx.lineCap = 'round';
      for (i = 0; i < 2600; i++) {        // fibres
        var x = Math.random() * S, y = Math.random() * S, ang = Math.random() * 7, len = rnd(.01, .05) * S;
        lx.globalAlpha = rnd(.25, .7);
        lx.strokeStyle = Math.random() < .7 ? '#E2DCD1' : '#6E685F';
        lx.lineWidth = rnd(.6, 1.8) * dpr;
        lx.beginPath(); lx.moveTo(x, y);
        lx.quadraticCurveTo(x + Math.cos(ang + 1) * len, y + Math.sin(ang + 1) * len, x + Math.cos(ang) * len * 1.6, y + Math.sin(ang) * len * 1.6);
        lx.stroke();
      }
      for (i = 0; i < 40; i++) {          // a few darker dust pockets
        lx.globalAlpha = rnd(.15, .35); lx.fillStyle = '#5E584F';
        lx.beginPath(); lx.arc(Math.random() * S, Math.random() * S, rnd(.02, .07) * S, 0, 7); lx.fill();
      }
      lx.globalAlpha = 1; lx.filter = 'none';
      clean = 0; finished = false; dirty = true;
    }
    function resize() {
      var w = stage.clientWidth;
      dpr = Math.min(2, window.devicePixelRatio || 1);
      var ns = Math.round(w * dpr);
      if (!ns || ns === S) return;
      var old = null;
      if (S) { old = document.createElement('canvas'); old.width = old.height = S; old.getContext('2d').drawImage(lint, 0, 0); }
      S = ns; cv.width = cv.height = S;
      if (old) { lint.width = lint.height = S; lx.drawImage(old, 0, 0, S, S); } else makeLint();
    }
    function measure() {
      px.clearRect(0, 0, 48, 48);
      px.drawImage(lint, 0, 0, 48, 48);
      var d = px.getImageData(0, 0, 48, 48).data, sum = 0, cnt = 0;
      for (var y = 0; y < 48; y++) for (var x = 0; x < 48; x++) {
        var dx = x - 23.5, dy = y - 23.5;
        if (dx * dx + dy * dy > 23 * 23) continue;
        sum += d[(y * 48 + x) * 4 + 3]; cnt++;
      }
      clean = 1 - sum / (cnt * 255);
      dirty = false;
    }
    function airflow() { return Math.round(12 + 88 * Math.min(1, clean / .9)); }
    function erase(x0, y0, x1, y1, r) {
      lx.globalCompositeOperation = 'destination-out';
      lx.lineCap = 'round'; lx.lineWidth = r * 2;
      lx.beginPath(); lx.moveTo(x0, y0); lx.lineTo(x1, y1); lx.stroke();
      lx.beginPath(); lx.arc(x1, y1, r, 0, 7); lx.fill();
      lx.globalCompositeOperation = 'source-over';
      dirty = true;
      if (debris.length < 220) for (var k = 0; k < 3; k++) {
        var a = Math.atan2(y1 - S / 2, x1 - S / 2) + rnd(-.6, .6), v = rnd(1.5, 5) * dpr;
        debris.push({ x: x1 + rnd(-r, r) * .6, y: y1 + rnd(-r, r) * .6, vx: Math.cos(a) * v, vy: Math.sin(a) * v, s: rnd(1.5, 5) * dpr, life: 1, c: LINT[(Math.random() * LINT.length) | 0] });
      }
    }
    function finish() {
      finished = true;
      tun.classList.add('is-clean');
      var f = 0;
      (function fade() {
        lx.globalCompositeOperation = 'destination-out';
        lx.fillStyle = 'rgba(0,0,0,.12)'; lx.fillRect(0, 0, S, S);
        lx.globalCompositeOperation = 'source-over';
        if (++f < 30) requestAnimationFrame(fade); else { lx.clearRect(0, 0, S, S); clean = 1; }
      })();
      done.hidden = false;
      resetBtn.hidden = false;
      autoBtn.hidden = true;
    }
    function pos(e) {
      var r = cv.getBoundingClientRect();
      return { x: (e.clientX - r.left) / r.width * S, y: (e.clientY - r.top) / r.height * S };
    }
    cv.addEventListener('pointerdown', function (e) {
      if (finished) return;
      down = true; last = pos(e); tun.classList.add('touched');
      try { cv.setPointerCapture(e.pointerId); } catch (_) {}
      erase(last.x, last.y, last.x + .1, last.y, S * .065);
    });
    cv.addEventListener('pointermove', function (e) {
      if (!down || finished) return;
      var p = pos(e); erase(last.x, last.y, p.x, p.y, S * .065); last = p;
    });
    ['pointerup', 'pointercancel', 'pointerleave'].forEach(function (ev) { cv.addEventListener(ev, function () { down = false; }); });

    autoBtn.addEventListener('click', function () {
      if (finished || autoRun) return;
      tun.classList.add('touched');
      var t0 = performance.now(), dur = 2600, lp = null;
      autoRun = function (now) {
        var k = Math.min(1, (now - t0) / dur);
        var ang = k * Math.PI * 2 * 4.2, rad = (1 - k) * S * .5 + S * .02;
        var p = { x: S / 2 + Math.cos(ang) * rad, y: S / 2 + Math.sin(ang) * rad };
        if (lp) erase(lp.x, lp.y, p.x, p.y, S * .085);
        lp = p;
        if (k < 1 && !finished) requestAnimationFrame(autoRun); else { autoRun = null; if (!finished) finish(); }
      };
      requestAnimationFrame(autoRun);
    });
    resetBtn.addEventListener('click', function () {
      makeLint(); done.hidden = true; resetBtn.hidden = true; autoBtn.hidden = false;
      tun.classList.remove('is-clean', 'touched'); shown = 0;
    });

    function draw(now) {
      var dt = Math.min(.05, (now - (prev || now)) / 1000); prev = now; t += dt;
      frame++;
      if (dirty && frame % 6 === 0) { measure(); if (!finished && clean > .9) finish(); }
      shown += (clean - shown) * .08;
      var c = S / 2, k = Math.min(1, shown / .9), r0 = S * .085;
      var pct = finished ? 100 : airflow();
      if (pctEl.textContent != pct) { pctEl.textContent = pct; bar.style.setProperty('--p', (pct / 100).toFixed(3)); }

      ctx.fillStyle = '#060708'; ctx.fillRect(0, 0, S, S);
      // corrugated rings moving toward you
      phase += dt * (reduce ? 0 : (.05 + .55 * k));
      var N = 30;
      for (var i = N - 1; i >= 0; i--) {
        var z = ((i / N) + phase) % 1, zz = Math.pow(z, 2.3);
        var r = r0 + (S * .72 - r0) * zz;
        var lit = Math.max(0, 1 - zz * 1.1) * (.2 + .8 * k);
        var w = (1 + z * 24) * dpr;
        ctx.lineWidth = w;
        ctx.strokeStyle = 'rgba(' + (120 + 120 * lit | 0) + ',' + (124 + 110 * lit | 0) + ',' + (128 + 95 * lit | 0) + ',' + (.18 + .5 * z) + ')';
        ctx.beginPath(); ctx.arc(c, c, r, 0, 7); ctx.stroke();
        ctx.lineWidth = w * .45;
        ctx.strokeStyle = 'rgba(0,0,0,' + (.35 + .3 * z) + ')';
        ctx.beginPath(); ctx.arc(c, c, r + w * .55, 0, 7); ctx.stroke();
      }
      // daylight at the far end (added light)
      var glow = ctx.createRadialGradient(c, c, 0, c, c, r0 * (2.4 + k * 2.6));
      glow.addColorStop(0, k > .05 ? 'rgba(255,248,236,' + (.25 + .75 * k) + ')' : 'rgba(80,74,66,.5)');
      glow.addColorStop(.35, 'rgba(255,214,170,' + (.08 + .3 * k) + ')');
      glow.addColorStop(1, 'rgba(255,140,80,0)');
      ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = glow; ctx.beginPath(); ctx.arc(c, c, r0 * 5.2, 0, 7); ctx.fill(); ctx.globalCompositeOperation = 'source-over';
      // moving air
      if (k > .08 && !reduce) {
        var want = 70 * k;
        while (air.length < want) air.push({ a: Math.random() * 7, z: Math.random() * .2, v: rnd(.4, 1) });
        ctx.lineCap = 'round';
        for (var j = air.length - 1; j >= 0; j--) {
          var q = air[j]; q.z += dt * q.v * (.3 + 1.3 * k);
          if (q.z > 1) { air.splice(j, 1); continue; }
          var ra = r0 + (S * .7 - r0) * Math.pow(q.z, 2.3), rb = r0 + (S * .7 - r0) * Math.pow(Math.max(0, q.z - .05), 2.3);
          ctx.strokeStyle = 'rgba(255,' + (190 + 60 * (1 - q.z) | 0) + ',150,' + (.5 * k * (1 - q.z)) + ')';
          ctx.lineWidth = (1 + 2 * q.z) * dpr;
          ctx.beginPath(); ctx.moveTo(c + Math.cos(q.a) * rb, c + Math.sin(q.a) * rb); ctx.lineTo(c + Math.cos(q.a) * ra, c + Math.sin(q.a) * ra); ctx.stroke();
        }
      }
      // the lint
      ctx.drawImage(lint, 0, 0);
      // flying debris
      for (var m = debris.length - 1; m >= 0; m--) {
        var d = debris[m]; d.x += d.vx; d.y += d.vy; d.vy += .12 * dpr; d.life -= .025;
        if (d.life <= 0) { debris.splice(m, 1); continue; }
        ctx.globalAlpha = d.life; ctx.fillStyle = d.c;
        ctx.beginPath(); ctx.arc(d.x, d.y, d.s, 0, 7); ctx.fill();
      }
      ctx.globalAlpha = 1;
      // tube shading
      var sh = ctx.createRadialGradient(c, c, S * .3, c, c, S * .5);
      sh.addColorStop(0, 'rgba(0,0,0,0)'); sh.addColorStop(1, 'rgba(0,0,0,.55)');
      ctx.fillStyle = sh; ctx.fillRect(0, 0, S, S);
    }
    function loop(now) { if (visible) draw(now); requestAnimationFrame(loop); }
    resize();
    addEventListener('resize', resize);
    if ('IntersectionObserver' in window) new IntersectionObserver(function (es) { visible = es[0].isIntersecting; prev = 0; }).observe(stage);
    requestAnimationFrame(loop);
  });

  /* ---------- before / after ---------- */
  var ORDER = [18]; for (var o = 2; o <= 17; o++) ORDER.push(o); ORDER.push(1);
  $$('.cmp').forEach(function (cmp) {
    var stage = $('.cmp-stage', cmp), range = $('.cmp-range', cmp), base = cmp.getAttribute('data-base');
    var imgA = $('.cmp-a', cmp), imgB = $('.cmp-b img', cmp), count = $('.cmp-count b', cmp), thumbs = $$('.cmp-t', cmp), idx = 0;
    function split(v) { stage.style.setProperty('--split', v + '%'); }
    range.addEventListener('input', function () { split(range.value); });
    function pad(n) { return (n < 10 ? '0' : '') + n; }
    function go(i) {
      idx = (i + ORDER.length) % ORDER.length;
      var n = pad(ORDER[idx]);
      imgB.src = base + 'ba' + n + '-before.webp';
      imgA.src = base + 'ba' + n + '-after.webp';
      count.textContent = idx + 1;
      thumbs.forEach(function (t, k) { if (k === idx) { t.setAttribute('aria-current', 'true'); t.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' }); } else t.removeAttribute('aria-current'); });
    }
    thumbs.forEach(function (t, k) { t.addEventListener('click', function () { go(k); }); });
    thumbs[0] && thumbs[0].setAttribute('aria-current', 'true');
    $('.cmp-prev', cmp).addEventListener('click', function () { go(idx - 1); });
    $('.cmp-next', cmp).addEventListener('click', function () { go(idx + 1); });
    if (!reduce) whenIn(stage, function () {
      var t0 = performance.now();
      (function s(t) {
        var k = Math.min(1, (t - t0) / 1800), v = 50 - Math.sin(k * Math.PI * 2) * 28;
        split(v.toFixed(1)); range.value = v;
        if (k < 1) requestAnimationFrame(s);
      })(t0);
    });
  });

  /* ---------- symptom checker ---------- */
  var TITLES = { cleaning: 'Dryer Vent Cleaning', 'bird-nest': 'Bird Nest Removal', repairs: 'Repairs & Rerouting' };
  $$('.chk').forEach(function (chk) {
    var links = JSON.parse(chk.getAttribute('data-links') || '{}');
    var box = $('.chk-r', chk), fg = $('.meter-fg', chk), n = $('.meter-n', chk), v = $('.chk-v', chk), tx = $('.chk-t', chk), go = $('.chk-go', chk), more = $('.chk-more', chk);
    function update() {
      var on = $$('input:checked', chk), score = 0, by = {}, smell = false;
      on.forEach(function (i) { var w = +i.getAttribute('data-w'), s = i.getAttribute('data-s'); score += w; by[s] = (by[s] || 0) + w; if (i.value === 'smell') smell = true; });
      fg.style.strokeDashoffset = 100 - Math.min(100, score / 9 * 100);
      box.classList.toggle('is-urgent', smell);
      go.hidden = !on.length; more.hidden = !on.length;
      if (!on.length) { n.textContent = '—'; v.textContent = 'Nothing picked yet'; tx.textContent = "Pick a symptom or two, and we'll tell you what we would check first."; return; }
      if (smell) { n.textContent = 'Now'; v.textContent = 'Stop and get it checked'; tx.textContent = "A burning smell can mean lint is overheating somewhere in the line. Don't run the dryer until the vent has been looked at."; }
      else if (score <= 2) { n.textContent = 'Low'; v.textContent = 'Worth a look'; tx.textContent = 'One sign on its own can be nothing. If it keeps happening, an airflow test will tell for sure.'; }
      else if (score <= 5) { n.textContent = 'Mid'; v.textContent = 'Likely restricted'; tx.textContent = 'These signs usually point to lint building up in the line. A cleaning with before and after airflow readings settles it.'; }
      else { n.textContent = 'High'; v.textContent = 'Book a cleaning'; tx.textContent = "Several signs together usually mean the vent is badly restricted. Don't put it off."; }
      var top = 'cleaning';
      if (by['bird-nest']) top = 'bird-nest'; else if (by.repairs) top = 'repairs';
      if (smell) { more.href = chk.getAttribute('data-burn'); more.textContent = 'Read: what a burning smell means →'; }
      else { more.href = links[top]; more.textContent = 'What we check: ' + TITLES[top] + ' →'; }
    }
    chk.addEventListener('change', update);
  });

  /* ---------- run builder ---------- */
  var FLOOR = [380, 305, 230, 150], FNAME = ['the basement', 'the 1st floor', 'the 2nd floor', 'the 3rd floor'];
  $$('.rb').forEach(function (rb) {
    var bg = $('.rb-run-bg', rb), run = $('.rb-run', rb), dryer = $('.rb-dryer', rb), hood = $('.rb-hood', rb);
    var fOut = $('.rb-f', rb), eOut = $('.rb-e', rb), labs = $$('.rb-lab', rb);
    function update() {
      var f = +$('input[name=rbf]:checked', rb).value, e = $('input[name=rbe]:checked', rb).value;
      var fb = FLOOR[f], dx = f === 3 ? 160 : 110, sx = dx + 17, sy = fb - 17, d, hx, hy;
      if (e === 'roof') { d = 'M' + sx + ' ' + sy + ' H250 V80'; hx = 250; hy = 76; }
      else { var wy = f === 3 ? 128 : fb - 50; d = 'M' + sx + ' ' + sy + ' H' + (f === 3 ? 230 : 200) + ' V' + wy + ' H340'; hx = 346; hy = wy; }
      bg.setAttribute('d', d); run.setAttribute('d', d);
      dryer.setAttribute('transform', 'translate(' + dx + ' ' + fb + ')');
      hood.setAttribute('transform', 'translate(' + hx + ' ' + hy + ')' + (e === 'roof' ? ' rotate(90)' : ''));
      labs.forEach(function (l, i) { l.classList.toggle('on', i === f); });
      fOut.textContent = FNAME[f]; eOut.textContent = e === 'roof' ? 'a roof exit' : 'a side-wall exit';
      if (!reduce && bg.getTotalLength) {
        var L = bg.getTotalLength();
        bg.style.transition = 'none'; bg.style.strokeDasharray = L; bg.style.strokeDashoffset = L;
        bg.getBoundingClientRect();
        bg.style.transition = 'stroke-dashoffset .7s cubic-bezier(.2,.7,.1,1)'; bg.style.strokeDashoffset = 0;
      }
    }
    rb.addEventListener('change', update);
    update();
  });

  /* ---------- services anatomy ---------- */
  $$('.an').forEach(function (an) {
    var dots = $$('.an-dot', an), cards = $$('.an-card', an);
    function pick(s) {
      dots.forEach(function (d) { d.classList.toggle('on', d.getAttribute('data-s') === s); });
      cards.forEach(function (c) { c.classList.toggle('on', c.getAttribute('data-s') === s); });
    }
    dots.forEach(function (d) {
      d.addEventListener('click', function () { pick(d.getAttribute('data-s')); });
      d.addEventListener('mouseenter', function () { pick(d.getAttribute('data-s')); });
    });
    cards.forEach(function (c) {
      c.addEventListener('mouseenter', function () { pick(c.getAttribute('data-s')); });
      c.addEventListener('focus', function () { pick(c.getAttribute('data-s')); });
    });
    pick('cleaning');
  });

  /* ---------- route map ---------- */
  $$('.rm').forEach(function (rm) {
    var sts = $$('.rm-st', rm), cards = $$('.rm-card[data-s]', rm), lines = $$('.rm-l', rm), def = $('.rm-default', rm), cur = $('.rm-st.is-cur', rm);
    var touch = window.matchMedia('(hover: none)').matches, armed = null;
    function show(s) {
      def.hidden = !!s;
      cards.forEach(function (c) { c.hidden = c.getAttribute('data-s') !== s; });
      lines.forEach(function (l) { l.classList.toggle('on', l.getAttribute('data-s') === s); });
      sts.forEach(function (st) { st.classList.toggle('on', st.getAttribute('data-s') === s); });
    }
    sts.forEach(function (st) {
      var s = st.getAttribute('data-s');
      st.addEventListener('mouseenter', function () { show(s); });
      st.addEventListener('focus', function () { show(s); });
      st.addEventListener('click', function (e) {
        if (touch && armed !== s) { e.preventDefault(); armed = s; show(s); }
      });
    });
    if (cur) show(cur.getAttribute('data-s'));
  });

  /* ---------- filters: chips + search ---------- */
  function applyFilter() {
    $$('[data-filter]').forEach(function (inp) {
      var sel = inp.getAttribute('data-filter'), q = inp.value.trim().toLowerCase(), items = $$(sel), shown = 0;
      items.forEach(function (it) {
        var chipOk = true, grp = $('.fchips[data-target]');
        if (grp && it.closest(grp.getAttribute('data-target'))) {
          var f = ($('.fchip[aria-pressed="true"]', grp) || {}).getAttribute ? $('.fchip[aria-pressed="true"]', grp).getAttribute('data-f') : 'all';
          chipOk = f === 'all' || (it.getAttribute('data-c') || it.getAttribute('data-st')) === f;
        }
        var hay = (it.getAttribute('data-q') || it.textContent).toLowerCase();
        var ok = chipOk && (!q || hay.indexOf(q) > -1);
        it.classList.toggle('hidden-by-filter', !ok);
        if (sel.indexOf('span') > -1) it.classList.toggle('hit', !!q && ok);
        if (ok) shown++;
      });
      $$('.nb').forEach(function (nb) { nb.classList.toggle('hidden-by-filter', !$$('.nb-l span:not(.hidden-by-filter)', nb).length); });
      var none = $('.srch-none'); if (none) none.hidden = shown > 0;
    });
  }
  $$('[data-filter]').forEach(function (inp) { inp.addEventListener('input', applyFilter); });
  $$('.fchips').forEach(function (grp) {
    var target = $(grp.getAttribute('data-target'));
    $$('.fchip', grp).forEach(function (b) {
      b.addEventListener('click', function () {
        $$('.fchip', grp).forEach(function (x) { x.setAttribute('aria-pressed', x === b); });
        if ($('[data-filter]')) { applyFilter(); return; }
        var f = b.getAttribute('data-f');
        $$(':scope > *', target).forEach(function (it) {
          var v = it.getAttribute('data-c') || it.getAttribute('data-st');
          it.classList.toggle('hidden-by-filter', f !== 'all' && v !== f);
        });
      });
    });
  });

  /* ---------- gallery lightbox ---------- */
  var lb = $('.lb');
  if (lb && lb.showModal) {
    var lbImg = $('img', lb), lbCap = $('figcaption', lb), items = $$('.g-i'), at = 0;
    function vis() { return items.filter(function (i) { return !i.classList.contains('hidden-by-filter'); }); }
    function open(btn) {
      var im = $('img', btn);
      lbImg.src = im.currentSrc || im.src; lbImg.alt = im.alt; lbCap.textContent = im.alt;
      at = vis().indexOf(btn);
      if (!lb.open) lb.showModal();
    }
    function step(d) { var v = vis(); if (!v.length) return; at = (at + d + v.length) % v.length; open(v[at]); }
    items.forEach(function (b) { b.addEventListener('click', function () { open(b); }); });
    $('.lb-x', lb).addEventListener('click', function () { lb.close(); });
    $('.lb-p', lb).addEventListener('click', function () { step(-1); });
    $('.lb-n', lb).addEventListener('click', function () { step(1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) lb.close(); });
    lb.addEventListener('keydown', function (e) { if (e.key === 'ArrowLeft') step(-1); if (e.key === 'ArrowRight') step(1); });
  }

  /* ---------- article table of contents ---------- */
  var toc = $$('.toc a');
  if (toc.length && io) {
    var heads = toc.map(function (a) { return document.getElementById(a.getAttribute('href').slice(1)); });
    var tio = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        var i = heads.indexOf(e.target);
        toc.forEach(function (a, k) { a.classList.toggle('on', k === i); });
      });
    }, { rootMargin: '0px 0px -70% 0px' });
    heads.forEach(function (h) { h && tio.observe(h); });
  }

  /* ---------- booking work order ---------- */
  var wo = $('#wo');
  if (wo) {
    var d = new Date(), M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split(' ');
    $('.wo-no', wo).textContent = M[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
    wo.addEventListener('change', function () {
      $('.wo-s', wo).textContent = $('input[name=bs]:checked', wo).value.replace('&amp;', '&');
      $('.wo-f', wo).textContent = $('input[name=bf]:checked', wo).value;
    });
  }
  $$('[data-book]').forEach(function (b) {
    b.addEventListener('click', function () {
      if (!window.HCP_SRC) { location.href = root + 'booking/index.html'; return; }
      if (!window.__hcpLoading) {
        window.__hcpLoading = true;
        var s = document.createElement('script'); s.src = window.HCP_SRC; s.async = true; document.body.appendChild(s);
      }
      var tries = 0, iv = setInterval(function () {
        tries++;
        if (window.HCPWidget && window.HCPWidget.openModal) { clearInterval(iv); try { window.HCPWidget.openModal(); } catch (e) {} }
        else if (tries > 40) { clearInterval(iv); b.textContent = 'Booking opens on the live site'; }
      }, 250);
    });
  });

  /* ---------- contact form (demo: not connected) ---------- */
  var form = $('#contactForm');
  if (form) {
    var prog = $('.f-prog', form);
    var rules = {
      name: function (v) { return v.trim().length > 1; },
      email: function (v) { return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(v); },
      phone: function (v) { return v.replace(/\D/g, '').length >= 10; },
      phone_confirm: function (v) { return v.replace(/\D/g, '').length >= 10 && v.replace(/\D/g, '') === form.phone.value.replace(/\D/g, ''); },
      zip: function (v) { return /^\d{5}(-\d{4})?$/.test(v.trim()); }
    };
    function check(show) {
      var ok = 0;
      Object.keys(rules).forEach(function (k) {
        var el = form[k], good = rules[k](el.value), f = el.closest('.f');
        if (good) ok++;
        f.classList.toggle('ok', good);
        if (show || (el.value && el.__touched)) f.classList.toggle('bad', !good);
      });
      if ($$('input[name="services[]"]:checked', form).length) ok++;
      prog.textContent = ok + ' of 6 required';
      prog.classList.toggle('done', ok === 6);
      return ok === 6;
    }
    $$('input', form).forEach(function (i) {
      i.addEventListener('blur', function () { i.__touched = true; check(); });
      i.addEventListener('input', function () { check(); });
      i.addEventListener('change', function () { check(); });
    });
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      if (!check(true)) { var bad = $('.f.bad input', form); if (bad) bad.focus(); return; }
      $('.f-demo', form).hidden = false;
    });
  }
})();
