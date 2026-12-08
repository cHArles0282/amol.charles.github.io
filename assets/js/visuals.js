/* OSP Visual Library: category tabs and image lightbox. */
(function () {
  'use strict';
  var tabs = document.querySelectorAll('[data-vis-tab]');
  var cats = document.querySelectorAll('[data-vis-cat]');
  function showTab(id) {
    tabs.forEach(function (t) { t.classList.toggle('active', t.getAttribute('data-vis-tab') === id); });
    cats.forEach(function (c) { c.hidden = !(id === 'all' || c.getAttribute('data-vis-cat') === id); });
  }
  tabs.forEach(function (t) { t.addEventListener('click', function () { showTab(t.getAttribute('data-vis-tab')); }); });
  // Opening /visuals/#anchor shows the right category.
  function fromHash() {
    var el = location.hash && document.getElementById(location.hash.slice(1));
    var cat = el && el.closest('[data-vis-cat]');
    if (cat) { showTab('all'); el.scrollIntoView(); }
  }
  window.addEventListener('hashchange', fromHash);

  var box = document.getElementById('vis-lightbox'), img = document.getElementById('vis-lb-img');
  var items = [], idx = 0;
  function visibleItems() { return Array.prototype.filter.call(document.querySelectorAll('.vis-item'), function (b) { return !b.closest('[hidden]'); }); }
  function open(i) {
    idx = (i + items.length) % items.length;
    img.src = items[idx].getAttribute('data-full');
    img.alt = items[idx].getAttribute('data-alt') || '';
    box.hidden = false; document.body.style.overflow = 'hidden';
  }
  function close() { box.hidden = true; img.src = ''; document.body.style.overflow = ''; }
  document.addEventListener('click', function (e) {
    var b = e.target.closest('.vis-item');
    if (b) { items = visibleItems(); open(items.indexOf(b)); return; }
    if (box.hidden) return;
    if (e.target.closest('.vis-lb-close') || e.target === box) close();
    else if (e.target.closest('.vis-lb-prev')) open(idx - 1);
    else if (e.target.closest('.vis-lb-next')) open(idx + 1);
  });
  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') close();
    else if (e.key === 'ArrowLeft') open(idx - 1);
    else if (e.key === 'ArrowRight') open(idx + 1);
  });
})();
