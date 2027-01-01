---
title: "Fiber Bend Radius, Macrobends and Bend-Insensitive Fiber"
excerpt: "How tight bends make fiber leak light, minimum bend radius rules, where bends happen on real jobs, and what bend-insensitive G.657 fiber does not fix."
categories:
  - "Testing and quality"
tags:
  - "fiber bend radius"
  - "macrobend loss"
  - "bend-insensitive fiber"
  - "G.657"
  - "fiber faults"
header:
  image: /assets/images/posts/046-fiber-bend-radius-macrobends-and-bend-in-card.png
  teaser: /assets/images/posts/046-fiber-bend-radius-macrobends-and-bend-in-card.png
  og_image: /assets/images/posts/046-fiber-bend-radius-macrobends-and-bend-in-card.png
queue_number: 46
---

In this post I will explain bend radius, macrobends and microbends, and what bend-insensitive fiber can and cannot do.

On site you often see drop cables tied so tightly to a bracket that they turn a sharp corner. Inside cabinets you see patch cords trapped under a door hinge, or extra fiber coiled into a very small loop. These bends usually do not break the fiber. But they lose light, and sometimes enough to take a customer offline. The problem usually shows first at the longer wavelength.

{% capture steps %}
1. In a straight fiber, light stays inside the core, because it reflects at the edge of the core.
2. In a tight bend, some light leaks out. The fiber is not broken, but the signal gets weak.
3. Cable limit: measure the radius, not the full width. A cable 12 mm wide needs a radius of 120 mm after installation, and 240 mm while pulling.
4. The fiber inside has its own limit, by its type: G.652.D 30 mm, G.657.A1 10 mm, G.657.A2 7.5 mm and G.657.B3 5 mm.
5. Check these four places first: a tight cable tie, a cabinet door, a very small coil, and the edge of a duct.
6. How to find a bend: test at two wavelengths. With a bend, the loss grows at 1550 nm. With a splice, the loss is the same.
7. Bend-insensitive fiber protects the light, not the cable. Under a tight staple, it can still crack after some years.
8. Installed cable needs 10 times the cable diameter, and 20 times while pulling. More loss at 1550 nm means a bend. Most bends are in the last few metres.
{% endcapture %}
{% include explainer.html name="fiber-bend-radius" title="Fiber bend radius" caption="Why tight bends lose light, the limits, and where to look for bends. 46 seconds, with calm music." text=steps %}

## Why a bend loses light

Light stays inside the fiber because it hits the core and cladding boundary at a shallow angle and reflects back into the core. When the fiber is bent, some light on the outside of the curve hits the boundary at a steep angle. It is not reflected. It leaks into the cladding and is lost.

There are two types of bends:

| Type | What it is | Example |
| --- | --- | --- |
| Macrobend | A bend you can see | Cable wrapped tightly around a bracket |
| Microbend | Very small distortions along the fiber | Pressure on the cable, uneven stress |

Both lose more light at **longer wavelengths**. So on an OTDR (optical time domain reflectometer), a bend shows:

- small loss at 1310 nm
- bigger loss at 1550 nm
- even bigger loss at 1625 nm

A simple rule for fault finding:

> **Loss that increases with wavelength = bend. Loss that is the same at all wavelengths = splice.**

## Minimum bend radius

There are two different limits. People often mix them up.

**1. Cable limit (mechanical)**

This depends on how the cable is made. A common rule for outdoor cable:

| Condition | Minimum bend radius |
| --- | --- |
| No tension (after installation) | 10 × cable outer diameter |
| During pulling, under tension | 20 × cable outer diameter |

**Example:** a cable with 12 mm outer diameter needs at least 120 mm radius after installation and 240 mm radius while pulling. Always check the cable datasheet, because some cables need more.

**2. Fiber limit (optical)**

This depends on the fiber type as per ITU-T:

| Fiber type | Minimum bend radius | Typical use |
| --- | --- | --- |
| G.652.D standard single-mode | 30 mm | Feeder and distribution cables |
| G.657.A1 | 10 mm | General access and drops |
| G.657.A2 | 7.5 mm | Drops, cabinets, inside buildings |
| G.657.B3 | 5 mm | Very tight indoor routes, apartments |

## Where bends happen on site

Check these places first:

1. **Slack storage.** Coils too small for the handhole, or a figure-eight pulled tight inside a pedestal.
2. **Closures.** Fibers routed on the tray with no spare length.
3. **Cabinet doors** that pinch patch cords.
4. **Cable ties and wall staples** pulled too tight.
5. **Duct ends**, where the cable turns over a sharp edge.
6. **Apartment buildings (MDU)**, where fiber is pulled through old conduit with sharp 90 degree boxes.

## What bend-insensitive fiber does not fix

G.657 fiber can take much tighter bends than G.652 before it loses light. It is now the normal choice for drops and indoor cables in India, the US and Australia.

But remember:

- It protects the **light**, not the **cable**. A drop crushed under a staple can still fail.
- A tight bend that loses no light today can still **crack the glass** after years of stress.

So bend-insensitive fiber is an extra safety margin. It is not permission to ignore the cable bend radius.

## Summary

- A bend makes light leak out of the core into the cladding.
- Macrobends can be seen. Microbends come from small pressure points.
- Bend loss is bigger at longer wavelengths. Test at 1310 and 1550 nm to find bends.
- Cable bend radius: about 10 × diameter at rest and 20 × diameter while pulling.
- G.657 fiber tolerates tight bends, but you must still follow the cable bend radius.
- Most bend faults are made by hand in the last few metres of the route.
