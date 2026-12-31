---
date: 2026-12-30 16:03:56 +0530
title: "As-Built Documentation for Fiber: Record What Was Actually Built"
excerpt: "As-builts record where fiber really went, not where the design said. What to capture, why it matters for locates and repairs, and how to make it happen."
categories:
  - "Construction methods"
tags:
  - "as-built documentation"
  - "fiber as-builts"
  - "redline drawings"
  - "GIS fiber records"
  - "OTDR test records"
header:
  overlay_image: /assets/images/posts/030-as-built-documentation-for-fiber-record--photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/030-as-built-documentation-for-fiber-record--photo.jpg
  og_image: /assets/images/posts/030-as-built-documentation-for-fiber-record--photo.jpg
queue_number: 30
---

An as-built is the record of what was actually built, not what was designed. These two are often different. For example, the drawing shows a handhole at the corner, but the team moved it a few metres down the side street to avoid a tree root, and nobody wrote it down. Two years later, a repair technician spends a long time searching for it. In this post I will explain what an as-built contains and how to collect it properly.

{% capture steps %}
1. The design shows a handhole at the corner (view from above).
2. At site there is a tree root, so the team moves it.
3. Nobody writes it down. Two years later, nobody can find it.
4. An as-built shows what was really built, not the plan.
5. Record it at site, on the same day: a photo with a measuring tape, the GPS position, the distance from a fixed point, and the splice sheet.
6. Many people need this record later: to mark the cable, find a fault, find a free duct or close the project.
7. A network is only as good as its records. Write every change, even a small one. Do it today, not at the end of the project.
{% endcapture %}
{% include explainer.html name="as-built-documentation-for-fiber" title="As-built documentation" caption="What happens when nobody writes down a change on site. 39 seconds, with calm music." text=steps %}

## What an as-built is

On a fiber project, the as-built is not one drawing. It is a set of records that lets someone who was not on site find and work on the network.

Most operators now keep the route record in a GIS (geographic information system). The older method is redlines, which are design drawings marked up by hand to show every change.

| Record | What it shows | Who uses it later |
|---|---|---|
| Route redlines or GIS update | Actual path, distance from kerb, depth at crossings | Locating teams, future designers |
| Structure records | Handhole, pedestal and pole locations, coordinates, photos | Repair teams |
| Duct records | Which duct has which cable, which ducts are spare | Future projects |
| Splice records | Fiber-to-fiber connections at every closure and splitter | Service activation, fault finding |
| Test results | OTDR traces and loss readings | Acceptance, comparing faults |

## Why it is important

1. **Locating.** In the US, when someone calls 811 before digging, the operator must mark its underground cables. If the record is wrong, the mark is wrong, and the next excavator cuts the cable.
2. **Repair.** The OTDR shows the fault distance. This is useful only if you know where that distance is on the street.
3. **Future growth.** Every new design starts from the existing record. If it says a duct is spare and it is not, the new design fails on day one.
4. **Payment.** On most projects, the as-built package is needed for final acceptance. In my experience, it is the most common reason for delay in project closure.

## What gets missed

The changes that matter are small and easy to forget:

- A bore that went deeper than planned.
- A closure placed in the next handhole, not the one in the design.
- A splitter port changed during activation.
- A slack loop kept in an unexpected place.

None of these look important on the day. All of them cost hours later.

Practice is different by country. In India, as-builts on many access networks are still on paper or scanned sheets, and fiber records and route records are often kept separately. Australian and US operators now often ask for a GIS update and digital splice records before paying the contractor.

## How to collect it properly

Collect it at site, on the same day, by the person who did the work:

- A photo of every open handhole with a measuring tape in it.
- A GPS coordinate.
- A measured distance from a fixed point, like a kerb or a building corner.
- The splice sheet updated at the closure.

Make this part of the daily routine. Do not leave it for the end of the project, because by then nobody remembers.

## Summary

A network is only as good as its records, because the records are what the next person works with.
