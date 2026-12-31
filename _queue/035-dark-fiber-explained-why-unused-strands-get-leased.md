---
title: "Dark Fiber Explained, Why Unused Strands Get Leased"
excerpt: "What dark fiber is, who leases it and why, and how long-term IRU contracts differ from a standard lease or building your own route."
categories:
  - "Fiber cable and splicing"
tags:
  - "dark fiber"
  - "IRU indefeasible right of use"
  - "dark fiber lease"
  - "fiber backhaul"
  - "lit fiber vs dark fiber"
header:
  overlay_image: /assets/images/posts/035-dark-fiber-explained-why-unused-strands--photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/035-dark-fiber-explained-why-unused-strands--photo.jpg
  og_image: /assets/images/posts/035-dark-fiber-explained-why-unused-strands--photo.jpg
queue_number: 35
---

Dark fiber means fiber that is installed but not being used. No equipment is connected to it, so no light passes through it. For example, a 288-fiber cable may have only two tubes spliced and in use, and the rest are just coiled in the closure. That unused fiber can be one of the most valuable things an operator owns.

In my experience, new designers are surprised by how much of a network is dark on the first day, and how often that spare fiber is leased out as a product. In this post I will explain what dark fiber is and how it is sold.

{% capture steps %}
1. A cable has many fibers, but only some of them are in use.
2. Lit fiber: equipment at both ends sends light.
3. Dark fiber: the same glass, but no equipment is connected.
4. Why so many spare fibers? Digging costs much more than glass.
5. So the owner can lease the spare fibers to other networks: mobile operators, data centre companies, universities or big companies, and small internet providers.
6. The customer connects its own equipment and has full control. It can go from 10 to 400 Gb/s with new equipment on the same glass.
7. Two ways to lease. A short lease is for months to a few years. An IRU (indefeasible right of use) is often for 10 to 20 years, and it cannot be taken back if the buyer pays.
8. Spare fiber can pay for the route. Plan splice points and slack for it. Keep good records, so you can hand it over.
{% endcapture %}
{% include explainer.html name="dark-fiber" title="What is dark fiber?" caption="Why cables have unused fibers, and how the owner can lease them. 46 seconds, with calm music." text=steps %}

## What dark fiber is

- Fiber is **lit** when equipment at both ends is sending light through it.
- Fiber is **dark** when no equipment is connected.

The glass is the same. The only difference is whether transceivers are connected at the ends.

Operators install many more fibers than they need, because the cost of the trench, duct or aerial strand is much higher than the cost of the glass. Adding more fibers before the cable goes in is cheap. Adding a second cable later means a second construction project. So routes are built with spare fibers, and those fibers can be sold.

## Who leases dark fiber

The customer is usually another network, not a house or a small business. Common buyers:

- Mobile operators, for tower backhaul.
- Data centre companies, to connect sites across a city.
- Big companies and universities that run their own equipment.
- Smaller internet providers, to reach a new area without digging.

What they get is **control**. With dark fiber, the customer chooses the equipment, the wavelengths and the capacity. They can upgrade from 10 Gb/s to 400 Gb/s just by changing the optics, without asking the fiber owner. With a lit service, the provider sells a fixed bandwidth and manages the equipment.

## How it is sold

| Model | Duration | Who owns the glass | Common use |
|---|---|---|---|
| Short-term lease | Months to a few years | Fiber owner | Trials, temporary links |
| IRU | Long term, often 10 to 20 years | Fiber owner, but the rights are with the buyer | Carrier backhaul, data centre links |
| Own build | Permanent | The builder | Core routes, campus networks |

**IRU** means **indefeasible right of use**. Many people find this confusing. It is a long-term contract, usually paid mostly in advance. It gives the buyer exclusive rights to specific fibers for the full contract period. "Indefeasible" means the right cannot be cancelled or taken back, unless the buyer fails to pay. A yearly maintenance fee usually covers repairs and route shifting. Accountants often treat an IRU like buying an asset, not like paying rent.

## Differences by country

- **US:** dark fiber is mostly a business deal between private companies.
- **India:** leasing dark fiber is linked to licensing. Infrastructure providers (IP-I) registered with the government can lease fiber and ducts to licensed operators. This has helped tower and backhaul companies grow.
- **Australia:** dark fiber is common in metro and campus networks. The national access network is sold mainly as lit wholesale services.

## Summary

For a designer, dark fiber is a reminder to think beyond the first customer. The spare tubes you draw today may be the asset that pays for the route tomorrow. Plan the splice points, the slack and the records so those fibers can be handed over cleanly when needed.
