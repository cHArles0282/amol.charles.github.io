---
date: 2026-12-12 00:50:18 +0530
title: "How Strand and Lashing Support Aerial Fiber Cable"
excerpt: "Messenger strand, lashing wire and the pole hardware that hold lashed fiber cable in the air, explained step by step for new aerial designers."
categories:
  - "Aerial construction and poles"
tags:
  - "messenger strand"
  - "cable lashing"
  - "lashed fiber cable"
  - "aerial fiber construction"
  - "lashing wire"
header:
  overlay_image: /assets/images/posts/012-how-strand-and-lashing-support-aerial-fi-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/012-how-strand-and-lashing-support-aerial-fi-photo.jpg
  og_image: /assets/images/posts/012-how-strand-and-lashing-support-aerial-fi-photo.jpg
queue_number: 12
---

In the US, most aerial telecom cables hang from a steel wire called the messenger strand. The fiber cable is tied to this strand with a thin wire wound in a spiral. This is called lashing. In this post I will explain how strand and lashing work.

On site, a lineman pulls a lashing machine along the strand with a rope. The machine wraps a thin stainless steel wire around the new cable and the strand. After the machine passes, the loose cable is tightly fixed to the steel strand above it.

{% capture steps %}
1. Fiber cable alone is not strong enough to hang between poles.
2. So a steel wire carries the load: the messenger strand.
3. The fiber cable is placed just below the strand.
4. A lashing machine wraps a thin steel wire around both.
5. Closer view: strand, cable and lashing wire.
6. Later, one more cable is lashed to the same strand: overlashing.
7. The strand is metal, so it must be bonded and earthed.
8. The strand carries the load. The lashing wire ties the cable to it. Overlashing adds a cable without new strand.
{% endcapture %}
{% include explainer.html name="strand-and-lashing" title="Strand and lashing" caption="How a steel strand and a thin wire hold the fiber cable. 41 seconds, with calm music." text=steps %}

## The messenger strand carries the load

A fiber cable alone is not very strong in tension. So the messenger strand (or just "strand") carries the load.

- It is a galvanised steel wire rope.
- Normally it has 7 wires twisted together.
- It is tensioned between poles to a designed sag.

Strand is specified by its breaking strength. In the US, common telecom sizes are **6.6M** and **10M**. Here "M" means thousand pounds.

At each pole, the strand sits in a three-bolt clamp fixed with a bolt through the pole. At the end of the line or at a corner, the strand is dead-ended. A down guy (stay wire) takes the extra pull down to an anchor in the ground.

Because the strand is metal, it must be bonded and earthed. In the US, the NESC (National Electrical Safety Code) says where the telecom strand must be bonded to the power neutral and earthed.

<figure>
  <img src="{{ "/assets/images/posts/012-how-strand-and-lashing-support-aerial-fi-diagram.jpg" | relative_url }}" alt="Diagram: How Strand and Lashing Support Aerial Fiber Cable">
  <figcaption>How Strand and Lashing Support Aerial Fiber Cable</figcaption>
</figure>

## How lashing works

Lashing wire is a thin stainless steel wire. The lashing machine moves on the strand, with the fiber cable held below it. A rotating head wraps the wire around both the cable and the strand.

- **Single lashing:** one wire.
- **Double lashing:** two wires going in opposite directions. Used for heavy cables, or when the bundle already has many cables.

At each pole, the lashing wire is cut and fixed with a lashing wire clamp on both sides.

**Overlashing** is a big reason this method is still popular. When a new fiber cable is added to a route that already has a lashed copper or coaxial cable, the team lashes the new cable on top of the existing bundle. No new strand, no new pole hardware, and often an easier permit.

## Steps for one lashed span

1. Fix the pole hardware and place the strand in the clamps.
2. Tension the strand to the designed sag and dead-end it.
3. Bond and earth the strand where the design says.
4. Pull the fiber cable along the strand.
5. Lash the cable with the machine.
6. Fix the lashing wire clamps and dress the cable neatly at each pole.
7. Check sag, clearances and hardware before the splicing team comes.

## Practice in other countries

In my experience, strand and lashing is the normal method for telecom in the US, because the joint-use rules and the existing strand make it practical.

In India, self-supporting cables are much more common. For example, figure-8 cable has its own steel messenger wire moulded into the same jacket. It goes up quickly with fewer parts. In Australia, both methods are used, depending on the pole owner's rules.

## Summary

The strand and lashing system is simple, easy to repair and easy to expand. If you understand it, you can read an existing pole line and plan a new attachment that fits.
