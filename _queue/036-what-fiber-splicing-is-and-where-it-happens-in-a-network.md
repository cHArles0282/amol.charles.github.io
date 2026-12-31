---
title: "What Fiber Splicing Is and Where It Happens in a Network"
excerpt: "An introduction to fiber splicing, why a network needs so many joints, and the places from exchange to home where splicers do their work."
categories:
  - "Fiber cable and splicing"
tags:
  - "fiber splicing"
  - "fusion splicing"
  - "splice point"
  - "splice closure"
  - "FTTH network splicing"
header:
  overlay_image: /assets/images/posts/036-what-fiber-splicing-is-and-where-it-happ-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/036-what-fiber-splicing-is-and-where-it-happ-photo.jpg
  og_image: /assets/images/posts/036-what-fiber-splicing-is-and-where-it-happ-photo.jpg
queue_number: 36
---

On any street where a fiber network is being built, you will see a van parked near a cabinet or an open pit. Inside, a technician works on a small machine with a screen on top. That machine is a fusion splicer. Its work joins kilometres of cable into one network.

In my experience, splicing gets less attention in design reviews than the route or cable choice. But where you place the splice points decides a lot of the network cost and most of the repair work. In this post I will explain what a splice is and where splicing happens in a network.

{% capture steps %}
1. A splice joins two fibers permanently.
2. Why do we need it? Because the drum ends, the route branches, or a cable breaks.
3. Follow one fiber from the exchange to a house.
4. Exchange: outdoor cable joins the indoor fibers.
5. Feeder route: joined drum to drum, every few kilometres.
6. Cabinet: feeder fibers join the splitter.
7. Distribution: small closures near the houses.
8. House: the drop cable joins a small wall box.
9. Every splice takes time and adds a small loss. Fewer splice points mean less loss but longer pulls. More splice points mean easier access and branches.
10. Splice points decide the cost and the repair work. Show every fiber on the splice diagram. Spend one day with a splicing team.
{% endcapture %}
{% include explainer.html name="what-is-fiber-splicing" title="What is fiber splicing?" caption="What a splice is, why we need it, and the five places where it happens. 46 seconds, with calm music." text=steps %}

## What a splice is

A splice is a permanent joint between two optical fibers. The two glass ends are prepared, aligned so their cores match, and joined so light passes from one to the other with very little loss.

Loss is measured in dB (decibels). A good fusion splice usually adds much less than 0.1 dB.

Why do we need splicing?

- Cable does not come in unlimited lengths. Every drum end needs a splice.
- Networks branch. Every branch needs a splice.
- Things break. Every repair needs a splice.

## Where splicing happens

If you follow one fiber from the exchange to a customer's house, you pass through several splice points. The names are different in each country, but the order is similar everywhere I have worked:

1. **Central office (exchange).** The outdoor feeder cable is spliced to indoor pigtails. These end on a patch panel in front of the OLT (optical line terminal).
2. **Feeder route closures.** Long feeder routes are joined drum to drum in underground or aerial closures, usually every few kilometres. Extra closures are placed wherever the route branches.
3. **FDH (fiber distribution hub) or cabinet.** Feeder fibers are spliced to splitter inputs. Splitter outputs are spliced or connected to the distribution cables going into the area.
4. **Distribution closures and terminals.** Distribution fibers are spliced into small closures or multiport terminals on poles, in pedestals or in pits. The drop cables connect here.
5. **Customer premises.** The drop cable is spliced to a short pigtail in a small wall box. Or it is joined with a field connector, when the design wants speed more than lowest loss.

Every splice point is shown on a **splice diagram**. It lists every fiber, its tube colour and where it goes. This is the document a splicer uses the most. If there is a mistake in the design, it becomes a mistake at site here.

## Why the number of splices matters

Every splice takes time and adds a small loss. The designer must balance:

- **Fewer splice points:** longer cable pulls and bigger closures.
- **More splice points:** easier access and simpler branching.

Practice is different by country:

- **US:** aerial networks usually have more frequent, smaller closures.
- **India:** much of the network is underground along crowded roads, so closures are often placed in chambers at longer distances.
- **Australia:** the pit and pipe network puts most splicing in standard pits at the kerb.

## Summary

Splicing is the quiet step after trenching and cable laying, but it is where most of the network quality is decided. If you are new to design, spend a day with a splicing team. You will never draw a splice diagram the same way again.
