/*
 * Demo only. Keeps the demo from doing anything real:
 * the online booking widget does not open and forms are not sent.
 * A short notice says so instead.
 */
(function () {
  'use strict';
  var box = null, timer = 0;
  function note(text) {
    if (!box) {
      box = document.createElement('div');
      box.className = 'demo-note';
      box.setAttribute('role', 'status');
      document.body.appendChild(box);
    }
    box.textContent = text;
    box.classList.add('is-on');
    clearTimeout(timer);
    timer = setTimeout(function () { box.classList.remove('is-on'); }, 4200);
  }
  function bookingOff() { note('Demo: online booking is switched off here. Nothing was booked.'); }

  window.__loadHCP = function () {};
  window.__bookNow = bookingOff;
  window.HCPWidget = { openModal: bookingOff };

  document.addEventListener('submit', function (e) {
    e.preventDefault();
    e.stopImmediatePropagation();
    note('Demo: this form is not sent. Nothing was submitted.');
  }, true);

  document.addEventListener('click', function (e) {
    var t = e.target.closest && e.target.closest('.hcp-button, [onclick*="HCPWidget"], [onclick*="__bookNow"]');
    if (!t) return;
    e.preventDefault();
    e.stopImmediatePropagation();
    bookingOff();
  }, true);
})();
