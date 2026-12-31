---
date: 2026-12-17 01:20:43 +0530
title: "Understanding Clearances on a Utility Pole"
excerpt: "The supply space, communication worker safety zone and ground clearances on a joint-use pole, and why fiber designers measure every inch of them."
categories:
  - "Aerial construction and poles"
tags:
  - "NESC clearances"
  - "communication worker safety zone"
  - "communication space"
  - "pole clearance"
  - "aerial fiber clearance"
header:
  overlay_image: /assets/images/posts/017-understanding-clearances-on-a-utility-po-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/017-understanding-clearances-on-a-utility-po-photo.jpg
  og_image: /assets/images/posts/017-understanding-clearances-on-a-utility-po-photo.jpg
queue_number: 17
---

When a survey team measures a pole, they record the height of every cable. For an aerial designer, these numbers are very important, because each one is checked against a clearance rule.

Clearances are the minimum distances needed on and around a pole:

- Between power and telecom cables.
- Between one telecom cable and the next.
- Between the lowest cable and the ground.

If clearances are wrong, either the permit is rejected or there is a safety hazard. In this post I will explain the main clearances.

{% capture steps %}
1. A shared pole has three zones. Power space is at the top, the safety zone in the middle is kept empty, and telecom space is below it.
2. From power to telecom: 40 inches (1 m) at the pole.
3. In the middle of the span: 30 inches.
4. Between two telecom cables: 12 inches at the pole.
5. Above a road: at least 15.5 feet (4.7 m).
6. Above a footpath only: at least 9.5 feet (2.9 m).
7. Measure at the lowest point: hot day or heavy ice.
8. These are minimums from the US code, the NESC. The pole owner or the road authority may ask for more. Get the heights correct first, then design.
{% endcapture %}
{% include explainer.html name="clearances-on-a-utility-pole" title="Clearances on a utility pole" caption="The three zones on a pole, and the minimum heights in the US. 42 seconds, with calm music." text=steps %}

## Three zones on a pole

Look at a shared pole from top to bottom. There are three zones:

1. **Power space (supply space).** At the top. It has the power conductors, transformers and the neutral.
2. **Communication worker safety zone.** In the middle. This space is kept empty on purpose, so a technician working on telecom cables stays away from live power above.
3. **Telecom space (communication space).** Lower down. It has telephone, cable TV and fiber cables.

In the US, the NESC (National Electrical Safety Code) sets the safety zone at **40 inches** (about 1 m) at the pole. It is measured from the lowest power conductor (normally the neutral) to the highest telecom cable. In the middle of the span, where cables sag, the required gap is **30 inches** (about 760 mm).

Streetlight brackets and their wiring count as power equipment. They are a common reason for failed clearances.

<figure>
  <img src="{{ "/assets/images/posts/017-understanding-clearances-on-a-utility-po-diagram.jpg" | relative_url }}" alt="Diagram: Understanding Clearances on a Utility Pole">
  <figcaption>Understanding Clearances on a Utility Pole</figcaption>
</figure>

## Gap between telecom cables

In the telecom space, the NESC asks for **12 inches** (about 300 mm) between attachments of different telecom cables at the pole. This gives each company space for its clamps. It also lets a technician work on one cable without leaning on another.

Overlashed cables share one strand, so they use only one attachment. That is why overlashing is popular when a pole is crowded.

## Ground and road clearance

The lowest cable must be high enough above whatever is below it. This is measured at the lowest point of the sag, not at the pole.

The NESC minimums most designers use:

| Below the cable | Minimum clearance for telecom cable |
|---|---|
| Roads, streets, lanes and driveways | 15.5 ft (about 4.7 m) |
| Areas only for people walking | 9.5 ft (about 2.9 m) |

These values apply in the condition with the most sag. Depending on the area, that means a very hot summer day or heavy ice on the cable. Many pole owners and road authorities ask for more than the code minimum. So I always check the local rule before using the code value.

## Practice outside the US

**India:** the Central Electricity Authority (CEA) regulations give ground clearances for overhead lines. Telecom cables should be below the power conductors with a safe gap. But in practice, this is not always followed.

**Australia:** overhead line design follows a joint Australian and New Zealand standard. The electricity companies say exactly where telecom cables can sit on their poles.

## Summary

Clearances are not something to check only at the end. They decide the attachment height. The height decides if make-ready is needed. And make-ready decides the cost and schedule of the whole project. Measure the pole properly, record the lowest sag, and respect the safety zone.
