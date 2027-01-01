---
date: 2027-01-01 16:24:35 +0530
title: "Single-Mode vs Multimode Fiber, Core Size and Distance"
excerpt: "How single-mode and multimode fiber differ in core size, light source, reach and cost, and why outside plant networks use single-mode almost everywhere."
categories:
  - "Fiber cable and splicing"
tags:
  - "single-mode fiber"
  - "multimode fiber"
  - "OM3 OM4"
  - "fiber core size"
  - "fiber optic distance"
header:
  overlay_image: /assets/images/posts/032-single-mode-vs-multimode-fiber-core-size-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/032-single-mode-vs-multimode-fiber-core-size-photo.jpg
  og_image: /assets/images/posts/032-single-mode-vs-multimode-fiber-core-size-photo.jpg
queue_number: 32
---

In a data centre, you will see patch cords of different colours: yellow, orange or aqua. The colour is not decoration. It tells you if the fiber inside is single-mode or multimode. This decides how far the light can travel and which equipment can connect to it. In this post I will explain the difference.

On projects I have worked on, confusion between the two usually happens at the building entry. An outdoor single-mode cable meets an indoor multimode system, and then someone finds out the transceivers do not match.

{% capture steps %}
1. Both fibers have the same outside size: 125 microns.
2. The difference is the core. Light travels inside it.
3. Single-mode: light has only one path, straight in the middle.
4. Multimode: light takes many paths at the same time.
5. They arrive at different times, so the signal spreads.
6. So single-mode goes far, for tens of kilometres, at 1310 and 1550 nm. It has a yellow jacket and is used outdoors and for FTTH. Multimode is for short links up to about 400 m, at 850 nm. It has an aqua or orange jacket and is used in data centres.
7. Never join the two types. Most of the light is lost.
8. Going outside? Use single-mode. For a short link in one room, multimode is possible. Check the equipment and label both ends.
{% endcapture %}
{% include explainer.html name="single-mode-vs-multimode-fiber" title="Single-mode and multimode fiber" caption="Two cores, two ways for the light to travel, and where each fiber is used. 41 seconds, with calm music." text=steps %}

## The core is the difference

Every optical fiber has a glass core with glass cladding around it. Almost all telecom fiber has a cladding of 125 microns. What changes is the core.

- **Single-mode fiber:** core of about 9 microns. It is so narrow that light travels in only one path (one mode), straight down the middle.
- **Multimode fiber:** much bigger core, 50 or 62.5 microns. Light enters at many angles and travels in many paths at the same time.

These many paths reach the end at slightly different times. So the light pulse spreads out. This is called **modal dispersion**. It limits how far and how fast multimode can carry a signal.

<figure>
  <img src="{{ "/assets/images/posts/032-single-mode-vs-multimode-fiber-core-size-diagram.jpg" | relative_url }}" alt="Diagram: Single-Mode vs Multimode Fiber, Core Size and Distance">
  <figcaption>Single-Mode vs Multimode Fiber, Core Size and Distance</figcaption>
</figure>

## Distance and wavelength

**Single-mode** is used with laser light at 1310 nm and 1550 nm. These are the two low-loss windows of glass. There is no modal dispersion, so it can carry signals for tens of kilometres without amplifiers. That is why every OSP network I have worked on, in the US, Australia or India, uses single-mode fiber.

**Multimode** is used at 850 nm with cheaper light sources like LED or VCSEL (a type of small laser). It comes in grades:

- **OM1 and OM2:** older 62.5 and 50 micron types.
- **OM3 and OM4:** 50 micron fiber made for lasers. They support 10 Gb/s up to about 300 m (OM3) and 400 m (OM4).
- **OM5:** adds support for short-wavelength multiplexing.

| | Single-mode (OS2) | Multimode (OM3/OM4) |
|---|---|---|
| Core size | About 9 microns | 50 microns |
| Wavelength | 1310 and 1550 nm | 850 nm |
| Distance | Tens of kilometres | Hundreds of metres |
| Jacket colour | Yellow | Aqua (OM1/OM2 orange) |
| Common use | OSP, FTTH, long distance | Data centres, inside buildings |

## Where each one is used

**Single-mode is used outdoors.** FTTH, mobile tower backhaul, metro rings and undersea cables all use it. The distances are long, and the fiber itself is cheap. The cost is in the transceivers, because they need precise lasers to send light into a 9 micron core.

**Multimode is used for short links inside buildings and data halls.** Its wide core accepts cheaper optics and slightly dirty connectors. So a rack-to-rack link of a few tens of metres is cheaper overall.

But the trend is moving towards single-mode even indoors. With 100 Gb/s and faster optics, the price difference is smaller, and operators prefer to use only one fiber type.

## Mistakes to avoid

Never connect a single-mode transmitter to multimode fiber and expect it to work reliably. And never do the opposite.

- A single-mode laser into a 50 micron core causes differential mode delay.
- A multimode source into a 9 micron core loses most of its light at the first connector.

Keep the colours consistent and label both ends.

## Summary

The simple rule I give new designers: if it goes outside, use single-mode. If it stays in one room and is under a few hundred metres, multimode is an option, but check the equipment first.
