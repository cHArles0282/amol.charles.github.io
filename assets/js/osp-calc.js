/*
 * OSP field calculators: calculation engine.
 * Pure functions only (no DOM), so every formula can be unit-tested with Node:
 *   node scripts/test_osp_calc.js
 */
(function (root, factory) {
  if (typeof module === 'object' && module.exports) module.exports = factory();
  else root.OSPCalc = factory();
})(typeof self !== 'undefined' ? self : this, function () {
  'use strict';

  // ---------- Units ----------
  var IN_PER_FT = 12;
  var MM_PER_IN = 25.4;               // exact by definition
  var M_PER_FT = 0.3048;              // exact by definition
  var N_PER_LBF = 4.4482216152605;    // exact by definition (lbf = 0.45359237 kg x 9.80665)
  var N_PER_KGF = 9.80665;            // exact by definition
  var FORCE_TO_N = { lbf: N_PER_LBF, kN: 1000, kgf: N_PER_KGF, N: 1 };

  function convertForce(value, from, to) {
    return value * FORCE_TO_N[from] / FORCE_TO_N[to];
  }

  function gcd(a, b) { a = Math.abs(a); b = Math.abs(b); while (b) { var t = b; b = a % b; a = t; } return a || 1; }

  // ---------- 1. Feet and inches ----------
  // Lengths are carried as decimal inches.
  function ftInToInches(feet, inches, fracNum, fracDen, negative) {
    var v = (Number(feet) || 0) * IN_PER_FT + (Number(inches) || 0) + (fracDen ? (Number(fracNum) || 0) / fracDen : 0);
    return negative ? -v : v;
  }

  // Round to the nearest 1/denominator inch and format as  23' 7 1/2"
  function formatFtIn(totalInches, denominator) {
    denominator = denominator || 16;
    var sign = totalInches < 0 ? '-' : '';
    var units = Math.round(Math.abs(totalInches) * denominator); // whole 1/den units
    var perFoot = IN_PER_FT * denominator;
    var ft = Math.floor(units / perFoot);
    var rem = units - ft * perFoot;
    var inch = Math.floor(rem / denominator);
    var num = rem - inch * denominator;
    var fracText = '';
    if (num) { var g = gcd(num, denominator); fracText = ' ' + (num / g) + '/' + (denominator / g); }
    if (units === 0) sign = '';
    return {
      text: sign + ft + "' " + inch + fracText + '"',
      feet: ft, inches: inch, num: num ? num / gcd(num, denominator) : 0, den: num ? denominator / gcd(num, denominator) : 1,
      exact: Math.abs(units / denominator - Math.abs(totalInches)) < 1e-9
    };
  }

  // op: '+', '-' (b = inches) or '*', '/' (b = plain number) or 'ratio' (a / b, both inches)
  function ftInOperate(aInches, op, b) {
    switch (op) {
      case '+': return { inches: aInches + b };
      case '-': return { inches: aInches - b };
      case '*': return { inches: aInches * b };
      case '/': if (b === 0) return { error: 'Cannot divide by zero.' }; return { inches: aInches / b };
      case 'ratio': if (b === 0) return { error: 'Cannot divide by zero.' }; return { ratio: aInches / b };
      default: return { error: 'Unknown operation.' };
    }
  }

  function inchesBreakdown(totalInches) {
    return {
      inches: totalInches,
      feet: totalInches / IN_PER_FT,
      metres: totalInches * MM_PER_IN / 1000,
      centimetres: totalInches * MM_PER_IN / 10,
      millimetres: totalInches * MM_PER_IN
    };
  }

  function metresToInches(m) { return m * 1000 / MM_PER_IN; }

  // ---------- 2. Down guy and anchor ----------
  // attachments: [{tension, height}] tension = cable tension (horizontal), height above ground
  // lineType: 'deadend' | 'angle'; angleDeg = line deflection angle at the pole
  // Method: horizontal load of each cable -> moment about the ground line -> guy at guyHeight with lead.
  // The pole is treated as not resisting bending (the guy takes all of it): the usual conservative hand method.
  // Wind pressure units. 1 psf = 47.88025898 Pa.
  var PA_PER_PSF = 47.88025898;
  function pressureToPa(p, unit) { return unit === 'Pa' ? p : p * PA_PER_PSF; }
  function lenToM(x, unit) { return unit === 'm' ? x : x * M_PER_FT; }
  function diaToM(x, unit) { return unit === 'mm' ? x / 1000 : x * MM_PER_IN / 1000; }

  // Wind force on a cable (or bundle) over its wind span.
  // F = P x (d + 2 x radial ice) x wind span, on the projected area of a round surface.
  function windOnCable(o) {
    var d = diaToM((o.diameter || 0) + 2 * (o.iceRadial || 0), o.diaUnit);
    var n = pressureToPa(o.pressure, o.pressureUnit) * d * lenToM(o.windSpan, o.lengthUnit);
    return convertForce(n, 'N', o.forceUnit || 'lbf');
  }

  // Wind force on the pole above ground (tapered round pole = trapezoid in side view).
  // Returns the force and the height of its centre (centroid of the trapezoid).
  function windOnPole(o) {
    var H = o.height, dt = o.topDia, dg = o.groundDia;
    if (!(H > 0 && dt > 0 && dg > 0)) return { force: 0, height: 0 };
    var areaM2 = lenToM(H, o.lengthUnit) * (diaToM(dt, o.diaUnit) + diaToM(dg, o.diaUnit)) / 2;
    var n = pressureToPa(o.pressure, o.pressureUnit) * areaM2;
    return { force: convertForce(n, 'N', o.forceUnit || 'lbf'), height: H * (dg + 2 * dt) / (3 * (dg + dt)) };
  }

  function guyCalc(o) {
    var errors = [];
    if (!(o.guyHeight > 0)) errors.push('Guy attachment height must be more than 0.');
    if (!(o.lead > 0)) errors.push('Lead (pole to anchor distance) must be more than 0.');
    if (o.lineType === 'angle' && !(o.angleDeg > 0 && o.angleDeg <= 180)) errors.push('Line angle must be between 0 and 180 degrees.');
    var tLF = o.tensionLF === undefined ? 1 : o.tensionLF;
    var wLF = o.windLF === undefined ? 1 : o.windLF;
    if (!(tLF > 0)) errors.push('Load factor on cable tension must be more than 0.');
    if (!(wLF > 0)) errors.push('Load factor on wind must be more than 0.');
    var rows = (o.attachments || []).filter(function (a) { return a && a.tension > 0 && a.height > 0; });
    if (!rows.length) errors.push('Enter at least one cable with tension and height.');
    if (errors.length) return { errors: errors };

    var factor = o.lineType === 'angle' ? 2 * Math.sin((o.angleDeg * Math.PI / 180) / 2) : 1;
    var moment = 0, cableHorizontal = 0, windHorizontal = 0, windMoment = 0;
    var loads = rows.map(function (a) {
      var h = a.tension * factor * tLF;
      cableHorizontal += h;
      moment += h * a.height;
      return { horizontal: h, height: a.height, source: 'cable' };
    });
    (o.extraLoads || []).forEach(function (x) {
      if (!(x && x.horizontal > 0 && x.height > 0)) return;
      var h = x.horizontal * wLF;
      windHorizontal += h;
      windMoment += h * x.height;
      moment += h * x.height;
      loads.push({ horizontal: h, height: x.height, source: x.label || 'wind' });
    });
    var guyHorizontal = moment / o.guyHeight;
    var guyLength = Math.sqrt(o.guyHeight * o.guyHeight + o.lead * o.lead);
    var guyTension = guyHorizontal * guyLength / o.lead;
    var vertical = guyHorizontal * o.guyHeight / o.lead;
    return {
      factor: factor,
      loads: loads,
      cableHorizontal: cableHorizontal,
      windHorizontal: windHorizontal,
      windMoment: windMoment,
      horizontalTotal: cableHorizontal + windHorizontal,
      moment: moment,
      guyHorizontal: guyHorizontal,
      guyTension: guyTension,
      anchorPull: guyTension,
      verticalOnPole: vertical,
      guyAngleDeg: Math.atan2(o.guyHeight, o.lead) * 180 / Math.PI,
      guyLength: guyLength,
      leadToHeight: o.lead / o.guyHeight
    };
  }

  // NESC Rule 250B district loading (wind pressure on round surfaces and radial ice).
  var NESC_DISTRICTS = {
    heavy: { psf: 4, iceIn: 0.5, label: 'NESC Heavy (4 psf, 0.5 in ice)' },
    medium: { psf: 4, iceIn: 0.25, label: 'NESC Medium (4 psf, 0.25 in ice)' },
    light: { psf: 9, iceIn: 0, label: 'NESC Light (9 psf, no ice)' }
  };

  // ASTM A475 Extra High Strength (EHS) galvanized strand, minimum breaking strength (lbf)
  var EHS_STRAND = [
    { size: '1/4" EHS', lbf: 6650 },
    { size: '5/16" EHS', lbf: 11200 },
    { size: '3/8" EHS', lbf: 15400 },
    { size: '7/16" EHS', lbf: 20800 },
    { size: '1/2" EHS', lbf: 26900 }
  ];

  // allowedFraction: maximum share of breaking strength allowed in service (e.g. 0.5)
  function strandCheck(guyTensionLbf, allowedFraction) {
    var required = guyTensionLbf / allowedFraction;
    return EHS_STRAND.map(function (s) {
      return { size: s.size, lbf: s.lbf, ok: s.lbf >= required, usedPct: guyTensionLbf / s.lbf * 100 };
    });
  }

  // ---------- 3. Duct fill and jam ratio ----------
  // ductId and cable diameters in the same unit. cables: [{count, od}]
  function fillLimitPct(n) { return n <= 0 ? 0 : n === 1 ? 53 : n === 2 ? 31 : 40; }

  function ductFill(ductId, cables) {
    var errors = [];
    if (!(ductId > 0)) errors.push('Duct inside diameter must be more than 0.');
    var rows = (cables || []).filter(function (c) { return c && c.count > 0 && c.od > 0; });
    if (!rows.length) errors.push('Enter at least one cable (count and outside diameter).');
    if (errors.length) return { errors: errors };

    var n = 0, cableArea = 0, maxOd = 0, minOd = Infinity, sumOd = 0;
    rows.forEach(function (c) {
      var k = Math.round(c.count);
      n += k;
      cableArea += k * Math.PI * c.od * c.od / 4;
      sumOd += k * c.od;
      if (c.od > maxOd) maxOd = c.od;
      if (c.od < minOd) minOd = c.od;
    });
    var ductArea = Math.PI * ductId * ductId / 4;
    var fillPct = cableArea / ductArea * 100;
    var limit = fillLimitPct(n);
    var res = {
      cableCount: n,
      cableArea: cableArea,
      ductArea: ductArea,
      fillPct: fillPct,
      limitPct: limit,
      fillOk: fillPct <= limit + 1e-9,
      fits: maxOd < ductId,
      jam: null
    };
    // Jam ratio applies to exactly 3 cables of (nearly) the same size.
    if (n === 3) {
      var similar = (maxOd - minOd) / maxOd <= 0.05;
      var avg = sumOd / 3;
      var ratio = 1.05 * ductId / avg;
      res.jam = {
        similar: similar,
        ratio: ratio,
        ratioRaw: ductId / avg,
        risk: similar && ratio >= 2.8 && ratio <= 3.2
      };
    }
    return res;
  }

  // Largest single-cable OD that keeps a given number of equal cables within the fill limit
  function maxEqualCableOd(ductId, n) {
    return ductId * Math.sqrt(fillLimitPct(n) / 100 / n);
  }

  // ---------- 4. Optical loss budget and splitters ----------
  var PON_CLASSES = {
    'GPON B+': { min: 13, max: 28 },
    'GPON C+': { min: 17, max: 32 },
    'XGS-PON N1': { min: 14, max: 29 },
    'XGS-PON N2': { min: 16, max: 31 },
    'XGS-PON E1': { min: 18, max: 33 },
    'XGS-PON E2': { min: 20, max: 35 }
  };

  // Typical maximum insertion loss for PLC splitters (editable defaults in the tool)
  var SPLITTER_TYPICAL = { 1: 0, 2: 3.7, 4: 7.3, 8: 10.5, 16: 13.8, 32: 17.5, 64: 21.0 };

  function splitterIdealDb(n) { return n > 1 ? 10 * Math.log10(n) : 0; }

  function lossBudget(o) {
    var errors = [];
    ['distanceKm', 'attenuation', 'splices', 'spliceLoss', 'connectors', 'connectorLoss', 'margin'].forEach(function (k) {
      if (!(o[k] >= 0)) errors.push('Check the value for ' + k + ' (must be 0 or more).');
    });
    if (!(o.budgetMax > 0)) errors.push('Maximum budget must be more than 0.');
    if (errors.length) return { errors: errors };

    var fiber = o.distanceKm * o.attenuation;
    var splice = o.splices * o.spliceLoss;
    var conn = o.connectors * o.connectorLoss;
    var split = (o.splitters || []).reduce(function (s, x) { return s + (x || 0); }, 0);
    var total = fiber + splice + conn + split;
    var withMargin = total + o.margin;
    var fixed = splice + conn + split + o.margin;
    return {
      fiber: fiber, splice: splice, connectors: conn, splitters: split,
      total: total,
      withMargin: withMargin,
      headroom: o.budgetMax - withMargin,
      passMax: withMargin <= o.budgetMax + 1e-9,
      belowMin: o.budgetMin > 0 && total < o.budgetMin - 1e-9,
      maxReachKm: o.attenuation > 0 ? Math.max(0, (o.budgetMax - fixed) / o.attenuation) : Infinity
    };
  }

  // ---------- 5. Fiber colour code (TIA-598) ----------
  var TIA_COLORS = [
    { name: 'Blue', hex: '#1f6feb' }, { name: 'Orange', hex: '#f97316' }, { name: 'Green', hex: '#16a34a' },
    { name: 'Brown', hex: '#8b5a2b' }, { name: 'Slate', hex: '#708090' }, { name: 'White', hex: '#f8fafc' },
    { name: 'Red', hex: '#dc2626' }, { name: 'Black', hex: '#111111' }, { name: 'Yellow', hex: '#facc15' },
    { name: 'Violet', hex: '#7c3aed' }, { name: 'Rose', hex: '#f4a6c0' }, { name: 'Aqua', hex: '#22d3ee' }
  ];

  // Position 1..24 -> colour. 13..24 repeat 1..12 with a black stripe/dash (yellow on black, position 20).
  // Above 24 the marking is manufacturer specific.
  function tiaPosition(pos) {
    var base = TIA_COLORS[(pos - 1) % 12];
    var set = Math.floor((pos - 1) / 12); // 0 = plain, 1 = striped, 2+ = manufacturer specific
    var stripe = null, label = base.name, standard = true;
    if (set === 1) { stripe = base.name === 'Black' ? 'Yellow' : 'Black'; label = base.name + ' with ' + stripe.toLowerCase() + ' stripe'; }
    else if (set >= 2) { standard = false; label = base.name + ' (position ' + pos + ': marking set by the manufacturer)'; }
    return { position: pos, color: base.name, hex: base.hex, stripe: stripe, label: label, standard: standard };
  }

  function fiberLookup(fiberNumber, perTube) {
    perTube = perTube || 12;
    if (!(fiberNumber >= 1) || Math.floor(fiberNumber) !== fiberNumber) return { error: 'Enter a whole fiber number, 1 or more.' };
    var tube = Math.floor((fiberNumber - 1) / perTube) + 1;
    var pos = (fiberNumber - 1) % perTube + 1;
    return { fiber: fiberNumber, tube: tiaPosition(tube), fiberInTube: tiaPosition(pos) };
  }

  function fiberNumberFrom(tube, pos, perTube) {
    perTube = perTube || 12;
    return (tube - 1) * perTube + pos;
  }

  // ---------- 6. Sag and clearance (catenary) ----------
  // Consistent units: span/heights (ft or m), weight per length (lb/ft or kg/m), tension (lbf or kgf).
  // h = horizontal tension component. Supports at (0, h1) and (S, h2).
  function iceWeightPerLength(units, odCable, radialIce) {
    // NESC ice density 57 lb/ft^3. Ring area = pi * t * (d + t).
    if (!(radialIce > 0)) return 0;
    if (units === 'imperial') return 57 * Math.PI * radialIce * (odCable + radialIce) / 144; // d, t in inches -> lb/ft
    var rho = 57 * 0.45359237 / Math.pow(M_PER_FT, 3); // kg/m^3 (about 913)
    return rho * Math.PI * (radialIce / 1000) * ((odCable + radialIce) / 1000); // d, t in mm -> kg/m
  }

  function sagCalc(o) {
    var errors = [];
    if (!(o.span > 0)) errors.push('Span must be more than 0.');
    if (!(o.weight > 0)) errors.push('Cable weight must be more than 0.');
    if (!(o.tension > 0)) errors.push('Horizontal tension must be more than 0.');
    if (!(o.h1 >= 0) || !(o.h2 >= 0)) errors.push('Attachment heights must be 0 or more.');
    if (errors.length) return { errors: errors };

    var S = o.span, w = o.weight, a = o.tension / w, h1 = o.h1, h2 = o.h2;
    var cosh = function (x) { return (Math.exp(x) + Math.exp(-x)) / 2; };
    // Find x0 (low point of the catenary) so that y(S) - y(0) = h2 - h1.
    var f = function (x0) { return a * (cosh((S - x0) / a) - cosh(x0 / a)) - (h2 - h1); };
    var lo = -50 * S - 50 * a, hi = 50 * S + 50 * a;
    if (f(lo) * f(hi) > 0) return { errors: ['Could not solve this span. Check the inputs.'] };
    for (var i = 0; i < 300; i++) {
      var mid = (lo + hi) / 2;
      if (f(lo) * f(mid) <= 0) hi = mid; else lo = mid;
    }
    var x0 = (lo + hi) / 2;
    var y = function (x) { return h1 + a * (cosh((x - x0) / a) - cosh(x0 / a)); };
    var lowX, lowY;
    if (x0 <= 0) { lowX = 0; lowY = h1; } else if (x0 >= S) { lowX = S; lowY = h2; } else { lowX = x0; lowY = y(x0); }
    var chordMid = (h1 + h2) / 2;
    var midSag = chordMid - y(S / 2);
    var tensionSupport1 = o.tension * cosh(x0 / a);
    var tensionSupport2 = o.tension * cosh((S - x0) / a);
    // Arc length of the catenary between supports
    var sinh = function (x) { return (Math.exp(x) - Math.exp(-x)) / 2; };
    var length = a * (sinh((S - x0) / a) + sinh(x0 / a));
    return {
      catenaryConstant: a,
      midSag: midSag,
      parabolicSagLevel: w * S * S / (8 * o.tension),
      lowPointX: lowX,
      lowPointHeight: lowY,
      maxSupportTension: Math.max(tensionSupport1, tensionSupport2),
      cableLength: length,
      slack: length - Math.sqrt(S * S + (h2 - h1) * (h2 - h1))
    };
  }

  // Common NESC minimum clearances for communication cables (feet)
  var CLEARANCES_FT = { road: 15.5, pedestrian: 9.5 };

  return {
    units: { IN_PER_FT: IN_PER_FT, MM_PER_IN: MM_PER_IN, M_PER_FT: M_PER_FT, N_PER_LBF: N_PER_LBF, N_PER_KGF: N_PER_KGF },
    convertForce: convertForce,
    ftInToInches: ftInToInches, formatFtIn: formatFtIn, ftInOperate: ftInOperate, inchesBreakdown: inchesBreakdown, metresToInches: metresToInches,
    guyCalc: guyCalc, strandCheck: strandCheck, EHS_STRAND: EHS_STRAND,
    windOnCable: windOnCable, windOnPole: windOnPole, NESC_DISTRICTS: NESC_DISTRICTS, PA_PER_PSF: PA_PER_PSF,
    ductFill: ductFill, fillLimitPct: fillLimitPct, maxEqualCableOd: maxEqualCableOd,
    lossBudget: lossBudget, PON_CLASSES: PON_CLASSES, SPLITTER_TYPICAL: SPLITTER_TYPICAL, splitterIdealDb: splitterIdealDb,
    TIA_COLORS: TIA_COLORS, tiaPosition: tiaPosition, fiberLookup: fiberLookup, fiberNumberFrom: fiberNumberFrom,
    iceWeightPerLength: iceWeightPerLength, sagCalc: sagCalc, CLEARANCES_FT: CLEARANCES_FT
  };
});
