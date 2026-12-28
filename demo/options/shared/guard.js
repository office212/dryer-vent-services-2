/* Demo guard, shared by every design option. Nothing here belongs on the real site.
   It keeps a demo from booking, sending or leaving:
   - Links between the pages of the demo work normally. Phone links work too.
   - A button or link with data-demo-book shows a notice instead of booking.
   - Forms are never sent.
   - Links to other sites, WhatsApp and e-mail show a notice instead of opening.
   A design can place the two small demo elements with CSS variables on :root:
     --demo-toast-bottom (default 22px)   --demo-flag-bottom (default 10px)   --demo-flag-left (default 10px) */
(function () {
  'use strict';
  var doc = document, toast, timer;
  var me = doc.currentScript ? doc.currentScript.src : '';
  var reduce = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  var inViewer = false;
  try { inViewer = window.name === 'demo-viewer'; } catch (e) {}

  function css(el, rules) { for (var k in rules) el.style.setProperty(k, rules[k]); }

  function say(msg) {
    if (!toast) {
      toast = doc.createElement('div');
      toast.setAttribute('role', 'status');
      toast.setAttribute('aria-live', 'polite');
      toast.className = 'demo-toast';
      css(toast, {
        position: 'fixed', left: '50%', bottom: 'var(--demo-toast-bottom, 22px)', 'z-index': '2147483000',
        transform: 'translate(-50%, 16px)', width: 'max-content', 'max-width': 'min(92vw, 460px)', padding: '13px 18px',
        'border-radius': '12px', background: '#111418', color: '#fff', font: '600 15px/1.35 system-ui, -apple-system, "Segoe UI", sans-serif',
        'box-shadow': '0 10px 30px rgba(0,0,0,.35)', opacity: '0', 'pointer-events': 'none', 'text-align': 'center',
        transition: reduce ? 'none' : 'opacity .2s, transform .25s'
      });
      doc.body.appendChild(toast);
    }
    toast.textContent = msg;
    css(toast, { opacity: '1', transform: 'translate(-50%, 0)' });
    clearTimeout(timer);
    timer = setTimeout(function () { css(toast, { opacity: '0', transform: 'translate(-50%, 16px)' }); }, 3400);
  }

  doc.addEventListener('click', function (e) {
    var t = e.target && e.target.closest ? e.target : null;
    if (!t) return;
    var b = t.closest('[data-demo-book]');
    if (b) {
      e.preventDefault();
      say('Demo: online booking is switched off here. Nothing was booked.');
      return;
    }
    var a = t.closest('a[href]');
    if (!a || a.hasAttribute('data-demo-back')) return;
    var href = a.getAttribute('href') || '';
    if (/^(mailto:|sms:)/i.test(href) || /wa\.me|whatsapp/i.test(href)) {
      e.preventDefault();
      say('Demo: messages are switched off here. Nothing was sent.');
    } else if (/^https?:/i.test(href)) {
      e.preventDefault();
      say('Demo: this link leaves the demo, so it is switched off here.');
    }
  }, true);

  doc.addEventListener('submit', function (e) {
    e.preventDefault();
    say('Demo: this form is not sent. Nothing was submitted.');
  }, true);

  function flag() {
    if (inViewer || doc.querySelector('.demo-flag')) return;
    var f = doc.createElement('a');
    f.className = 'demo-flag';
    try { f.href = new URL('../index.html', me).href; } catch (e) { f.href = '../index.html'; }
    f.setAttribute('data-demo-back', '');
    f.textContent = 'Demo \u00b7 all options';
    css(f, {
      position: 'fixed', left: 'var(--demo-flag-left, 10px)', bottom: 'var(--demo-flag-bottom, 10px)', 'z-index': '2147482000', padding: '6px 11px',
      'border-radius': '999px', background: '#111418', color: '#fff', font: '700 13px/1.2 system-ui, -apple-system, "Segoe UI", sans-serif',
      'text-decoration': 'none', 'box-shadow': '0 4px 14px rgba(0,0,0,.3)', opacity: '.9'
    });
    doc.body.appendChild(f);
  }

  // Tell the chooser page which page of the demo is open, so it can keep the same page when switching designs.
  function report() {
    try {
      if (window.parent === window) return;
      var root = new URL('../', me).pathname;
      var rel = window.__demoPage ? window.__demoPage : location.pathname.indexOf(root) === 0 ? location.pathname.slice(root.length) : '';
      window.parent.postMessage({ type: 'demo-page', page: rel, title: doc.title }, '*');
    } catch (e) {}
  }

  function start() { flag(); report(); }
  if (doc.body) start(); else doc.addEventListener('DOMContentLoaded', start);

  window.__demoGuard = true;
  window.__demoSay = say;
})();
