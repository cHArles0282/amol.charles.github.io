---
title: "Mass Fusion Splicing, Joining 12 Fibers at Once"
excerpt: "How ribbon or mass fusion splicing joins twelve fibers in a single arc, why high-count cables depend on it, and what can go wrong."
categories:
  - "Fiber cable and splicing"
tags:
  - "mass fusion splicing"
  - "ribbon splicing"
  - "ribbon fiber"
  - "high fiber count cable"
  - "ribbon splicer"
header:
  image: /assets/images/posts/038-mass-fusion-splicing-joining-12-fibers-a-card.png
  teaser: /assets/images/posts/038-mass-fusion-splicing-joining-12-fibers-a-card.png
  og_image: /assets/images/posts/038-mass-fusion-splicing-joining-12-fibers-a-card.png
queue_number: 38
---

Think of a cable with 864 fibers coming into a central office, and a team with one week to splice it. One fiber at a time, that is 864 strips, cleaves and splices before testing even starts. Now think of doing the same job 12 fibers at a time. That is mass fusion splicing, and it is the reason ribbon cable exists.

On high-count routes I have worked on, the splicing method is decided at the design stage, because the cable, closures and test plan all depend on it. In this post I will explain how mass fusion splicing works and its pros and cons.

{% capture steps %}
1. A ribbon is 12 fibers, side by side in one flat strip.
2. Example: a cable with 864 fibers needs 864 splices one by one, but only 72 with ribbon.
3. Strip: a heated tool slides the coating off.
4. Clean with alcohol, and keep the fibers in a row.
5. Cleave: cut all 12 fibers in one action.
6. Fuse: one wide arc joins all 12 pairs together. They are aligned by the outer glass, not one by one.
7. Protect: one wide sleeve covers the joint.
8. But one bad fiber spoils the set. You must do all 12 again.
9. It is best for high fiber counts with few branches: central office entry, city backbone rings, big feeder routes and data centre links. It is not for small areas with many branches.
10. 12 fibers in one splice saves a lot of time. Do not twist the ribbon, because the coating can crack. Plan cable, closure and tester together.
{% endcapture %}
{% include explainer.html name="mass-fusion-splicing" title="Mass fusion splicing" caption="How 12 fibers of a ribbon are joined in one go. 53 seconds, with calm music." text=steps %}

## What a ribbon is

A ribbon is a group of 12 fibers joined side by side into a flat strip with a thin coating.

- Each fiber is still 250 microns in diameter.
- The fibers follow the standard colour order from one edge to the other.
- The ribbon has a printed number or stripe.

Ribbons are stacked in a central tube or in separate tubes. This is how a cable can carry 1,728 or 3,456 fibers and still fit in a normal duct.

Newer **rollable ribbon** joins the fibers only at some points. So it rolls into a round bundle inside the cable and becomes flat again at the splice.

## How a mass fusion splice is made

The steps are the same as single-fiber splicing, but the tools handle all 12 fibers together:

1. **Strip.** A thermal stripper heats the ribbon coating so it slides off. You get 12 bare fibers in a neat row.
2. **Clean.** Wipe the bare fibers with alcohol, keeping the row together.
3. **Cleave.** A ribbon cleaver cuts all 12 fibers in one action. This step decides most of the splice quality.
4. **Fuse.** Place both ribbons in the splicer. The fixture aligns the fibers by their outer cladding. One wide arc joins all 12 pairs.
5. **Protect.** A wide heat-shrink sleeve with a support rod covers the joint. Then it is placed in a ribbon splice tray.

## Pros and cons

**It is fast, but not adjusted for each fiber.** A single-fiber splicer aligns each core with cameras. A ribbon splicer aligns all 12 fibers by their cladding together. So any small core offset cannot be corrected. The average loss per fiber is a little higher than a good single-fiber splice, but still small on modern fiber.

**One bad fiber spoils the whole set.** If one cleave is bad or one fiber is chipped, the splicer will show high loss on that fiber. Then you must redo all 12. This is still faster than 12 separate splices, but frustrating when 11 were fine.

**Ribbon needs careful handling.** If you twist it too much, the coating cracks.

**Mixing ribbon and loose tube** at one closure means extra steps. You must ribbonise single fibers with a small tool, or split a ribbon into single fibers.

## Where it is used

Mass fusion is best where fiber counts are high and there is little branching:

- Central office entry cables.
- Metro backbone rings.
- Data centre links.
- Big feeder routes.

In the US, it has been common in dense city feeders for many years. In India and Australia, it is used mostly on long-distance and inter-exchange routes. Loose tube is still the main cable in the access network.

## Summary

Splicing 12 fibers at a time changes the cost of a high-count project. But it works only if the whole chain, from cable to closure to tester, is planned for it.
