/* Connects the calculator pages to OSPCalc (assets/js/osp-calc.js). */
(function () {
  'use strict';
  var C = window.OSPCalc;
  if (!C) return;
  var root = document.querySelector('[data-calc]');
  if (!root) return;

  // ---------- helpers ----------
  function $(id) { return document.getElementById(id); }
  function num(id) { var el = $(id); if (!el) return NaN; var v = String(el.value).trim().replace(',', '.'); return v === '' ? NaN : Number(v); }
  function numOr0(id) { var v = num(id); return isNaN(v) ? 0 : v; }
  function val(id) { var el = $(id); return el ? el.value : ''; }
  function setText(id, t) { var el = $(id); if (el) el.textContent = t; }
  function setHtml(id, h) { var el = $(id); if (el) el.innerHTML = h; }
  function show(id, on) { var el = $(id); if (el) el.hidden = !on; }
  function fmt(x, d) {
    if (!isFinite(x)) return '–';
    return Number(x).toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d });
  }
  function esc(s) { return String(s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function status(id, kind, text) { var el = $(id); if (!el) return; el.className = 'calc-status ' + kind; el.textContent = text; el.hidden = false; }
  function errors(id, list) {
    var el = $(id); if (!el) return;
    if (list && list.length) { el.innerHTML = list.map(function (e) { return '<li>' + esc(e) + '</li>'; }).join(''); el.hidden = false; }
    else { el.innerHTML = ''; el.hidden = true; }
  }
  function onAny(fn) { root.addEventListener('input', fn); root.addEventListener('change', fn); }
  function pills(group, cb) {
    var wrap = root.querySelector('[data-pills="' + group + '"]');
    if (!wrap) return function () { return null; };
    wrap.addEventListener('click', function (e) {
      var b = e.target.closest('button[data-value]'); if (!b) return;
      wrap.querySelectorAll('button').forEach(function (x) { x.classList.toggle('active', x === b); });
      cb && cb();
    });
    return function () { var a = wrap.querySelector('button.active'); return a ? a.getAttribute('data-value') : null; };
  }
  // Repeating rows (cables / attachments)
  function rows(containerId, addId, template, max, onChange) {
    var box = $(containerId), add = $(addId);
    function count() { return box.querySelectorAll('.calc-row').length; }
    function addRow(values) {
      if (count() >= max) return;
      var div = document.createElement('div');
      div.className = 'calc-row';
      div.innerHTML = template(values || {});
      box.appendChild(div);
      onChange();
    }
    box.addEventListener('click', function (e) {
      if (e.target.closest('.calc-row-btn')) {
        if (count() > 1) { e.target.closest('.calc-row').remove(); onChange(); }
      }
    });
    add.addEventListener('click', function () { addRow(); });
    return { add: addRow, read: function () {
      return Array.prototype.map.call(box.querySelectorAll('.calc-row'), function (r) {
        var inputs = r.querySelectorAll('input');
        return Array.prototype.map.call(inputs, function (i) { var v = String(i.value).trim().replace(',', '.'); return v === '' ? NaN : Number(v); });
      });
    } };
  }
  function swatch(p) {
    var stripe = p.stripe ? '<span class="stripe" style="background:' + (p.stripe === 'Yellow' ? '#facc15' : '#111') + '"></span>' : '';
    return '<span class="swatch" style="background:' + p.hex + '">' + stripe + '</span>';
  }

  var kind = root.getAttribute('data-calc');

  // =====================================================================
  if (kind === 'feet-inches') {
    var fracSel = ['a-frac', 'b-frac'];
    fracSel.forEach(function (id) {
      var s = $(id), html = '<option value="0">0</option>';
      for (var i = 1; i < 16; i++) { var g = gcdLocal(i, 16); html += '<option value="' + i + '">' + (i / g) + '/' + (16 / g) + '</option>'; }
      s.innerHTML = html;
    });
    function gcdLocal(a, b) { while (b) { var t = b; b = a % b; a = t; } return a; }
    var mode = pills('fi-mode', run);
    function run() {
      var m = mode() || 'calc';
      show('fi-calc', m === 'calc'); show('fi-convert', m === 'convert');
      var den = Number(val('precision')) || 16;
      var out, errs = [];
      if (m === 'calc') {
        var op = val('op');
        var lengthB = op === '+' || op === '-' || op === 'ratio';
        show('b-length', lengthB); show('b-number', !lengthB);
        var a = C.ftInToInches(numOr0('a-ft'), numOr0('a-in'), Number(val('a-frac')), 16, $('a-neg').checked);
        var bv = lengthB ? C.ftInToInches(numOr0('b-ft'), numOr0('b-in'), Number(val('b-frac')), 16, $('b-neg').checked) : num('b-num');
        if (!lengthB && isNaN(bv)) errs.push('Enter a number to multiply or divide by.');
        if (!errs.length) {
          var r = C.ftInOperate(a, op, bv);
          if (r.error) errs.push(r.error); else out = r;
        }
      } else {
        var v = num('cv-value');
        if (isNaN(v)) errs.push('Enter a metric length to convert.');
        else out = { inches: C.metresToInches(v * Number(val('cv-unit'))) };
      }
      errors('fi-errors', errs);
      if (!out) { setText('fi-result', '–'); setHtml('fi-details', ''); return; }
      if (out.ratio !== undefined) {
        setText('fi-result', fmt(out.ratio, 4) + ' ×');
        setText('fi-note', 'Length A is ' + fmt(out.ratio, 4) + ' times length B.');
        setHtml('fi-details', '');
        return;
      }
      var f = C.formatFtIn(out.inches, den);
      setText('fi-result', f.text);
      setText('fi-note', f.exact ? 'Exact value.' : 'Rounded to the nearest 1/' + den + ' inch. Exact decimal values are below.');
      var b = C.inchesBreakdown(out.inches);
      setHtml('fi-details',
        item('Decimal feet', fmt(b.feet, 4) + ' ft') + item('Total inches', fmt(b.inches, 4) + ' in') +
        item('Metres', fmt(b.metres, 4) + ' m') + item('Millimetres', fmt(b.millimetres, 1) + ' mm'));
    }
    onAny(run); run();
  }

  function item(k, v) { return '<div class="spec-item"><div class="spec-item-k">' + esc(k) + '</div><div class="spec-item-v">' + v + '</div></div>'; }

  // =====================================================================
  if (kind === 'guy') {
    var line = pills('guy-line', run2);
    var att = rows('guy-rows', 'guy-add', function (v) {
      return '<div class="calc-field"><label>Tension</label><input class="calc-input" type="number" min="0" step="any" value="' + (v.t || '') + '"></div>' +
             '<div class="calc-field"><label>Height</label><input class="calc-input" type="number" min="0" step="any" value="' + (v.h || '') + '"></div>' +
             '<div class="calc-field"><label>Diameter</label><input class="calc-input" type="number" min="0" step="any" value="' + (v.d || '') + '"></div>' +
             '<button type="button" class="calc-row-btn" aria-label="Remove cable">✕</button>';
    }, 6, function () { run2(); });
    att.add({ t: 1500, h: 22, d: 1 });
    // Changing units converts the numbers already typed, so the physical values stay the same.
    var lastFu = val('force-unit'), lastLu = val('length-unit'), lastPu = val('wind-pu');
    function convertInputs(selector, k, digits) {
      root.querySelectorAll(selector).forEach(function (i) {
        var v = Number(i.value); if (i.value !== '' && isFinite(v)) i.value = +(v * k).toFixed(digits);
      });
    }
    function diaUnit() { return val('length-unit') === 'm' ? 'mm' : 'in'; }
    $('force-unit').addEventListener('change', function () {
      var fu = val('force-unit'); if (fu === lastFu) return;
      convertInputs('#guy-rows .calc-row .calc-field:nth-child(1) input', C.convertForce(1, lastFu, fu), 3);
      lastFu = fu;
    });
    $('length-unit').addEventListener('change', function () {
      var lu = val('length-unit'); if (lu === lastLu) return;
      var k = lu === 'm' ? C.units.M_PER_FT : 1 / C.units.M_PER_FT;
      convertInputs('#guy-rows .calc-row .calc-field:nth-child(2) input, #guy-height, #guy-lead, #wind-back, #wind-ahead, #pole-h', k, 3);
      var kd = lu === 'm' ? C.units.MM_PER_IN : 1 / C.units.MM_PER_IN;
      convertInputs('#guy-rows .calc-row .calc-field:nth-child(3) input, #wind-ice, #pole-dt, #pole-dg', kd, 3);
      lastLu = lu;
    });
    $('wind-pu').addEventListener('change', function () {
      var pu = val('wind-pu'); if (pu === lastPu) return;
      convertInputs('#wind-p', pu === 'Pa' ? C.PA_PER_PSF : 1 / C.PA_PER_PSF, 3);
      lastPu = pu;
    });
    $('wind-preset').addEventListener('change', function () {
      var d = C.NESC_DISTRICTS[val('wind-preset')]; if (!d) return;
      $('wind-p').value = val('wind-pu') === 'Pa' ? +(d.psf * C.PA_PER_PSF).toFixed(1) : d.psf;
      $('wind-ice').value = diaUnit() === 'mm' ? +(d.iceIn * C.units.MM_PER_IN).toFixed(2) : d.iceIn;
    });
    ['wind-p', 'wind-ice'].forEach(function (id) { $(id).addEventListener('input', function () { $('wind-preset').value = 'custom'; }); });

    function clearGuy() { setText('guy-result', '–'); setText('guy-result-alt', ''); setHtml('guy-details', ''); setHtml('guy-strand', ''); show('guy-status', false); }
    function run2() {
      var lt = line() || 'deadend';
      show('guy-angle-wrap', lt === 'angle');
      var fu = val('force-unit'), lu = val('length-unit'), du = diaUnit(), pu = val('wind-pu');
      document.querySelectorAll('[data-fu]').forEach(function (e) { e.textContent = fu; });
      document.querySelectorAll('[data-lu]').forEach(function (e) { e.textContent = lu; });
      document.querySelectorAll('[data-du]').forEach(function (e) { e.textContent = du; });
      document.querySelectorAll('[data-pu]').forEach(function (e) { e.textContent = pu; });
      var fd = fu === 'kN' ? 2 : 0;
      var windOn = $('wind-on').checked;
      var useWind = windOn && lt === 'angle';
      show('wind-deadend-note', windOn && lt !== 'angle');
      show('wind-wrap', useWind);
      show('pole-wind-wrap', $('pole-wind-on').checked);

      var raw = att.read();
      var extra = [], werr = [], windSpan = NaN;
      if (useWind) {
        var p = num('wind-p'), ice = isNaN(num('wind-ice')) ? 0 : num('wind-ice');
        windSpan = (num('wind-back') + num('wind-ahead')) / 2;
        if (!(p > 0)) werr.push('Wind pressure must be more than 0.');
        if (ice < 0) werr.push('Radial ice cannot be negative.');
        if (!(num('wind-back') >= 0 && num('wind-ahead') >= 0 && windSpan > 0)) werr.push('Enter the back span and ahead span (at least one more than 0).');
        if (!werr.length) {
          raw.forEach(function (x) {
            if (x[0] > 0 && x[1] > 0 && x[2] > 0) {
              extra.push({ label: 'wind-cable', height: x[1], horizontal: C.windOnCable({ pressure: p, pressureUnit: pu, diameter: x[2], iceRadial: ice, diaUnit: du, windSpan: windSpan, lengthUnit: lu, forceUnit: fu }) });
            }
          });
          if ($('pole-wind-on').checked) {
            var pw = C.windOnPole({ pressure: p, pressureUnit: pu, height: num('pole-h'), topDia: num('pole-dt'), groundDia: num('pole-dg'), diaUnit: du, lengthUnit: lu, forceUnit: fu });
            if (pw.force > 0) extra.push({ label: 'wind-pole', height: pw.height, horizontal: pw.force });
            else werr.push('Enter pole height, top diameter and ground line diameter for wind on the pole.');
          }
        }
      }
      var r = C.guyCalc({
        lineType: lt, angleDeg: num('guy-angle'), guyHeight: num('guy-height'), lead: num('guy-lead'),
        tensionLF: num('guy-tlf'), windLF: useWind ? num('guy-wlf') : 1,
        attachments: raw.map(function (x) { return { tension: x[0], height: x[1] }; }),
        extraLoads: extra
      });
      var allErr = (r.errors || []).concat(werr);
      errors('guy-errors', allErr);
      if (allErr.length) { clearGuy(); return; }
      setText('guy-result', fmt(r.guyTension, fd) + ' ' + fu);
      setText('guy-result-alt', fu === 'lbf' ? fmt(C.convertForce(r.guyTension, 'lbf', 'kN'), 2) + ' kN' : fmt(C.convertForce(r.guyTension, fu, 'lbf'), 0) + ' lbf');
      var windCable = 0, windPole = 0, poleH = 0;
      r.loads.forEach(function (l) { if (l.source === 'wind-cable') windCable += l.horizontal; if (l.source === 'wind-pole') { windPole += l.horizontal; poleH = l.height; } });
      var html =
        item('Anchor pull (along guy)', fmt(r.anchorPull, fd) + ' ' + fu) +
        item('Down load added to pole', fmt(r.verticalOnPole, fd) + ' ' + fu) +
        item('Cable side load', fmt(r.cableHorizontal, fd) + ' ' + fu);
      if (useWind) {
        html += item('Wind on cables', fmt(windCable, fd) + ' ' + fu) +
          ($('pole-wind-on').checked ? item('Wind on pole', fmt(windPole, fd) + ' ' + fu + ' at ' + fmt(poleH, 1) + ' ' + lu) : '') +
          item('Total side load', fmt(r.horizontalTotal, fd) + ' ' + fu) +
          item('Wind span', fmt(windSpan, 1) + ' ' + lu);
      }
      html += item('Guy angle from ground', fmt(r.guyAngleDeg, 1) + '°') +
        item('Lead : height', fmt(r.leadToHeight, 2) + ' : 1') +
        item('Guy wire length', fmt(r.guyLength, 2) + ' ' + lu);
      setHtml('guy-details', html);
      if (r.leadToHeight >= 1) status('guy-status', 'ok', '✓ Lead is at least equal to height: good angle');
      else if (r.leadToHeight >= 0.5) status('guy-status', 'warn', '! Short lead: guy tension is higher. Increase lead if possible');
      else status('guy-status', 'bad', '✕ Very short lead: guy tension and pole down load are very high');
      var pct = num('guy-allow');
      if (!(pct > 0 && pct <= 100)) { setHtml('guy-strand', '<p class="calc-sub">Enter the allowed % of breaking strength (1 to 100) to check strand size.</p>'); return; }
      var tLbf = C.convertForce(r.guyTension, fu, 'lbf');
      var list = C.strandCheck(tLbf, pct / 100);
      setHtml('guy-strand', '<table class="calc-table"><thead><tr><th>Strand (ASTM A475)</th><th>Min. breaking strength</th><th>Load used</th><th>Result</th></tr></thead><tbody>' +
        list.map(function (s) {
          return '<tr><td>' + s.size + '</td><td>' + fmt(s.lbf, 0) + ' lbf (' + fmt(C.convertForce(s.lbf, 'lbf', 'kN'), 1) + ' kN)</td><td>' + fmt(s.usedPct, 0) + '%</td><td class="' + (s.ok ? 'ok' : 'bad') + '">' + (s.ok ? 'OK' : 'Too small') + '</td></tr>';
        }).join('') + '</tbody></table><p class="calc-sub">Required minimum breaking strength = guy tension ÷ ' + fmt(pct, 0) + '% = ' + fmt(tLbf / (pct / 100), 0) + ' lbf.</p>');
    }
    onAny(run2); run2();
  }

  // =====================================================================
  if (kind === 'duct') {
    var cab = rows('duct-rows', 'duct-add', function (v) {
      return '<div class="calc-field"><label>Number of cables</label><input class="calc-input" type="number" min="1" step="1" value="' + (v.n || '') + '"></div>' +
             '<div class="calc-field"><label>Cable outside diameter (<span data-du></span>)</label><input class="calc-input" type="number" min="0" step="any" value="' + (v.d || '') + '"></div>' +
             '<button type="button" class="calc-row-btn" aria-label="Remove cable">✕</button>';
    }, 8, function () { run3(); });
    var lastUnit = val('duct-unit');
    cab.add({ n: 1, d: 15 });
    $('duct-preset').addEventListener('change', function () {
      var mm = Number(val('duct-preset'));
      if (mm > 0) $('duct-id').value = val('duct-unit') === 'in' ? +(mm / 25.4).toFixed(4) : mm;
    });
    $('duct-unit').addEventListener('change', function () {
      // convert entered numbers so the physical sizes stay the same
      var u = val('duct-unit'); if (u === lastUnit) return;
      var k = u === 'in' ? 1 / 25.4 : 25.4;
      root.querySelectorAll('#duct-id, #duct-rows .calc-row .calc-field:nth-child(2) input').forEach(function (i) {
        var v = Number(i.value); if (i.value !== '' && isFinite(v)) i.value = +(v * k).toFixed(4);
      });
      lastUnit = u;
    });
    function run3() {
      var u = val('duct-unit');
      document.querySelectorAll('[data-du]').forEach(function (e) { e.textContent = u; });
      var r = C.ductFill(num('duct-id'), cab.read().map(function (x) { return { count: x[0], od: x[1] }; }));
      errors('duct-errors', r.errors);
      if (r.errors) { setText('duct-result', '–'); setHtml('duct-details', ''); show('duct-status', false); show('duct-jam', false); return; }
      setText('duct-result', fmt(r.fillPct, 1) + '%');
      setText('duct-result-alt', 'Limit for ' + r.cableCount + (r.cableCount === 1 ? ' cable' : ' cables') + ': ' + r.limitPct + '%');
      if (!r.fits) status('duct-status', 'bad', '✕ A cable is as big as or bigger than the duct');
      else if (r.fillOk) status('duct-status', 'ok', '✓ Within the ' + r.limitPct + '% fill limit');
      else status('duct-status', 'bad', '✕ Over the ' + r.limitPct + '% fill limit: use a bigger duct or split the cables');
      var maxOd = C.maxEqualCableOd(num('duct-id'), r.cableCount);
      setHtml('duct-details',
        item('Total cable area', fmt(r.cableArea, u === 'mm' ? 1 : 4) + ' ' + u + '²') +
        item('Duct inside area', fmt(r.ductArea, u === 'mm' ? 1 : 4) + ' ' + u + '²') +
        item('Spare area', fmt(Math.max(0, r.ductArea - r.cableArea), u === 'mm' ? 1 : 4) + ' ' + u + '²') +
        item('Largest equal cable for ' + r.cableCount, fmt(maxOd, u === 'mm' ? 1 : 3) + ' ' + u + ' OD'));
      if (r.jam) {
        show('duct-jam', true);
        var j = r.jam;
        var txt = 'Jam ratio = 1.05 × duct ID ÷ cable OD = ' + fmt(j.ratio, 2) + '.';
        if (!j.similar) { status('jam-status', 'ok', '✓ Cables are different sizes'); setText('jam-text', txt + ' The jam check is for 3 cables of about the same size (within 5%). Your cables differ more than that, so jamming in this way is unlikely.'); }
        else if (j.risk) { status('jam-status', 'bad', '✕ Jam risk: ratio is between 2.8 and 3.2'); setText('jam-text', txt + ' Three cables can line up side by side at a bend and lock. Change the duct size or cable size, or pull them in separate innerducts.'); }
        else if (j.ratio < 2.8) { status('jam-status', 'ok', '✓ No jam risk (ratio below 2.8)'); setText('jam-text', txt + ' The cables cannot sit side by side in one line, so they cannot jam this way. Still check the fill limit and pulling tension.'); }
        else { status('jam-status', 'ok', '✓ No jam risk (ratio above 3.2)'); setText('jam-text', txt + ' There is enough room for the cables to move past each other.'); }
      } else show('duct-jam', false);
    }
    onAny(run3); run3();
  }

  // =====================================================================
  if (kind === 'loss') {
    var ATT = { '1310': 0.35, '1490': 0.25, '1550': 0.20 };
    function fillClass() {
      var c = C.PON_CLASSES[val('pon-class')];
      if (c) { $('b-min').value = c.min; $('b-max').value = c.max; }
    }
    function fillSplitter(n) {
      var r = Number(val('sp' + n + '-ratio'));
      $('sp' + n + '-loss').value = r > 1 ? C.SPLITTER_TYPICAL[r] : '';
      $('sp' + n + '-loss').disabled = !(r > 1);
      setText('sp' + n + '-ideal', r > 1 ? 'Ideal (no excess loss): ' + fmt(C.splitterIdealDb(r), 2) + ' dB' : '');
    }
    $('pon-class').addEventListener('change', fillClass);
    $('wavelength').addEventListener('change', function () { var a = ATT[val('wavelength')]; if (a !== undefined) $('att').value = a; });
    $('sp1-ratio').addEventListener('change', function () { fillSplitter(1); });
    $('sp2-ratio').addEventListener('change', function () { fillSplitter(2); });
    fillClass(); fillSplitter(1); fillSplitter(2);
    function run4() {
      var sp = [];
      [1, 2].forEach(function (n) { if (Number(val('sp' + n + '-ratio')) > 1) sp.push(numOr0('sp' + n + '-loss')); });
      var r = C.lossBudget({
        distanceKm: num('dist'), attenuation: num('att'), splices: num('splices'), spliceLoss: num('splice-loss'),
        connectors: num('conns'), connectorLoss: num('conn-loss'), splitters: sp, margin: num('margin'),
        budgetMin: numOr0('b-min'), budgetMax: num('b-max')
      });
      errors('loss-errors', r.errors);
      if (r.errors) { setText('loss-result', '–'); setHtml('loss-details', ''); show('loss-status', false); show('loss-min', false); return; }
      setText('loss-result', fmt(r.total, 2) + ' dB');
      setText('loss-result-alt', 'With ' + fmt(num('margin'), 1) + ' dB safety margin: ' + fmt(r.withMargin, 2) + ' dB  ·  Budget: ' + fmt(numOr0('b-min'), 1) + ' to ' + fmt(num('b-max'), 1) + ' dB');
      if (r.passMax) status('loss-status', 'ok', '✓ Passes: ' + fmt(r.headroom, 2) + ' dB spare after margin');
      else status('loss-status', 'bad', '✕ Fails: ' + fmt(-r.headroom, 2) + ' dB over the budget (with margin)');
      if (r.belowMin) status('loss-min', 'warn', '! Total loss is below the ' + fmt(numOr0('b-min'), 1) + ' dB minimum: the receiver may get too much light. An attenuator may be needed.');
      else show('loss-min', false);
      setHtml('loss-details',
        item('Fiber', fmt(r.fiber, 2) + ' dB') + item('Splices', fmt(r.splice, 2) + ' dB') +
        item('Connectors', fmt(r.connectors, 2) + ' dB') + item('Splitters', fmt(r.splitters, 2) + ' dB') +
        item('Safety margin', fmt(num('margin'), 2) + ' dB') + item('Max distance with these parts', fmt(r.maxReachKm, 2) + ' km'));
    }
    onAny(run4); run4();
  }

  // =====================================================================
  if (kind === 'color') {
    var tubeSel = $('rv-tube'), posSel = $('rv-pos');
    function fillSelects() {
      var per = Number(val('per-tube'));
      var t = '', p = '';
      for (var i = 1; i <= 24; i++) t += '<option value="' + i + '">' + i + ' · ' + esc(C.tiaPosition(i).label) + '</option>';
      for (var j = 1; j <= per; j++) p += '<option value="' + j + '">' + j + ' · ' + esc(C.tiaPosition(j).label) + '</option>';
      var keepT = tubeSel.value, keepP = posSel.value;
      tubeSel.innerHTML = t; posSel.innerHTML = p;
      if (keepT) tubeSel.value = keepT;
      if (keepP && Number(keepP) <= per) posSel.value = keepP;
    }
    $('per-tube').addEventListener('change', fillSelects);
    fillSelects();
    function strip(selPos) {
      return C.TIA_COLORS.map(function (c, i) {
        var dark = ['Black', 'Blue', 'Brown', 'Violet', 'Red', 'Green', 'Slate'].indexOf(c.name) >= 0;
        return '<div class="' + ((selPos - 1) % 12 === i ? 'sel' : '') + '" style="background:' + c.hex + ';color:' + (dark ? '#fff' : '#111') + '" title="' + c.name + '">' + (i + 1) + '</div>';
      }).join('');
    }
    function run5() {
      var per = Number(val('per-tube'));
      var r = C.fiberLookup(num('fiber-no'), per);
      errors('color-errors', r.error ? [r.error] : []);
      if (r.error) { setHtml('color-result', '–'); setHtml('color-details', ''); }
      else {
        setHtml('color-result', swatch(r.fiberInTube) + esc(r.fiberInTube.label) + ' fiber<br><span style="font-size:.6em;color:var(--text-body)">in ' + swatch(r.tube) + esc(r.tube.label) + ' tube</span>');
        setHtml('color-details',
          item('Tube number', 'Tube ' + r.tube.position) + item('Position in tube', 'Fiber ' + r.fiberInTube.position + ' of ' + per) +
          '<div class="spec-item" style="grid-column:1/-1"><div class="spec-item-k">Tube colour (position ' + r.tube.position + ')</div><div class="color-strip">' + strip(r.tube.position) + '</div></div>' +
          '<div class="spec-item" style="grid-column:1/-1"><div class="spec-item-k">Fiber colour (position ' + r.fiberInTube.position + ')</div><div class="color-strip">' + strip(r.fiberInTube.position) + '</div></div>');
        var warn = [];
        if (!r.tube.standard) warn.push('Tube ' + r.tube.position + ' is above 24. TIA-598 does not fix the marking above position 24, so check the cable data sheet.');
        if (!r.fiberInTube.standard) warn.push('Fiber position above 24 in one tube: check the data sheet.');
        setHtml('color-warn', warn.map(esc).join('<br>'));
      }
      var n = C.fiberNumberFrom(Number(tubeSel.value), Number(posSel.value), per);
      setText('rv-result', 'Fiber number ' + n);
    }
    onAny(run5); run5();
  }

  // =====================================================================
  if (kind === 'sag') {
    var REQ_FT = { road: C.CLEARANCES_FT.road, pedestrian: C.CLEARANCES_FT.pedestrian };
    var lastSys = val('sag-units');
    function labels() {
      var imp = val('sag-units') === 'imperial';
      document.querySelectorAll('[data-sl]').forEach(function (e) { e.textContent = imp ? 'ft' : 'm'; });
      document.querySelectorAll('[data-sw]').forEach(function (e) { e.textContent = imp ? 'lb/ft' : 'kg/m'; });
      document.querySelectorAll('[data-sf]').forEach(function (e) { e.textContent = imp ? 'lbf' : 'kgf'; });
      document.querySelectorAll('[data-sd]').forEach(function (e) { e.textContent = imp ? 'in' : 'mm'; });
    }
    function setReq() {
      var k = val('sag-req');
      if (REQ_FT[k]) $('sag-req-val').value = val('sag-units') === 'imperial' ? REQ_FT[k] : +(REQ_FT[k] * 0.3048).toFixed(2);
      $('sag-req-val').readOnly = k !== 'custom';
    }
    $('sag-units').addEventListener('change', function () {
      var sys = val('sag-units'); if (sys === lastSys) return;
      var toMet = sys === 'metric';
      var conv = { 'sag-span': 0.3048, 'sag-h1': 0.3048, 'sag-h2': 0.3048, 'sag-w': 0.45359237 / 0.3048, 'sag-t': 0.45359237, 'sag-od': 25.4, 'sag-ice': 25.4, 'sag-req-val': 0.3048 };
      Object.keys(conv).forEach(function (id) {
        var el = $(id), v = Number(el.value);
        if (el.value !== '' && isFinite(v)) el.value = +(toMet ? v * conv[id] : v / conv[id]).toFixed(id === 'sag-w' ? 4 : 3);
      });
      lastSys = sys; labels(); setReq();
    });
    $('sag-req').addEventListener('change', setReq);
    labels(); setReq();
    function run6() {
      var units = val('sag-units'), imp = units === 'imperial', L = imp ? 'ft' : 'm';
      var ice = C.iceWeightPerLength(units, numOr0('sag-od'), numOr0('sag-ice'));
      if (numOr0('sag-ice') > 0 && !(num('sag-od') > 0)) { errors('sag-errors', ['Enter the cable outside diameter to add ice weight.']); setText('sag-result', '–'); setHtml('sag-details', ''); show('sag-status', false); return; }
      var w = num('sag-w') + ice;
      var r = C.sagCalc({ span: num('sag-span'), weight: w, tension: num('sag-t'), h1: num('sag-h1'), h2: num('sag-h2') });
      errors('sag-errors', r.errors);
      if (r.errors) { setText('sag-result', '–'); setHtml('sag-details', ''); show('sag-status', false); return; }
      var req = num('sag-req-val');
      setText('sag-result', fmt(r.lowPointHeight, 2) + ' ' + L);
      setText('sag-result-alt', 'Lowest point of the cable above ground, ' + fmt(r.lowPointX, 1) + ' ' + L + ' from pole 1');
      if (req > 0) {
        var spare = r.lowPointHeight - req;
        if (spare >= 0) status('sag-status', 'ok', '✓ Clearance OK: ' + fmt(spare, 2) + ' ' + L + ' above the ' + fmt(req, 2) + ' ' + L + ' minimum');
        else status('sag-status', 'bad', '✕ Clearance fails: ' + fmt(-spare, 2) + ' ' + L + ' too low for the ' + fmt(req, 2) + ' ' + L + ' minimum');
      } else show('sag-status', false);
      setHtml('sag-details',
        item('Sag at mid-span', fmt(r.midSag, 3) + ' ' + L) +
        item('Sag as % of span', fmt(r.midSag / num('sag-span') * 100, 2) + '%') +
        item('Load used (cable' + (ice > 0 ? ' + ice' : '') + ')', fmt(w, 4) + ' ' + (imp ? 'lb/ft' : 'kg/m')) +
        item('Ice weight added', fmt(ice, 4) + ' ' + (imp ? 'lb/ft' : 'kg/m')) +
        item('Highest tension (at support)', fmt(r.maxSupportTension, 0) + ' ' + (imp ? 'lbf' : 'kgf')) +
        item('Cable length in span', fmt(r.cableLength, 3) + ' ' + L + ' (+' + fmt(r.slack, 3) + ')'));
    }
    onAny(run6); run6();
  }
})();
