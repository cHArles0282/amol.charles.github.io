---
date: 2026-12-11 02:47:24 +0530
title: "Utility Pole Basics Every Fiber Designer Should Know"
excerpt: "Pole classes, heights, materials and ownership explained for new OSP and FTTx designers, with notes on US, Indian and Australian practice."
categories:
  - "Aerial construction and poles"
tags:
  - "utility pole classes"
  - "wood pole height"
  - "pole ownership"
  - "aerial fiber design"
  - "outside plant basics"
header:
  overlay_image: /assets/images/posts/011-utility-pole-basics-every-fiber-designer-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/011-utility-pole-basics-every-fiber-designer-photo.jpg
  og_image: /assets/images/posts/011-utility-pole-basics-every-fiber-designer-photo.jpg
queue_number: 11
---

Before designing aerial fiber, we must understand the pole. On a normal street pole in the US, power lines are at the top on a crossarm, a transformer hangs below, and lower down there is a bundle of black cables on a steel wire. One of those cables is probably fiber.

Before I design even one span of aerial fiber, I want to know four things about the pole: its class, its height, its material and its owner. In this post I will explain each one.

{% capture steps %}
1. Before you hang fiber, know 4 things about the pole.
2. Class: a lower number is a thicker, stronger pole.
3. Height: part of the pole is inside the ground.
4. Setting depth = 10% of the length + 2 feet.
5. Material: it changes from country to country.
6. Owner: gives the permission and takes yearly rent.
7. Write four facts in your survey notes: class, height, material and owner. They decide what the pole can carry.
{% endcapture %}
{% include explainer.html name="utility-pole-basics" title="Utility pole basics" caption="Four things to know about a pole before you hang fiber on it. 36 seconds, with calm music." text=steps %}

## Pole class

In the US, wood poles follow the ANSI O5.1 standard. Every pole has a length and a class.

The class is a strength rating. It is based on the minimum circumference (girth) at the top of the pole and near the ground line. **Lower class number = thicker and stronger pole.** Most distribution poles I see on telecom work are Class 4 or Class 5.

| Class | Minimum top circumference | Common use |
|---|---|---|
| 1 | 27 in | Heavy junction or crossing poles |
| 2 | 25 in | Heavy distribution, corners |
| 3 | 23 in | Distribution with transformers |
| 4 | 21 in | Normal distribution pole |
| 5 | 19 in | Light distribution, telecom-only lines |

<figure>
  <img src="{{ "/assets/images/posts/011-utility-pole-basics-every-fiber-designer-diagram.jpg" | relative_url }}" alt="Diagram: Utility Pole Basics Every Fiber Designer Should Know">
  <figcaption>Utility Pole Basics Every Fiber Designer Should Know</figcaption>
</figure>

## Height and setting depth

Distribution poles are normally 35, 40 or 45 feet long. But not all of this length is above the ground.

A common rule for setting depth:

**Setting depth = 10% of pole length + 2 feet**

So a 40-foot pole has about 6 feet in the ground and 34 feet above the ground. If you forget this, your clearance calculations will be wrong.

## Pole materials in different countries

**North America:** mostly wood. Common types are southern yellow pine, Douglas fir and western red cedar. The wood is pressure-treated with chemicals like CCA (chromated copper arsenate) so it does not rot quickly. Steel, concrete and fiberglass poles are used where wood is not practical or where fire risk is high.

**India:** most distribution poles are PCC (pre-stressed cement concrete) or steel tubular poles. Wood poles are rare.

**Australia:** hardwood timber was used earlier. Now steel and concrete are common, partly because of termites and bushfires.

## Who owns the pole

The owner decides who gives you permission and who you pay rent to.

In the US, a pole normally belongs to the electricity company or the old telephone company. Sometimes both own poles together on one line. The owner:

- Makes the attachment rules.
- Handles the application process.
- Charges yearly rent for each pole.

A small metal tag at eye level normally shows the owner name and pole number.

In India, poles are mostly owned by state electricity distribution companies or municipal bodies. Telecom operators attach their cables under right-of-way (RoW) permissions. In Australia, electricity distribution companies own most poles.

## Summary

A pole is a structure. It is not just a place to hang cable. The class, height, material and owner each change what you are allowed to do and how much load the pole can carry safely. Write these four facts in your survey notes early, and the rest of the aerial design becomes much easier.
