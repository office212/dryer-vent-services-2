/* SCAFFOLD: the few behaviours every option needs in some form. Rewrite freely.
   Everything on the page must stay readable when this file does not run. */
(function () {
  'use strict';
  var doc = document;
  var img = doc.body.getAttribute('data-img') || '../img/';   // the photo folder, right for the current page depth

  // menu on small screens
  var btn = doc.querySelector('.menu-button'), nav = doc.getElementById('site-nav');
  if (btn && nav) btn.addEventListener('click', function () {
    var open = btn.getAttribute('aria-expanded') !== 'true';
    btn.setAttribute('aria-expanded', String(open));
    nav.classList.toggle('open', open);
  });

  // before / after: the range input moves the divider, the arrows change the job
  doc.querySelectorAll('.ba').forEach(function (ba) {
    var pairs = (ba.getAttribute('data-pairs') || '').split(',').filter(Boolean);
    var view = ba.querySelector('.ba-view'), range = ba.querySelector('input[type="range"]');
    var before = ba.querySelector('.ba-before'), after = ba.querySelector('.ba-after'), count = ba.querySelector('.ba-count');
    var i = 0;
    function set(v) { view.style.setProperty('--pos', v + '%'); }
    function show(n) {
      i = (n + pairs.length) % pairs.length;
      before.src = img + pairs[i] + '-before.webp';
      after.src = img + pairs[i] + '-after.webp';
      if (count) count.textContent = 'Job ' + (i + 1) + ' of ' + pairs.length;
    }
    if (range) { range.addEventListener('input', function () { set(range.value); }); set(range.value); }
    var p = ba.querySelector('.ba-prev'), n = ba.querySelector('.ba-next');
    if (p) p.addEventListener('click', function () { show(i - 1); });
    if (n) n.addEventListener('click', function () { show(i + 1); });
  });

  // gallery: open a photo large
  var box = doc.querySelector('dialog.lightbox');
  if (box && box.showModal) doc.querySelectorAll('.gallery .shot').forEach(function (b) {
    b.addEventListener('click', function () {
      var im = b.querySelector('img');
      box.querySelector('img').src = im.currentSrc || im.src;
      box.querySelector('img').alt = im.alt;
      box.querySelector('p').textContent = im.alt;
      box.showModal();
    });
  });
  if (box) box.addEventListener('click', function (e) { if (e.target === box) box.close(); });
})();
