// Unit tests for assets/js/osp-calc.js.  Run:  node scripts/test_osp_calc.js
'use strict';
const C = require('../assets/js/osp-calc.js');
let pass = 0, fail = 0;
function near(actual, expected, tol, msg) {
  const ok = Math.abs(actual - expected) <= tol;
  ok ? pass++ : fail++;
  if (!ok) console.log('FAIL ' + msg + ': got ' + actual + ', expected ' + expected + ' (tol ' + tol + ')');
}
function eq(actual, expected, msg) {
  const ok = actual === expected;
  ok ? pass++ : fail++;
  if (!ok) console.log('FAIL ' + msg + ': got ' + JSON.stringify(actual) + ', expected ' + JSON.stringify(expected));
}

// ---------- Units ----------
near(C.convertForce(1, 'lbf', 'N'), 4.4482216152605, 1e-12, 'lbf to N');
near(C.convertForce(1, 'kgf', 'lbf'), 2.2046226218, 1e-9, 'kgf to lbf');
near(C.convertForce(1, 'kN', 'lbf'), 224.80894309971, 1e-8, 'kN to lbf');

// ---------- Feet and inches ----------
const a = C.ftInToInches(23, 7, 0, 16), b = C.ftInToInches(4, 11, 0, 16);
eq(C.formatFtIn(C.ftInOperate(a, '+', b).inches, 16).text, "28' 6\"", "23'7\" + 4'11\"");
eq(C.formatFtIn(C.ftInOperate(a, '-', b).inches, 16).text, "18' 8\"", "23'7\" - 4'11\"");
eq(C.formatFtIn(C.ftInOperate(b, '-', a).inches, 16).text, "-18' 8\"", 'negative result');
eq(C.formatFtIn(C.ftInOperate(C.ftInToInches(10, 0), '/', 3).inches, 16).text, "3' 4\"", "10' / 3");
eq(C.formatFtIn(C.ftInToInches(5, 3, 3, 8), 16).text, "5' 3 3/8\"", 'fraction reduce 6/16 -> 3/8');
eq(C.formatFtIn(C.ftInToInches(0, 11, 63, 64), 16).text, "1' 0\"", 'rounding carries into feet');
eq(C.formatFtIn(C.ftInToInches(2, 6, 1, 2) * 3, 16).text, "7' 7 1/2\"", "2'6 1/2\" x 3");
near(C.ftInOperate(C.ftInToInches(15, 6), 'ratio', C.ftInToInches(3, 1)).ratio, 186 / 37, 1e-12, 'ratio');
near(C.inchesBreakdown(12).metres, 0.3048, 1e-12, '1 ft = 0.3048 m');
near(C.inchesBreakdown(C.ftInToInches(15, 6)).metres, 4.7244, 1e-9, "15'6\" in metres");
eq(C.formatFtIn(C.metresToInches(1), 16).text, "3' 3 3/8\"", '1 m to ft-in (39.37 in)');
eq(C.formatFtIn(1 / 3, 16).exact, false, 'inexact flag');
eq(C.ftInOperate(5, '/', 0).error !== undefined, true, 'divide by zero');

// ---------- Down guy ----------
let g = C.guyCalc({ lineType: 'deadend', guyHeight: 30, lead: 30, attachments: [{ tension: 1000, height: 30 }] });
near(g.guyTension, 1000 * Math.SQRT2, 1e-9, 'dead-end 1:1 guy tension');
near(g.verticalOnPole, 1000, 1e-9, 'dead-end 1:1 vertical');
near(g.guyAngleDeg, 45, 1e-9, '1:1 angle');
g = C.guyCalc({ lineType: 'angle', angleDeg: 30, guyHeight: 25, lead: 20, attachments: [{ tension: 2000, height: 25 }] });
near(g.horizontalTotal, 2 * 2000 * Math.sin(15 * Math.PI / 180), 1e-9, '30 deg line angle load');
near(g.guyTension, g.horizontalTotal * Math.hypot(25, 20) / 20, 1e-9, 'angle guy tension');
// Two cables, guy below one of them: moment balance
g = C.guyCalc({ lineType: 'deadend', guyHeight: 24, lead: 24, attachments: [{ tension: 1500, height: 24 }, { tension: 1000, height: 21 }] });
near(g.moment, 1500 * 24 + 1000 * 21, 1e-9, 'moment');
near(g.guyHorizontal, (1500 * 24 + 1000 * 21) / 24, 1e-9, 'guy horizontal');
near(g.guyTension, (1500 * 24 + 1000 * 21) / 24 * Math.SQRT2, 1e-9, 'two-cable guy tension');
// 180 deg deflection = full reversal = 2T
g = C.guyCalc({ lineType: 'angle', angleDeg: 180, guyHeight: 10, lead: 10, attachments: [{ tension: 100, height: 10 }] });
near(g.horizontalTotal, 200, 1e-9, '180 deg = 2T');
eq(C.guyCalc({ lineType: 'deadend', guyHeight: 0, lead: 10, attachments: [{ tension: 1, height: 1 }] }).errors.length > 0, true, 'guy validation');
const sc = C.strandCheck(5000, 0.5);
eq(sc.filter(s => s.ok)[0].size, '5/16" EHS', 'strand pick: 5000 lbf at 50% needs >= 10000');

// ---------- Duct fill ----------
let d = C.ductFill(33, [{ count: 1, od: 15 }]);
near(d.fillPct, (15 / 33) ** 2 * 100, 1e-9, 'single cable fill');
eq(d.limitPct, 53, '1-cable limit');
d = C.ductFill(1.5, [{ count: 3, od: 0.5 }]);
near(d.fillPct, 3 * 0.25 / 2.25 * 100, 1e-9, '3 cables fill = 33.3%');
near(d.jam.ratio, 3.15, 1e-12, 'jam ratio 1.05 x 1.5 / 0.5');
eq(d.jam.risk, true, 'jam risk in 2.8-3.2');
d = C.ductFill(2, [{ count: 3, od: 0.5 }]);
eq(d.jam.risk, false, 'jam ratio 4.2 no risk');
d = C.ductFill(4, [{ count: 2, od: 1.0 }]);
eq(d.limitPct, 31, '2-cable limit');
eq(d.fillOk, true, '2 x 1in in 4in = 12.5% ok');
d = C.ductFill(1, [{ count: 4, od: 0.4 }]);
near(d.fillPct, 64, 1e-9, '4 x 0.4 in 1.0 = 64%');
eq(d.fillOk, false, '64% over 40% limit');
near(C.maxEqualCableOd(1, 1), Math.sqrt(0.53), 1e-12, 'max single OD');

// ---------- Loss budget (matches the Day 42 worked example) ----------
let L = C.lossBudget({ distanceKm: 20, attenuation: 0.35, splices: 10, spliceLoss: 0.1, connectors: 4, connectorLoss: 0.5, splitters: [17.5], margin: 0, budgetMin: 13, budgetMax: 28 });
near(L.total, 27.5, 1e-9, 'Day 42 example total 27.5 dB');
near(L.headroom, 0.5, 1e-9, 'Day 42 headroom 0.5 dB');
eq(L.passMax, true, 'passes B+ with no margin');
L = C.lossBudget({ distanceKm: 20, attenuation: 0.35, splices: 10, spliceLoss: 0.1, connectors: 4, connectorLoss: 0.5, splitters: [17.5], margin: 3, budgetMin: 13, budgetMax: 28 });
eq(L.passMax, false, 'fails B+ with 3 dB margin');
near(L.maxReachKm, (28 - (1 + 2 + 17.5 + 3)) / 0.35, 1e-9, 'max reach');
L = C.lossBudget({ distanceKm: 0.5, attenuation: 0.35, splices: 0, spliceLoss: 0.1, connectors: 2, connectorLoss: 0.5, splitters: [], margin: 0, budgetMin: 13, budgetMax: 28 });
eq(L.belowMin, true, 'too little loss flags attenuator');
near(C.splitterIdealDb(32), 15.0514997832, 1e-9, 'ideal 1:32 = 15.05 dB');

// ---------- Fiber colour code ----------
let f = C.fiberLookup(87, 12);
eq(f.tube.position + ' ' + f.tube.color + ' / ' + f.fiberInTube.color, '8 Black / Green', 'fiber 87');
f = C.fiberLookup(144, 12);
eq(f.tube.color + '/' + f.fiberInTube.color, 'Aqua/Aqua', 'fiber 144');
f = C.fiberLookup(1, 12);
eq(f.tube.color + '/' + f.fiberInTube.color, 'Blue/Blue', 'fiber 1');
f = C.fiberLookup(13, 12);
eq(f.tube.color + '/' + f.fiberInTube.color, 'Orange/Blue', 'fiber 13');
f = C.fiberLookup(232, 12); // tube 20
eq(f.tube.label, 'Black with yellow stripe', 'tube 20 = black/yellow');
f = C.fiberLookup(157, 12); // tube 14
eq(f.tube.label, 'Orange with black stripe', 'tube 14 = orange/black');
f = C.fiberLookup(14, 24); // 24-fiber tube, position 14
eq(f.fiberInTube.label, 'Orange with black stripe', '24f tube pos 14');
eq(C.fiberNumberFrom(8, 3, 12), 87, 'reverse lookup');
for (let n = 1; n <= 288; n++) { const r = C.fiberLookup(n, 12); if (C.fiberNumberFrom(r.tube.position, r.fiberInTube.position, 12) !== n) { fail++; console.log('FAIL roundtrip ' + n); } }
pass++;
eq(C.fiberLookup(0, 12).error !== undefined, true, 'fiber 0 invalid');

// ---------- Sag (catenary) ----------
let s = C.sagCalc({ span: 150, weight: 0.5, tension: 1000, h1: 25, h2: 25 });
const aC = 2000;
near(s.midSag, aC * (Math.cosh(150 / 2 / aC) - 1), 1e-9, 'level catenary sag');
near(s.midSag, 1.40625, 0.001, 'close to parabolic wS^2/8H');
near(s.lowPointX, 75, 1e-6, 'level low point at mid-span');
near(s.lowPointHeight, 25 - s.midSag, 1e-9, 'level low point height');
near(s.maxSupportTension, 1000 * Math.cosh(75 / aC), 1e-6, 'support tension');
// Unequal supports: compare with brute-force scan of the solved curve and the geometry
s = C.sagCalc({ span: 200, weight: 0.8, tension: 900, h1: 30, h2: 22 });
(function () {
  const a2 = 900 / 0.8;
  // Independent check: low point x0 satisfies a(cosh((S-x0)/a) - cosh(x0/a)) = h2 - h1
  const lhs = a2 * (Math.cosh((200 - s.lowPointX) / a2) - Math.cosh(s.lowPointX / a2));
  near(lhs, 22 - 30, 1e-6, 'unequal supports solved');
  const yAt = x => 30 + a2 * (Math.cosh((x - s.lowPointX) / a2) - Math.cosh(s.lowPointX / a2));
  near(yAt(200), 22, 1e-6, 'curve passes through far support');
  let minY = Infinity; for (let x = 0; x <= 200; x += 0.01) minY = Math.min(minY, yAt(x));
  near(s.lowPointHeight, minY, 1e-4, 'lowest point matches scan');
})();
// Steep span where the low point is beyond the lower support
s = C.sagCalc({ span: 50, weight: 0.3, tension: 2000, h1: 40, h2: 20 });
near(s.lowPointHeight, 20, 1e-9, 'low point at lower support');
// Metric: same physics in m, kg/m, kgf
s = C.sagCalc({ span: 45.72, weight: 0.5 * 0.45359237 / 0.3048, tension: 1000 * 0.45359237, h1: 7.62, h2: 7.62 });
near(s.midSag / 0.3048, 1.4064, 0.001, 'metric gives same sag');
// Ice: 0.5 in radial on 0.6 in cable
near(C.iceWeightPerLength('imperial', 0.6, 0.5), 57 * Math.PI * 0.5 * 1.1 / 144, 1e-12, 'ice weight imperial');
near(C.iceWeightPerLength('metric', 0.6 * 25.4, 0.5 * 25.4), C.iceWeightPerLength('imperial', 0.6, 0.5) * 0.45359237 / 0.3048, 1e-9, 'ice weight metric = imperial');
eq(C.sagCalc({ span: 0, weight: 1, tension: 1, h1: 1, h2: 1 }).errors.length > 0, true, 'sag validation');

// ---------- Wind ----------
near(C.windOnCable({ pressure: 4, pressureUnit: 'psf', diameter: 1, iceRadial: 0, diaUnit: 'in', windSpan: 150, lengthUnit: 'ft', forceUnit: 'lbf' }), 50, 1e-9, 'wind 4 psf x 1 in x 150 ft = 50 lbf');
near(C.windOnCable({ pressure: 4, pressureUnit: 'psf', diameter: 1, iceRadial: 0.5, diaUnit: 'in', windSpan: 150, lengthUnit: 'ft', forceUnit: 'lbf' }), 100, 1e-9, 'wind with 0.5 in ice doubles 1 in cable');
near(C.windOnCable({ pressure: 4 * C.PA_PER_PSF, pressureUnit: 'Pa', diameter: 25.4, iceRadial: 12.7, diaUnit: 'mm', windSpan: 45.72, lengthUnit: 'm', forceUnit: 'lbf' }), 100, 1e-6, 'metric wind same as imperial');
near(C.windOnCable({ pressure: 500, pressureUnit: 'Pa', diameter: 20, iceRadial: 0, diaUnit: 'mm', windSpan: 50, lengthUnit: 'm', forceUnit: 'kN' }), 0.5, 1e-12, '500 Pa x 0.02 m x 50 m = 500 N');
let wp = C.windOnPole({ pressure: 4, pressureUnit: 'psf', height: 34, topDia: 6.68, groundDia: 10.5, diaUnit: 'in', lengthUnit: 'ft', forceUnit: 'lbf' });
near(wp.force, 4 * 34 * (6.68 + 10.5) / 2 / 12, 1e-9, 'pole wind force');
near(wp.force, 97.35, 0.01, 'pole wind about 97.3 lbf');
near(wp.height, 34 * (10.5 + 2 * 6.68) / (3 * 17.18), 1e-9, 'pole wind centroid');
near(C.windOnPole({ pressure: 4, pressureUnit: 'psf', height: 34, topDia: 8, groundDia: 8, diaUnit: 'in', lengthUnit: 'ft' }).height, 17, 1e-12, 'straight pole centroid at mid height');
g = C.guyCalc({ lineType: 'angle', angleDeg: 30, guyHeight: 25, lead: 25, attachments: [{ tension: 2000, height: 25 }],
  extraLoads: [{ horizontal: 100, height: 25 }, { horizontal: wp.force, height: wp.height }] });
near(g.cableHorizontal, 4000 * Math.sin(Math.PI / 12), 1e-9, 'combined cable side load');
near(g.windHorizontal, 100 + wp.force, 1e-9, 'combined wind side load');
near(g.guyHorizontal, (g.cableHorizontal * 25 + 100 * 25 + wp.force * wp.height) / 25, 1e-9, 'combined guy horizontal');
near(g.guyTension, g.guyHorizontal * Math.SQRT2, 1e-9, 'combined guy tension at 1:1');
let g1 = C.guyCalc({ lineType: 'angle', angleDeg: 30, guyHeight: 25, lead: 25, attachments: [{ tension: 2000, height: 25 }], extraLoads: [{ horizontal: 100, height: 25 }], tensionLF: 1.65, windLF: 2.5 });
near(g1.guyHorizontal, 4000 * Math.sin(Math.PI / 12) * 1.65 + 250, 1e-9, 'load factors applied separately');
eq(C.guyCalc({ lineType: 'deadend', guyHeight: 10, lead: 10, attachments: [{ tension: 1, height: 1 }], windLF: 0 }).errors.length > 0, true, 'load factor validation');
eq(C.NESC_DISTRICTS.heavy.psf === 4 && C.NESC_DISTRICTS.heavy.iceIn === 0.5 && C.NESC_DISTRICTS.light.psf === 9, true, 'NESC district values');

console.log(pass + ' passed, ' + fail + ' failed');
process.exit(fail ? 1 : 0);
