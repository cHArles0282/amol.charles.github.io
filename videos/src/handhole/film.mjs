export const FILM = {
  fig: "Fig 1",
  title: "Telecom handhole",
  radius: 700,
  label:
    "A US telecom handhole, the flush-mounted underground cable access box with a lettered Tier 22 lid, turning, seen close on the lid lettering, the two lid bolts turning out, the lid lifting off to show the splice closure and the slack fibre loop, then taken apart into its pad, walls, ducts, cable and gravel base and put back together.",
  bounds: [
    [-430, 880],
    [-610, 610],
    [-100, 610],
  ],
};

export const FIGURE = {
  title: "Telecom handhole · anatomy",
  start: { yaw: -32, pitch: 28 },
  label:
    "A 24 by 36 by 24 inch polymer concrete telecom handhole, built from {parts} solid parts: a gravel base, four walls with cover ledges, a surface pad, a Tier 22 lid with two hex bolts and pull slots, a duct bank with live and capped spare ducts, a splice closure on a wall bracket with cable to both ducts, and a cable rack holding a slack fibre loop. Apart, it opens into {assemblies} assemblies.",
  keys: [
    { mark: "raised", label: "Box: walls, ledges, lid, bolts, surface pad" },
    { mark: "lit", label: "Cable path: ducts, cable, splice closure, slack loop" },
    { mark: "edge", label: "Support: gravel base, wall bracket, cable rack" },
  ],
  caption:
    "{parts} convex parts, re-projected and re-shaded every frame. The handhole is an open-bottom box set in a gravel bed with its lid flush to the ground: the bolts turn out, the lid lifts, and the closure, the slack loop and the duct stubs sit in plain view.",
};

export const FEATURE_DEFAULTS = { bolt: 0, lid: 0 };

export const FEATURE_KEYS = [
  { key: "b", channel: "bolt", name: "bolts", unit: "°", step: 120, ease: 0.3, verb: "turns the lid bolts out" },
  { key: "l", channel: "lid", name: "lid", unit: "", values: [0, 1], ease: 0.4, verb: "lifts the lid" },
];

export function featureValues(s, values) {
  return {
    ...values,
    "bolt.1": s.bolt,
    "bolt.2": -s.bolt,
    cover: (values.cover ?? 0) + 90 * Math.min(1, s.lid * 2.5),
    "cover.slide": 600 * Math.max(0, (s.lid - 0.35) / 0.65),
  };
}

export function featureTravel(a, b) {
  return Math.max((Math.abs(b.bolt - a.bolt) * Math.PI * 12.7) / 180, Math.abs(b.lid - a.lid) * 600);
}
