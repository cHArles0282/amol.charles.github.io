(function () {
  // 1. Hero Interactive OSP Physical Layer Map
  var TOPO_DATA = {
    vault: { spec: 'SCTE 77 · AASHTO H-20', label: 'Vaults & Handholes', href: '/blog/fiber-handhole-types-sizes-and-scte-77-load-tiers-explained/', link: 'Open Day 1 →' },
    conduit: { spec: 'PVC · HDPE · Innerduct', label: 'Conduit & Ducts', href: '/blog/pvc-hdpe-and-innerduct-choosing-conduit-types-for-fiber-routes/', link: 'Open Day 4 →' },
    riser: { spec: 'NESC 8 ft · OFNR / LSZH', label: 'Pole & Building Risers', href: '/blog/fiber-risers-explained-pole-risers-u-guards-and-building-risers/', link: 'Open Day 3 →' },
    access: { spec: 'OSHA Confined Space', label: 'Manhole & Access', href: '/blog/handhole-vs-manhole-vs-vault-in-a-fiber-network/', link: 'Open Day 2 →' }
  };

  var topoCard = document.getElementById('hero-topo-card');
  if (topoCard) {
    var selectTopo = function (id) {
      var data = TOPO_DATA[id];
      if (!data) return;
      topoCard.querySelectorAll('.topo-node-btn').forEach(function (b) {
        b.classList.toggle('active', b.getAttribute('data-topo-select') === id);
      });
      var specEl = document.getElementById('topo-spec');
      var lblEl = document.getElementById('topo-label');
      var lnkEl = document.getElementById('topo-link');
      if (specEl) specEl.textContent = data.spec;
      if (lblEl) lblEl.textContent = data.label;
      if (lnkEl) {
        lnkEl.setAttribute('href', data.href);
        lnkEl.textContent = data.link;
      }

      var mapColors = {
        vault: ['#topo-svg-vault', '#topo-svg-vault-lid', '#topo-svg-vault-txt'],
        conduit: ['#topo-svg-conduit', '#topo-svg-conduit-dot', '#topo-svg-conduit-txt'],
        access: ['#topo-svg-access', '#topo-svg-access-in', '#topo-svg-access-txt'],
        riser: ['#topo-svg-riser', '#topo-svg-riser-dot', '#topo-svg-riser-txt']
      };
      Object.keys(mapColors).forEach(function (key) {
        var active = key === id;
        var strokeCol = active ? '#d4a359' : (key === 'conduit' || key === 'riser' ? '#7ba4d9' : '#647084');
        var textCol = active ? '#d4a359' : '#8b95a7';
        var el0 = document.querySelector(mapColors[key][0]);
        var el1 = document.querySelector(mapColors[key][1]);
        var el2 = document.querySelector(mapColors[key][2]);
        if (el0) el0.setAttribute('stroke', strokeCol);
        if (el1) {
          if (key === 'access') el1.setAttribute('stroke', active ? '#d4a359' : '#7ba4d9');
          else el1.setAttribute('fill', strokeCol);
        }
        if (el2) el2.setAttribute('fill', textCol);
      });
    };

    topoCard.querySelectorAll('[data-topo-select]').forEach(function (el) {
      el.addEventListener('click', function () {
        selectTopo(el.getAttribute('data-topo-select'));
      });
    });
  }

  // 2. Archive Search & Filter
  var archiveSearch = document.getElementById('archive-search');
  var archiveItems = document.querySelectorAll('.archive-item');
  var archiveFilterBtns = document.querySelectorAll('[data-archive-filter]');
  var archiveEmpty = document.getElementById('archive-empty');
  var activeFilter = 'all';

  function filterArchive() {
    if (!archiveItems.length) return;
    var q = (archiveSearch ? archiveSearch.value : '').trim().toLowerCase();
    var shown = 0;
    archiveItems.forEach(function (item) {
      var hasReel = item.getAttribute('data-reel') === 'true';
      var haystack = item.getAttribute('data-search') || '';
      var ok = (activeFilter === 'all' || hasReel) && (!q || haystack.indexOf(q) !== -1);
      item.hidden = !ok;
      if (ok) shown += 1;
    });
    if (archiveEmpty) archiveEmpty.hidden = shown > 0;
  }

  if (archiveSearch) archiveSearch.addEventListener('input', filterArchive);
  archiveFilterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      activeFilter = btn.getAttribute('data-archive-filter');
      archiveFilterBtns.forEach(function (b) { b.classList.toggle('active', b === btn); });
      filterArchive();
    });
  });

  // 3. Article Reader: Progress bar, Table wrappers, TOC & Share
  var prose = document.getElementById('article-prose-body');
  if (prose) {
    prose.querySelectorAll('table').forEach(function (tbl) {
      if (tbl.parentElement && tbl.parentElement.classList.contains('article-table-wrap')) return;
      var wrap = document.createElement('div');
      wrap.className = 'article-table-wrap';
      tbl.parentNode.insertBefore(wrap, tbl);
      wrap.appendChild(tbl);
    });

    var tocBox = document.getElementById('toc-box');
    var tocLinks = document.getElementById('article-toc-links');
    var headings = prose.querySelectorAll('h2');
    if (tocBox && tocLinks && headings.length) {
      tocBox.hidden = false;
      headings.forEach(function (h, i) {
        if (!h.id) h.id = 'sec-' + (i + 1);
        var a = document.createElement('a');
        a.className = 'toc-link';
        a.href = '#' + h.id;
        a.textContent = h.textContent;
        tocLinks.appendChild(a);
      });
    }
  }

  var progressBar = document.getElementById('reading-progress');
  if (progressBar) {
    window.addEventListener('scroll', function () {
      var el = document.documentElement;
      var total = el.scrollHeight - el.clientHeight;
      var pct = total > 0 ? Math.min(100, Math.round((el.scrollTop / total) * 100)) : 0;
      progressBar.style.width = pct + '%';
    }, { passive: true });
  }

  var shareBtn = document.getElementById('share-article-btn');
  if (shareBtn) {
    shareBtn.addEventListener('click', function () {
      if (navigator.clipboard) navigator.clipboard.writeText(window.location.href).catch(function () {});
      shareBtn.textContent = '✓ Link copied';
      setTimeout(function () { shareBtn.textContent = 'Share article'; }, 2200);
    });
  }

  // 4. Connect Modal
  var modal = document.getElementById('connect-modal');
  var closeBtn = document.getElementById('close-connect-btn');
  var copyNoteBtn = document.getElementById('copy-note-btn');
  var copyRssBtn = document.getElementById('copy-rss-btn');
  var noteArea = document.getElementById('connect-topic-note');

  function openModal() { if (modal) modal.hidden = false; }
  function closeModal() { if (modal) modal.hidden = true; }

  document.querySelectorAll('[data-open-connect]').forEach(function (btn) {
    btn.addEventListener('click', openModal);
  });
  if (closeBtn) closeBtn.addEventListener('click', closeModal);
  if (modal) {
    modal.addEventListener('click', function (e) { if (e.target === modal) closeModal(); });
  }
  window.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && modal && !modal.hidden) closeModal();
  });
  if (copyNoteBtn) {
    copyNoteBtn.addEventListener('click', function () {
      var val = noteArea && noteArea.value.trim();
      var text = val
        ? 'Hi Amol — reaching out from amolcharles.com regarding OSP / 100 Days of Fiber:\n\n' + val
        : 'Hi Amol — following 100 Days of Fiber on amolcharles.com and would love to connect.';
      if (navigator.clipboard) navigator.clipboard.writeText(text).catch(function () {});
      copyNoteBtn.textContent = '✓ Copied! Paste in LinkedIn';
      setTimeout(function () { copyNoteBtn.textContent = 'Copy note'; }, 2400);
    });
  }
  if (copyRssBtn) {
    copyRssBtn.addEventListener('click', function () {
      if (navigator.clipboard) navigator.clipboard.writeText('https://amolcharles.com/feed.xml').catch(function () {});
      copyRssBtn.textContent = '✓ Copied RSS';
      setTimeout(function () { copyRssBtn.textContent = 'Copy RSS'; }, 2000);
    });
  }
})();
