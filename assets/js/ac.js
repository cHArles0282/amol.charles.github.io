(function () {
  // 1. Hero Regional Standards Switcher
  var REGION_DATA = {
    US: {
      label: 'United States',
      accent: '#ffb454',
      standards: ['ANSI/SCTE 77', 'AASHTO H-20', 'NESC', 'NEC OFNR / OFNP', 'OSHA 1910.146'],
      note: 'Polymer concrete sidewalk handholes rated by SCTE 77 Tiers (5, 8, 15, 22) and precast H-20 vaults in travelled lanes.'
    },
    AU: {
      label: 'Australia',
      accent: '#38bdf8',
      standards: ['Comms White PVC', 'Numbered Pit Classes', 'LSZH Building Cabling', 'Pole Owner Clearances'],
      note: 'Colour-coded underground trenches: white PVC designated for communications, orange reserved for electrical.'
    },
    IN: {
      label: 'India',
      accent: '#3ee6d0',
      standards: ['PLB HDPE 40/33 & 50/42 mm', 'GI Pipe Risers', 'RCC / Brick Chambers', 'LSZH Indoor'],
      note: 'Permanently Lubricated (PLB) HDPE ducts in 40/33 mm and 50/42 mm sizes for air-blown long-haul and access fiber.'
    }
  };

  var regionButtons = document.querySelectorAll('[data-hero-region]');
  var regionLabel = document.getElementById('hero-region-label');
  var regionStandards = document.getElementById('hero-region-standards');
  var regionNote = document.getElementById('hero-region-note');

  regionButtons.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var code = btn.getAttribute('data-hero-region');
      var info = REGION_DATA[code];
      if (!info) return;
      regionButtons.forEach(function (b) {
        var active = b === btn;
        b.classList.toggle('active', active);
        b.setAttribute('aria-selected', active ? 'true' : 'false');
      });
      if (regionLabel) {
        regionLabel.textContent = info.label;
        regionLabel.style.color = info.accent;
      }
      if (regionStandards) {
        regionStandards.innerHTML = info.standards
          .map(function (s) {
            return '<span class="std-pill">' + s + '</span>';
          })
          .join('');
      }
      if (regionNote) regionNote.textContent = info.note;
    });
  });

  // 2. Interactive OSP Field Toolkit
  var toolkitRoot = document.getElementById('osp-toolkit-root');
  if (toolkitRoot) {
    var state = { placement: 'sidewalk', fn: 'dist', method: 'hdd', region: 'US' };
    var toolTabs = toolkitRoot.querySelectorAll('[data-tool-tab]');
    var panelEnc = document.getElementById('tool-panel-enclosure');
    var panelPath = document.getElementById('tool-panel-pathway');
    var toolTitle = document.getElementById('tool-title');

    function updateEnclosure() {
      var fn = state.fn;
      var pl = state.placement;
      var res;
      if (fn === 'backbone') {
        res = {
          structure: 'Manhole (Underground Room)',
          rating: pl === 'roadway' ? 'AASHTO H-20 Frame & Cover' : 'Heavy Traffic Precast Cover',
          material: 'Precast Concrete (or RCC / Brick in India)',
          size: 'Full standing height · multi-wall duct entry',
          regions: 'US: Manhole · AU: Manhole · IN: RCC / Brick Manhole',
          safety: 'Permit-required confined space under OSHA rules: requires gas testing, forced ventilation, surface attendant, and rescue plan before entry.',
          href: '/blog/handhole-vs-manhole-vs-vault-in-a-fiber-network/',
          linkText: 'Read Day 2 engineering breakdown →'
        };
      } else if (fn === 'equip') {
        res = {
          structure: 'Fiber Vault',
          rating: pl === 'roadway' ? 'AASHTO H-20 Rated' : 'Heavy Structural / Walk-In Hatch',
          material: 'Purpose-built Precast Concrete Chamber',
          size: 'Sized for splitter racks / below-grade cabinets + steps',
          regions: 'Used in historic districts & large building entrances',
          safety: 'Confined space entry controls apply (gas test, ventilation, attendant) plus active/passive equipment hazards.',
          href: '/blog/handhole-vs-manhole-vs-vault-in-a-fiber-network/',
          linkText: 'Read Day 2 engineering breakdown →'
        };
      } else {
        var tierMap = {
          lawn: { tier: 'ANSI/SCTE 77 Tier 5 (5,000 lb)', mat: 'HDPE (light drops) or Polymer Concrete / FRP' },
          sidewalk: { tier: 'ANSI/SCTE 77 Tier 8 (8,000 lb)', mat: 'Polymer Concrete (Fiberglass-Reinforced)' },
          driveway: { tier: 'ANSI/SCTE 77 Tier 15 (15,000 lb)', mat: 'Polymer Concrete (Heavy-Duty Cover)' },
          parking: { tier: 'ANSI/SCTE 77 Tier 22 (22,500 lb)', mat: 'Reinforced Polymer Concrete' },
          roadway: { tier: 'AASHTO H-20 (Highway Design Truck)', mat: 'Precast Concrete Unit + H-20 Frame & Cover' }
        }[pl];
        res = {
          structure: 'Handhole (Surface-Access Only)',
          rating: tierMap.tier,
          material: tierMap.mat,
          size: fn === 'dist' ? '24 × 36 in or 30 × 48 in (≤ 36" depth for slack)' : '12 × 12 in or 17 × 30 in (≤ 36" depth)',
          regions: 'US: Handhole · AU: Numbered Pit · IN: RCC / Brick Chamber',
          safety: pl === 'roadway'
            ? 'SCTE 77 covers off-roadway only—use AASHTO H-20 in travelled lanes and enforce roadway traffic control.'
            : 'No person enters (≤ 36" depth). Watch manual lid lifting and local pedestrian/driveway traffic control.',
          href: '/blog/fiber-handhole-types-sizes-and-scte-77-load-tiers-explained/',
          linkText: 'Read Day 1 engineering breakdown →'
        };
      }
      document.getElementById('enc-structure').textContent = res.structure;
      document.getElementById('enc-regions').textContent = res.regions;
      document.getElementById('enc-rating').textContent = res.rating;
      document.getElementById('enc-material').textContent = res.material;
      document.getElementById('enc-size').textContent = res.size;
      document.getElementById('enc-safety').textContent = res.safety;
      var link = document.getElementById('enc-ref-link');
      link.setAttribute('href', res.href);
      link.textContent = res.linkText;
    }

    function updatePathway() {
      var m = state.method;
      var r = state.region;
      var res;
      if (m === 'trench') {
        res = {
          product: r === 'AU' ? 'Rigid White Communications PVC (Sch 40/80 or EB/DB)' : 'Rigid Grey PVC Conduit (Sch 40/80, EB or DB)',
          form: '10–20 ft straight sticks with factory sweep bends',
          joining: 'Solvent cement couplings',
          notes: r === 'AU'
            ? 'Australia uses white PVC for communications and orange for electrical so future excavators identify utilities immediately.'
            : 'Schedule 80 for exposed risers; EB (encased burial) or DB (direct burial) for multi-duct urban concrete banks.',
          href: '/blog/pvc-hdpe-and-innerduct-choosing-conduit-types-for-fiber-routes/',
          linkText: 'Read Day 4 field guide →'
        };
      } else if (m === 'hdd') {
        res = {
          product: r === 'IN' ? 'PLB HDPE Duct — 40/33 mm or 50/42 mm (OD/ID)' : 'Continuous HDPE Duct — SDR 11 or SDR 13.5',
          form: 'Long continuous reels (smooth, ribbed, or pre-lubricated)',
          joining: 'Mechanical couplers or butt fusion',
          notes: r === 'IN'
            ? 'Permanently lubricated (PLB) HDPE is India’s standard for long-haul and access routes, with fiber typically blown rather than pulled.'
            : 'Lower SDR = thicker wall. Flexible reel lengths eliminate mid-bore joints behind directional drills and cable ploughs.',
          href: '/blog/pvc-hdpe-and-innerduct-choosing-conduit-types-for-fiber-routes/',
          linkText: 'Read Day 4 field guide →'
        };
      } else if (m === 'subdivide') {
        res = {
          product: '3× 1.25" HDPE Innerduct or Multi-Cell Fabric Innerduct',
          form: 'Reels or flat textile sleeves inside 4" host conduit',
          joining: 'Innerduct couplers',
          notes: 'Separates future cable pulls from live cables. Fabric innerduct packs more pathways into half-empty ducts without round wall waste.',
          href: '/blog/pvc-hdpe-and-innerduct-choosing-conduit-types-for-fiber-routes/',
          linkText: 'Read Day 4 field guide →'
        };
      } else if (m === 'pole') {
        res = {
          product: r === 'IN' ? 'Galvanised Iron (GI) Pipe Riser on Concrete Pole' : 'U-Guard (Retrofit) or Sch 80 PVC / Galvanised Steel Riser Conduit',
          form: 'Long-radius sweep at base + 8–10 ft vertical guard',
          joining: 'Standoff brackets / pole straps + top weatherhead',
          notes: 'NESC requires ~8 ft mechanical protection above ground. Size riser conduit for future cables upfront; U-guards allow lay-in retrofits.',
          href: '/blog/fiber-risers-explained-pole-risers-u-guards-and-building-risers/',
          linkText: 'Read Day 3 field guide →'
        };
      } else {
        res = {
          product: r === 'US' ? 'NEC OFNR (Riser) or OFNP (Plenum Air-Handling) Cable' : 'LSZH (Low Smoke Zero Halogen) Indoor Fiber Cable',
          form: 'Vertical shaft, slab sleeve, or enclosed riser conduit',
          joining: 'Fire-stopped at every floor slab penetration',
          notes: r === 'US'
            ? 'Never run unrated OSP gel-filled cable deep indoors—transition to OFNR/OFNP and fire-stop every floor penetration.'
            : 'Australia and India typically require LSZH jackets inside multi-storey buildings with mandatory fire-stopping.',
          href: '/blog/fiber-risers-explained-pole-risers-u-guards-and-building-risers/',
          linkText: 'Read Day 3 field guide →'
        };
      }
      document.getElementById('path-product').textContent = res.product;
      document.getElementById('path-form').textContent = res.form;
      document.getElementById('path-joining').textContent = res.joining;
      document.getElementById('path-notes').textContent = res.notes;
      var link = document.getElementById('path-ref-link');
      link.setAttribute('href', res.href);
      link.textContent = res.linkText;
    }

    toolTabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var target = tab.getAttribute('data-tool-tab');
        toolTabs.forEach(function (t) {
          var active = t === tab;
          t.classList.toggle('active', active);
          t.setAttribute('aria-selected', active ? 'true' : 'false');
        });
        if (target === 'enclosure') {
          panelEnc.hidden = false;
          panelPath.hidden = true;
          toolTitle.textContent = 'Enclosure & SCTE 77 Load Tier Selector';
        } else {
          panelEnc.hidden = true;
          panelPath.hidden = false;
          toolTitle.textContent = 'Conduit, Innerduct & Riser Specifier';
        }
      });
    });

    toolkitRoot.querySelectorAll('[data-choice-group]').forEach(function (group) {
      var key = group.getAttribute('data-choice-group');
      var pills = group.querySelectorAll('.choice-pill');
      pills.forEach(function (pill) {
        pill.addEventListener('click', function () {
          pills.forEach(function (p) { p.classList.remove('active'); });
          pill.classList.add('active');
          state[key] = pill.getAttribute('data-value');
          if (key === 'placement' || key === 'fn') updateEnclosure();
          else updatePathway();
        });
      });
    });
  }

  // 3. Curriculum Roadmap Module Switcher
  var moduleBtns = document.querySelectorAll('[data-module-btn]');
  var modulePanes = document.querySelectorAll('[data-module-pane]');
  var roadmapPanel = document.getElementById('roadmap-detail-panel');

  moduleBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      var slug = btn.getAttribute('data-module-btn');
      var accent = btn.getAttribute('data-module-accent');
      moduleBtns.forEach(function (b) { b.classList.toggle('selected', b === btn); });
      modulePanes.forEach(function (pane) {
        pane.hidden = pane.getAttribute('data-module-pane') !== slug;
      });
      if (roadmapPanel && accent) {
        roadmapPanel.style.borderColor = accent + '66';
      }
    });
  });

  // 4. Archive Search & Filter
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

  if (archiveSearch) {
    archiveSearch.addEventListener('input', filterArchive);
  }
  archiveFilterBtns.forEach(function (btn) {
    btn.addEventListener('click', function () {
      activeFilter = btn.getAttribute('data-archive-filter');
      archiveFilterBtns.forEach(function (b) { b.classList.toggle('active', b === btn); });
      filterArchive();
    });
  });

  // 5. Article Reader: Progress bar, Table wrappers, TOC & Share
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

  // 6. Connect Modal
  var modal = document.getElementById('connect-modal');
  var closeBtn = document.getElementById('close-connect-btn');
  var copyNoteBtn = document.getElementById('copy-note-btn');
  var copyRssBtn = document.getElementById('copy-rss-btn');
  var noteArea = document.getElementById('connect-topic-note');

  function openModal() {
    if (modal) modal.hidden = false;
  }
  function closeModal() {
    if (modal) modal.hidden = true;
  }

  document.querySelectorAll('[data-open-connect]').forEach(function (btn) {
    btn.addEventListener('click', openModal);
  });
  if (closeBtn) closeBtn.addEventListener('click', closeModal);
  if (modal) {
    modal.addEventListener('click', function (e) {
      if (e.target === modal) closeModal();
    });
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
