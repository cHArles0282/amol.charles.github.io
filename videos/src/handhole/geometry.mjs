import * as G from "../kit/lathe.mjs";
const TAU = Math.PI * 2;
const unit = G.unit3;
const add = G.add3;
const mul = G.mul3;
const sub = G.sub3;
const dot = G.dot3;
const cross = G.cross3;
export const frame = (o, a, u) => {
  const A = unit(a);
  const U = unit(sub(u, mul(A, dot(u, A))));
  return { o, a: A, u: U, v: cross(A, U) };
};
const AX = { x: [1, 0, 0], y: [0, 1, 0], z: [0, 0, 1] };
const NX = [-1, 0, 0];
const NY = [0, -1, 0];
const NZ = [0, 0, -1];
const vx = (X) => -X;
const FONT = "Helvetica, Arial, sans-serif";
const ring = (r, steps = 72) =>
  Array.from({ length: steps }, (_, j) => {
    const a = (TAU * j) / steps;
    return `${j ? "L" : "M"}${(r * Math.cos(a)).toFixed(3)} ${(r * Math.sin(a)).toFixed(3)}`;
  }).join("") + "Z";
const rrect = (x0, y0, x1, y1, r) =>
  `M${x0 + r} ${y0}H${x1 - r}A${r} ${r} 0 0 1 ${x1} ${y0 + r}V${y1 - r}A${r} ${r} 0 0 1 ${x1 - r} ${y1}H${x0 + r}A${r} ${r} 0 0 1 ${x0} ${y1 - r}V${y0 + r}A${r} ${r} 0 0 1 ${x0 + r} ${y0}Z`;
const text = (x, y, s, size, { tone = "hi", anchor = "middle", weight = 400, family = FONT, style = "" } = {}) =>
  `<text class="iso-face-text" data-tone="${tone}" font-size="${size}" text-anchor="${anchor}"${weight !== 400 ? ` font-weight="${weight}"` : ""} style="font-family:${family.replace(/"/g, "'")};letter-spacing:.08em;${style}" transform="translate(${x.toFixed(3)} ${y.toFixed(3)})">${s}</text>`;
const line = (d, tone = "lo") => `<path class="iso-line" data-tone="${tone}" d="${d}"/>`;
function roundedRect(u0, v0, u1, v1, r, round = [1, 1, 1, 1], steps = 8) {
  const out = [];
  const corner = (cu, cv, a0) => {
    for (let j = 0; j <= steps; j++) {
      const a = a0 + (j / steps) * (Math.PI / 2);
      out.push([cu + r * Math.cos(a), cv + r * Math.sin(a)]);
    }
  };
  if (round[0]) corner(u0 + r, v0 + r, Math.PI);
  else out.push([u0, v0]);
  if (round[1]) corner(u1 - r, v0 + r, 1.5 * Math.PI);
  else out.push([u1, v0]);
  if (round[2]) corner(u1 - r, v1 - r, 0);
  else out.push([u1, v1]);
  if (round[3]) corner(u0 + r, v1 - r, 0.5 * Math.PI);
  else out.push([u0, v1]);
  return out;
}

export function buildObject(T, { layer }) {
  const parts = {};
  const groups = {};
  const explode = [];
  const anchors = {};
  const features = [];
  const L = layer;
  const root = T.group("root", { free: { origin: [0, 0, 250] } });
  groups.root = root;
  const assembly = (name, dir, travel, delay = 0, parent = root) => {
    const g = T.group(name, { parent, slide: { direction: unit(dir), travel } });
    groups[name] = g;
    explode.push({ name, travel, delay });
    return g;
  };
  const hinge = (name, parent, point, axis, range) => {
    const g = T.group(name, { parent, hinge: { point, axis, range } });
    groups[name] = g;
    return g;
  };
  const part = (p) => (parts[p.name] = p);
  const prismOn =
    (axis, u) =>
    (name, group, poly, s0, s1, o = {}) =>
      part(T.prism({ name, group, layer: L, F: frame([0, 0, 0], axis, u), polygon: poly, s0, s1, steps: 5, tone: o.tone ?? "hi", crease: o.crease ?? "lo", bevel: o.bevel ?? 0, material: o.material, lit: o.lit, details: o.details }));
  const prismZ = prismOn(AX.z, AX.x);
  const round = (name, group, F, s0, s1, r, o = {}) =>
    part(T.round({ name, group, layer: L, F, s0, s1, r, ends: o.ends, tone: o.tone ?? "hi", crease: o.crease ?? "lo", material: o.material, lit: o.lit, details: o.details }));
  const plane = (p, o, u, v, svg, normal, fade = [0.04, 0.3]) => T.plane({ part: p, o, u, v, svg, normal, fade });
  // world-axis box: x range, y range, z range
  const bx = (name, group, [x0, x1], [y0, y1], [z0, z1], o = {}) =>
    prismZ(name, group, [[x0, y0], [x1, y0], [x1, y1], [x0, y1]], z0, z1, o);
  const FRONT = { u: [-1, 0, 0], v: [0, 0, -1] };
  const BACK = { u: [1, 0, 0], v: [0, 0, -1] };
  const TOP = { u: [-1, 0, 0], v: [0, 1, 0] };

  // ---- dimensions (mm): 24 x 36 x 24 in polymer-concrete handhole ----
  const IX = 280, IY = 432, OX = 305, OY = 457, H = 610, COV = 50;
  const PADX = 430, PADY = 610, PADT = 70;
  const duct = { r: 57, z: 250, live: -175, spare: 100 };

  // ---- ground: gravel base and surface pad ----
  const gravel = assembly("gravel", NZ, 130, 0.34);
  const gv = bx("gravel", gravel, [-440, 440], [-580, 580], [-100, 0], { material: "bean", tone: "mid", crease: "faint" });
  {
    let d = "";
    for (let i = 0; i < 26; i++) {
      const x = -400 + ((i * 97) % 800);
      const y = -540 + ((i * 53) % 1080);
      d += `M${x} ${y}h14`;
    }
    plane(gv, [0, 0, 0.02 - 0], TOP.u, TOP.v, line(d, "faint"), AX.z);
  }
  const padG = {
    F: assembly("pad.F", AX.y, 240, 0.04),
    B: assembly("pad.B", NY, 240, 0.04),
    L: assembly("pad.L", NX, 240, 0.04),
    R: assembly("pad.R", AX.x, 240, 0.04),
  };
  const padTone = { material: "porcelain", tone: "mid", crease: "faint" };
  bx("pad.F", padG.F, [-PADX, PADX], [OY, PADY], [H - PADT, H], padTone);
  bx("pad.B", padG.B, [-PADX, PADX], [-PADY, -OY], [H - PADT, H], padTone);
  bx("pad.L", padG.L, [-PADX, -OX], [-OY, OY], [H - PADT, H], padTone);
  bx("pad.R", padG.R, [OX, PADX], [-OY, OY], [H - PADT, H], padTone);

  // ---- walls (open-bottom box), each with its cover ledge ----
  const wallG = {
    F: assembly("wall.F", AX.y, 150, 0.2),
    B: assembly("wall.B", NY, 150, 0.2),
    L: assembly("wall.L", NX, 150, 0.2),
    R: assembly("wall.R", AX.x, 150, 0.2),
  };
  const wm = { material: "steel", tone: "hi", crease: "faint" };
  const wF = bx("wall.F", wallG.F, [-OX, OX], [IY, OY], [0, H], wm);
  const wB = bx("wall.B", wallG.B, [-OX, OX], [-OY, -IY], [0, H], wm);
  const wL = bx("wall.L", wallG.L, [-OX, -IX], [-IY, IY], [0, H], wm);
  const wR = bx("wall.R", wallG.R, [IX, OX], [-IY, IY], [0, H], wm);
  const ribs = (w, h, n, tone = "faint") => {
    let d = "";
    for (let i = 1; i < n; i++) d += `M${(-w / 2 + (w * i) / n).toFixed(1)} ${-h / 2 + 24}V${h / 2 - 24}`;
    return line(d, tone);
  };
  plane(wF, [0, OY + 0.02, H / 2], FRONT.u, FRONT.v, ribs(2 * OX, H, 8), AX.y);
  plane(wB, [0, -OY - 0.02, H / 2], BACK.u, BACK.v, ribs(2 * OX, H, 8), NY);
  plane(wL, [-OX - 0.02, 0, H / 2], [0, 1, 0], FRONT.v, ribs(2 * OY, H, 12), NX);
  plane(wR, [OX + 0.02, 0, H / 2], [0, -1, 0], FRONT.v, ribs(2 * OY, H, 12), AX.x);
  const LED = 22, LZ = [H - COV - 25, H - COV];
  bx("ledge.F", wallG.F, [-IX, IX], [IY - LED, IY], LZ, { material: "steel", tone: "mid", crease: "faint" });
  bx("ledge.B", wallG.B, [-IX, IX], [-IY, -IY + LED], LZ, { material: "steel", tone: "mid", crease: "faint" });
  bx("ledge.L", wallG.L, [-IX, -IX + LED], [-IY + LED, IY - LED], LZ, { material: "steel", tone: "mid", crease: "faint" });
  bx("ledge.R", wallG.R, [IX - LED, IX], [-IY + LED, IY - LED], LZ, { material: "steel", tone: "mid", crease: "faint" });

  // ---- duct bank: stub inside the wall, run outside, spare capped ----
  const dm = { material: "gunmetal", tone: "hi" };
  for (const [k, sgn] of [["F", 1], ["B", -1]]) {
    const wg = wallG[k];
    for (const [tag, X] of [["live", duct.live], ["spare", duct.spare]]) {
      const run = assembly(`duct.${k}.${tag}`, [0, sgn, 0], 330, 0.02);
      const Fo = frame([X, sgn * OY, duct.z], [0, sgn, 0], AX.z);
      round(`duct.${k}.${tag}.run`, run, Fo, 0, 300, duct.r, { ...dm, details: { seams: [60, 150, 240] } });
      const Fi = frame([X, sgn * IY, duct.z], [0, -sgn, 0], AX.z);
      round(`duct.${k}.${tag}.stub`, wg, Fi, 0, 40, duct.r, { material: "steel", tone: "hi", details: { seams: [26] } });
      if (tag === "spare") round(`duct.${k}.spare.cap`, wg, frame([X, sgn * (IY - 40), duct.z], [0, -sgn, 0], AX.z), 0, 5, duct.r - 6, { material: "signal", tone: "mid" });
    }
  }

  // ---- splice closure on the left wall, cable to both ducts ----
  const clos = assembly("closure", AX.z, 300, 0.1);
  {
    const X = duct.live, Z = duct.z;
    const F = (s) => frame([X, s, Z], AX.y, AX.z);
    round("closure.body", clos, frame([X, -180, Z], AX.y, AX.z), 0, 360, 70, { material: "gunmetal", tone: "hi", details: { seams: [60, 300], ribs: { s0: 20, s1: 340, count: 28, fade: [0.1, 0.6], tone: "faint" } } });
    round("closure.cap.F", clos, frame([X, 180, Z], AX.y, AX.z), 0, 20, 76, { material: "steel", tone: "hi" });
    round("closure.cap.B", clos, frame([X, -200, Z], AX.y, AX.z), 0, 20, 76, { material: "steel", tone: "hi" });
    round("cable.F", clos, frame([X, 200, Z], AX.y, AX.z), 0, IY - 40 - 200, 14, { material: "rubber", tone: "hi" });
    round("cable.B", clos, frame([X, -200, Z], [0, -1, 0], AX.z), 0, IY - 40 - 200, 14, { material: "rubber", tone: "hi" });
    for (const y of [-100, 100]) bx(`closure.bracket.${y > 0 ? "F" : "B"}`, wallG.L, [-IX, X - 71.5], [y - 15, y + 15], [Z - 60, Z + 60], { material: "chrome", tone: "mid" });
  }

  // ---- cable rack on the right wall with a slack loop ----
  {
    const rk = { material: "chrome", tone: "mid" };
    bx("rack.channel", wallG.R, [IX - 6, IX], [-200, 200], [100, 420], rk);
    bx("rack.arm.low", wallG.R, [190, IX - 6], [-25, 25], [125, 141], rk);
    for (const [s, n] of [[1, "F"], [-1, "B"]]) bx(`rack.arm.${n}`, wallG.R, [190, IX - 6], s > 0 ? [165, 195] : [-195, -165], [255, 271], rk);
    const coil = assembly("coil", AX.z, 280, 0.06);
    const R = 150, zc = 300, cx = 215, r = 14, trim = 8;
    for (let k = 0; k < 12; k++) {
      const a0 = ((-15 + 30 * k) * Math.PI) / 180;
      const a1 = ((-15 + 30 * (k + 1)) * Math.PI) / 180;
      const P0 = [cx, R * Math.sin(a0), zc - R * Math.cos(a0)];
      const P1 = [cx, R * Math.sin(a1), zc - R * Math.cos(a1)];
      const d = unit(sub(P1, P0));
      const len = Math.hypot(P1[1] - P0[1], P1[2] - P0[2]);
      round(`coil.${k}`, coil, frame(add(P0, mul(d, trim)), d, AX.x), 0, len - 2 * trim, r, { material: "rubber", tone: "hi" });
    }
  }

  // ---- cover with two bolts ----
  const coverLift = assembly("cover", AX.z, 340, 0);
  const cover = T.group("cover.slide", { parent: coverLift, slide: { direction: [1, 0, 0], travel: 600 } });
  groups["cover.slide"] = cover;
  const slab = bx("cover", cover, [-(IX - 2), IX - 2], [-(IY - 2), IY - 2], [H - COV, H], { material: "steel", tone: "hi", bevel: 1.2 });
  {
    let d = "";
    for (let x = -240; x <= 240; x += 16) d += `M${x} -250V250`;
    for (let y = -250; y <= 250; y += 16) d += `M-240 ${y}H240`;
    const svg =
      `<path class="iso-line" data-tone="faint" d="${d}"/>` +
      `<path class="iso-line" data-tone="lo" d="${rrect(-262, -412, 262, 412, 14)}"/>` +
      `<rect x="-168" y="-92" width="336" height="150" rx="10" style="fill:#d9d4c6"/>` +
      text(0, 8, "AT&amp;T", 96, { tone: "lo", weight: 700 }) +
      text(0, 42, "TELEPHONE", 26, { tone: "lo", weight: 700 }) +
      text(0, 150, "TIER 22", 30, { tone: "mid", weight: 700 }) +
      text(0, -330, "PULL SLOT", 14, { tone: "mid" }) +
      `<rect x="-60" y="-300" width="120" height="14" rx="6" style="fill:#4a4843"/>` +
      `<rect x="-60" y="286" width="120" height="14" rx="6" style="fill:#4a4843"/>`;
    plane(slab, [0, 0, H + 0.02], TOP.u, TOP.v, svg, AX.z, [0.02, 0.2]);
  }
  for (const [i, y] of [[1, 375], [2, -375]]) {
    round(`bolt.${i}.washer`, cover, frame([0, y, H], AX.z, AX.x), 0, 3, 20, { material: "chrome", tone: "mid" });
    const lift = assembly(`bolt.${i}.lift`, AX.z, 70, 0, cover);
    const hx = hinge(`bolt.${i}`, lift, [0, y, H], AX.z, [-720, 720]);
    const hex = Array.from({ length: 6 }, (_, j) => [12.7 * Math.cos((Math.PI / 3) * j), y + 12.7 * Math.sin((Math.PI / 3) * j)]);
    prismZ(`bolt.${i}.head`, hx, hex, H + 3, H + 13, { material: "chrome", tone: "hi", bevel: 0.5 });
  }

  anchors.body = [0, 0, 305];
  anchors.open = [300, 0, 330];
  anchors.cover = [0, 0, H];
  anchors.lettering = [0, 0, H];
  anchors.bolt = [0, 375, H + 8];
  anchors.closure = [duct.live, 0, duct.z];
  anchors.coil = [215, 0, 300];
  anchors.duct = [duct.live, OY + 60, duct.z];
  anchors.wall = [0, OY, 300];
  anchors.gravel = [0, 0, -50];
  for (let i = 0; i <= 6; i++) features.push({ "bolt.1": i * 120, "bolt.2": -i * 120 });
  for (let i = 0; i <= 8; i++) {
    const l = i / 8;
    features.push({ "bolt.1": 720, "bolt.2": -720, cover: 90 * Math.min(1, l * 2.5), "cover.slide": 600 * Math.max(0, (l - 0.35) / 0.65) });
  }
  return { parts, groups, explode, root, anchors, features, counts: { ducts: 4 } };
}
export function explodeValues(explode, apart, { stretch = 0.55 } = {}) {
  const out = {};
  for (const { name, travel, delay } of explode) {
    const t = Math.max(0, Math.min(1, (apart - delay * stretch) / (1 - stretch)));
    out[name] = travel * t * t * (3 - 2 * t);
  }
  return out;
}
