---
title: "Common Fiber Faults and How Technicians Locate Them"
excerpt: "Breaks, macrobends, bad splices and dirty connectors, what each looks like on an OTDR, how fiber distance is matched to the street, and the tools used."
categories:
  - "Testing and quality"
tags:
  - "fiber fault location"
  - "fiber break"
  - "OTDR fault finding"
  - "visual fault locator"
  - "fiber identifier"
header:
  overlay_image: /assets/images/posts/049-common-fiber-faults-and-how-technicians--photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/049-common-fiber-faults-and-how-technicians--photo.jpg
  og_image: /assets/images/posts/049-common-fiber-faults-and-how-technicians--photo.jpg
queue_number: 49
---

In this post I will explain the common fiber faults, how each one looks on an OTDR, and the tools technicians use to find them.

Some faults are easy to find. If an excavator has cut the duct, everyone can see it. But most faults are hidden inside a closure, under a cable tie, or in a patch panel. The only clue is a number on the instrument screen. It helps to think of fault finding as a short list of suspects, and each suspect has its own signature.

{% capture steps %}
1. A break: a big spike, and then only noise.
2. A bend: a step that is bigger at 1550 nm.
3. A bad splice: the same step at both wavelengths.
4. A dirty connector: a spike with a high loss.
5. The OTDR shows the distance along the fiber.
6. The coils are extra length. Do not dig at the OTDR distance, because you can be wrong by tens of metres.
7. So measure from the nearest closure that you know.
8. And check the metre marks printed on the cable.
9. Three more tools help you at site. A red laser (VFL, visual fault locator) makes a near break glow red. A fiber identifier shows if the fiber is in use. A power meter shows if there is enough light at the house.
10. Digging causes the most costly faults. Warning tape, marker posts and good records help to prevent it.
11. A bend has more loss at 1550 nm, and a splice has the same loss. Measure from the nearest closure, not from the office. Confirm the fiber before you cut it.
{% endcapture %}
{% include explainer.html name="common-fiber-faults" title="How to find fiber faults" caption="What each fault looks like on the OTDR, and how to find the place on the road. 56 seconds, with calm music." text=steps %}

## Common faults and their signatures

| Fault | How it looks on the OTDR | Usual cause |
| --- | --- | --- |
| Complete break | Big reflection, then only noise | Excavation, vehicle hit, rodents |
| Macrobend | Loss without reflection, much bigger at 1550 nm | Cable tie, pinched door, tight coil |
| Bad fusion splice | Loss without reflection, same at both wavelengths | Bad cleave, dirt, misalignment |
| Cracked fiber or air gap | Reflection where a splice should be | Rough handling, stress in closure |
| Dirty or damaged connector | Reflection with high loss at a connector | Dirt, APC mated to UPC |

Remember this simple wavelength rule:

1. Loss bigger at the longer wavelength = **bend**.
2. Loss same at both wavelengths = **splice**.
3. Reflection where there should be none = **crack or air gap**, or a flat UPC connector mated with an angled APC connector.


<figure>
  <img src="{{ "/assets/images/posts/049-common-fiber-faults-and-how-technicians--diagram.jpg" | relative_url }}" alt="Diagram: Common Fiber Faults and How Technicians Locate Them">
  <figcaption>Common Fiber Faults and How Technicians Locate Them</figcaption>
</figure>

## Converting OTDR distance to a real location

The OTDR gives the distance **along the fiber**. On the street, we measure distance **along the cable**. These are not the same:

- In a loose-tube cable, the fiber is a little longer than the cable.
- The route has slack coils that may not be shown on the map.

On a long route, the difference can be **tens of metres**. That is enough to dig in the wrong place.

How to find the real location:

1. Find the nearest known event on the trace, like a closure, and match it to the real splice point.
2. Measure the distance to the fault from that closure.
3. Use the **sheath meter markings** printed on the cable to confirm the spot on site.

Good as-built drawings with slack lengths make this fast. Poor records make it a guess.

## Other tools

| Tool | What it does |
| --- | --- |
| VFL (visual fault locator) | A bright red laser. A nearby break or tight bend glows red through the coating, inside a closure or patch panel |
| Fiber identifier | Clamps on the fiber and detects live traffic through a small bend. Confirms the right fiber before anyone cuts it |
| Power meter | At the customer end, tells you simply if there is enough light or not |

Knowing **which fiber** is as important as knowing the distance. Most cables follow the **TIA-598** colour code: blue, orange, green, brown, slate, white, red, black, yellow, violet, rose, aqua. Some cables use a different code, so check the datasheet first.

## Preventing the biggest fault

Excavation damage is the most costly fault.

- In the US, calling **811** before digging is required, and all utilities come to mark their lines.
- Australia has a similar service (Before You Dig Australia).
- India has the government's **Call Before u Dig (CBuD)** app, started in 2023. You enter the digging plan, and the cable owners get a message. Dig-ins are still common, so warning tape, marker posts and good route records are very important.

## Summary

- Each fault type has its own OTDR signature.
- Bend = more loss at 1550 nm. Splice = same loss at both wavelengths. Unexpected reflection = crack, air gap or APC/UPC mix.
- OTDR distance is along the fiber, not the cable. Measure from the nearest known closure and confirm with sheath markings.
- VFL, fiber identifier and power meter help confirm the fault on site.
- Prevent dig-ins with locating services, warning tape and good records.
