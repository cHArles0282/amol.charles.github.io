---
date: 2026-12-06 17:12:38 +0530
title: "Pedestals and Cabinets: Above-Ground Fiber Enclosures Explained"
excerpt: "What fiber pedestals and cabinets do, what sits inside each, where they are placed, and how designers choose between above-ground and below-ground access."
categories:
  - "Underground infrastructure"
tags:
  - "fiber pedestal"
  - "fiber distribution hub"
  - "FDH cabinet"
  - "fiber enclosure"
  - "FTTH design"
header:
  overlay_image: /assets/images/posts/006-pedestals-and-cabinets-above-ground-fibe-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/006-pedestals-and-cabinets-above-ground-fibe-photo.jpg
  og_image: /assets/images/posts/006-pedestals-and-cabinets-above-ground-fibe-photo.jpg
queue_number: 6
---

In a fiber network, some equipment is kept under the ground and some is kept above the ground. Pedestals and cabinets are the two main above-ground enclosures. In this post I will explain what each one is, what goes inside, and where to place them.

Underground boxes are safe from vehicles and they are hidden. But to work on them, the technician has to open a heavy lid and sit in mud. Above-ground boxes are easy and fast to open. The problem is that they are open to damage. So in FTTH design, we must decide carefully which one to use and where.

{% capture steps %}
1. Some fiber boxes stand above the ground. They open fast.
2. Pedestal: a small, knee-high box. Cable comes from below.
3. Inside: a splice closure, or ready ports for the house cables.
4. Put it on the plot boundary, away from cars and driveways.
5. Cabinet: a bigger box on a concrete base, near the feeder cable.
6. Inside, a splitter shares one feeder fiber between 32 homes.
7. The base must keep the box above flood water.
8. It also needs earthing, a lock and air flow.
9. A pedestal is small, for splices and house ports. A cabinet is bigger, for splitters and patching. Place both where a technician can stand safely.
{% endcapture %}
{% include explainer.html name="pedestals-and-cabinets" title="Pedestals and cabinets" caption="What is inside the fiber boxes on the street, and where to put them. 47 seconds, with calm music." text=steps %}

## Pedestals

A pedestal is a small box, normally made of plastic or polymer. It is about knee height. It stands on a stake or a base fixed in the ground. The cables come up from the buried duct into the box from the bottom.

Inside a pedestal, you will normally find one of these:

- A splice closure, where the distribution cable is branched.
- An MST (multiport service terminal). It has ready-made connector ports for customer drop cables.
- Slack and connections for a few drop cables.

Pedestals are cheap. They are quick to install and quick to open. That is why they are used a lot in residential and rural areas.

The problem is that people can see them and hit them. Grass cutting machines, vehicles taking reverse, and snow ploughs (in cold countries) damage them often. I always try to place a pedestal on the property boundary line. Keep it away from the driveway and away from the place where a car door opens.

<figure>
  <img src="{{ "/assets/images/posts/006-pedestals-and-cabinets-above-ground-fibe-diagram.jpg" | relative_url }}" alt="Diagram: Pedestals and Cabinets: Above-Ground Fiber Enclosures Explained">
  <figcaption>Pedestals and Cabinets: Above-Ground Fiber Enclosures Explained</figcaption>
</figure>

## Cabinets

A cabinet is a bigger box. It is made of metal or composite material. It is fixed on a concrete base (plinth) or on a pole. It holds more than just splices.

In a PON network, the cabinet normally has the FDH (fiber distribution hub). In the FDH:

- The feeder fibers come in.
- They go into optical splitters, often 1:32.
- The splitter outputs are connected to the distribution fibers on connector panels.

This patching is the main reason we use a cabinet. A technician can connect a new customer area or test a port without cutting any fiber.

Cabinet size is given by the number of distribution ports. 288-port and 432-port cabinets are common. Some cabinets also have active equipment inside. Then you need power, batteries and cooling, and the maintenance is different.

Every cabinet needs:

- An earthing rod.
- A lock.
- Ventilation that does not let water in.
- A plinth high enough to stay above flood water level.

| | Pedestal | Cabinet |
|---|---|---|
| Size | Knee to waist height | Waist to chest height, on a plinth |
| Inside | Splice closure, terminal, drop slack | Splitters, patch panels, sometimes active equipment |
| Where to place | Property boundary, plot corner | Street corner, near the feeder route |
| Main risk | Grass cutters and vehicles | Theft and damage, heat, flooding |

## How it is done in different countries

The work is the same everywhere, but the hardware is different.

In India, most distribution is aerial (on poles). So instead of a pedestal, we normally use a FAT box (fiber access terminal) fixed on a pole or on a wall. The splitters are often kept inside these FAT boxes, not in a street cabinet.

In Australia, the FTTH network uses footpath cabinets for the distribution hub, and the terminals are kept in pits. So pedestals are less common there than in the US.

## Summary

Most of the daily maintenance work in a fiber network happens at these above-ground boxes. So where you place them affects every service visit for the next 20 years. Place them where the technician can park the vehicle, stand safely and open the door without standing on the road.
