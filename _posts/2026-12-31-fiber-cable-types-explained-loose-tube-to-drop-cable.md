---
date: 2026-12-31 16:06:34 +0530
title: "Fiber Cable Types Explained, Loose Tube to Drop Cable"
excerpt: "A field guide to loose tube, ribbon, tight-buffered, armored and drop fiber cables, where each is used and why the construction matters."
categories:
  - "Fiber cable and splicing"
tags:
  - "fiber optic cable types"
  - "loose tube cable"
  - "ribbon fiber cable"
  - "armored fiber cable"
  - "fiber drop cable"
header:
  overlay_image: /assets/images/posts/031-fiber-cable-types-explained-loose-tube-t-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/031-fiber-cable-types-explained-loose-tube-t-photo.jpg
  og_image: /assets/images/posts/031-fiber-cable-types-explained-loose-tube-t-photo.jpg
queue_number: 31
---

If you open a handhole on a new project, you will often see three or four different cables. One is thick, black and stiff. Another is thin and flat with a small steel wire. In the cabinet, there is a yellow cord that bends easily. All of them carry glass fiber, but each one is made for a different job.

In my experience, choosing the wrong cable type causes more rework than choosing the wrong fiber count. In this post I will explain the main cable types.

{% capture steps %}
1. Loose tube: fibers lie free inside small tubes.
2. Ribbon: 12 fibers are joined flat, side by side.
3. Tight-buffered: a thick coat on every fiber.
4. Armoured: a steel layer under the outer jacket.
5. Drop cable: the last part, up to the house.
6. One route often uses several types.
7. For outdoor routes, use loose tube. Against rats or rock, use armoured. For many fibers, use ribbon. Indoors, use tight-buffered. For the last part to the house, use drop cable.
{% endcapture %}
{% include explainer.html name="fiber-cable-types" title="Fiber cable types" caption="Loose tube, ribbon, tight-buffered, armoured and drop cable, seen from the cut end. 35 seconds, with calm music." text=steps %}

## Loose tube cable

Loose tube cable is the main cable for OSP (outside plant), the network that runs outdoors between cabinets, poles and homes.

- The fibers sit loosely inside small plastic tubes, usually 12 fibers per tube.
- The tubes are filled with gel or dry water-blocking yarn.
- The tubes are wound around a central strength member.

Because the fibers are loose, the cable can expand and shrink with temperature without putting stress on the glass. That is why loose tube is the normal choice for duct, direct burial and aerial routes in the US, Australia and India.

## Ribbon cable

In ribbon cable, 12 fibers are joined side by side into a flat strip. Many ribbons are stacked inside a tube or central core.

- **Advantage:** high density. A ribbon cable can carry hundreds or thousands of fibers in a jacket not much bigger than a normal loose tube cable.
- **Faster splicing:** 12 fibers at a time with a mass fusion splicer.
- **Disadvantage:** taking out single fibers is harder.

So ribbon cable is mostly used in backbone and feeder sections, not in distribution to homes.

## Tight-buffered cable

Tight-buffered cable is for indoor use. Each fiber has a plastic coating put directly on the glass, making it about 900 microns thick.

- The fiber is strong enough to fix a connector directly, without splicing.
- It is flexible enough to route through trays and risers.

It has no water blocking, so use it only indoors, in data centres and in patch cords. In the US, jackets have plenum and riser fire ratings. Australia and India have their own building wiring rules, so check the local code.

## Armoured cable and drop cable

**Armoured cable:** armour is an extra layer, not a separate fiber type. A corrugated steel tape is under the outer jacket to protect against rats and crushing. For direct burial and rocky ground, I find armoured loose tube is the sensible choice. The cost: more weight, a bigger bend radius, and the metal must be bonded and earthed.

**Drop cable:** this is the last link to a home or business.

- It has 1 to 12 fibers.
- It is small enough to clip on a wall or hang on a span.
- It comes in flat, round and figure-8 self-supporting types.

Most modern drop cables use bend-insensitive fiber, so a tight corner at the house does not cause loss.

| Cable type | Where used | Main feature |
|---|---|---|
| Loose tube | Duct, buried and aerial OSP | Fibers loose in gel or dry tubes |
| Ribbon | High-count backbone and feeder | 12 fibers joined flat, mass splicing |
| Tight-buffered | Indoor, risers, patch cords | 900 micron coating, direct connector |
| Armoured | Direct burial, rat-prone areas | Steel tape under the jacket |
| Drop | Pole or pedestal to the house | Small, flexible, often self-supporting |

## Summary

Most networks use several of these cable types on one route. The points where one type changes to another are where closures and terminals are placed. Once you can recognise each type by looking at it, construction drawings become much easier to read.
