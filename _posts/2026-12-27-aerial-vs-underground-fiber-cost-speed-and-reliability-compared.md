---
date: 2026-12-27 15:34:12 +0530
title: "Aerial vs Underground Fiber: Cost, Speed, and Reliability Compared"
excerpt: "Should fiber go on poles or in the ground? A practical comparison of aerial and underground construction on cost, speed, reliability, and permitting."
categories:
  - "Construction methods"
tags:
  - "aerial fiber"
  - "underground fiber"
  - "pole attachment"
  - "make-ready"
  - "FTTH construction cost"
header:
  overlay_image: /assets/images/posts/027-aerial-vs-underground-fiber-cost-speed-a-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/027-aerial-vs-underground-fiber-cost-speed-a-photo.jpg
  og_image: /assets/images/posts/027-aerial-vs-underground-fiber-cost-speed-a-photo.jpg
queue_number: 27
---

On some streets, fiber runs on poles. On other streets, there are no poles, only a small box on the footpath and a cover in the grass. Both have fiber, but it was built in very different ways. Choosing between aerial and underground is one of the first decisions on any fiber project. It affects the budget, the schedule, the permits, and how the network behaves in a storm ten years later. In this post I will compare both.

{% capture steps %}
1. The same street can get fiber in two ways.
2. Aerial: cheaper and faster, if the poles are already there.
3. Underground: costs more, but it is hidden and protected.
4. In a storm, a falling tree can break the aerial cable.
5. But a digger can break the underground cable.
6. Aerial costs less, is faster to build and has faults that are quick to find. Underground costs more and is slower to build, but the storm risk is low.
7. Most networks use both. With good poles that have space, go aerial. With no poles or many storms, go underground.
{% endcapture %}
{% include explainer.html name="aerial-vs-underground-fiber" title="Aerial vs underground fiber" caption="The same street, two ways to build, and the risk of each. 37 seconds, with calm music." text=steps %}

## Cost and speed

Aerial construction is usually cheaper and faster where poles are already there.

- A team in a bucket truck can fix strand and lash cable along a street much faster than trenching or drilling.
- There is no road or footpath to restore.
- Splice closures hang in the open, so they are easy to reach.

But note the word "usually". Poles have an owner, often the electricity company. To use them, you need an agreement and a process called **make-ready**. This means moving existing cables, or replacing a pole, so there is space and clearance for the new cable. In the US, clearances follow the NESC (National Electrical Safety Code).

If a route needs many pole replacements, make-ready alone can take longer and cost more than going underground.

<figure>
  <img src="{{ "/assets/images/posts/027-aerial-vs-underground-fiber-cost-speed-a-diagram.jpg" | relative_url }}" alt="Diagram: Aerial vs Underground Fiber: Cost, Speed, and Reliability Compared">
  <figcaption>Aerial vs Underground Fiber: Cost, Speed, and Reliability Compared</figcaption>
</figure>

## Reliability and maintenance

| | Aerial | Underground |
|---|---|---|
| Build cost | Lower where poles exist | Higher |
| Build speed | Faster | Slower |
| Risk from storms, trees, vehicles | High | Low |
| Risk from digging | None | Medium |
| Finding and repairing faults | Quick, easy to see | Slower, needs locating |
| Life of the pathway | Depends on pole condition | Long, duct can be reused |

Underground cable is mostly safe. Its main enemies are excavators and water inside closures.

Aerial cable faces wind, ice, falling branches, vehicles hitting poles, and in some places, squirrels and other animals. Repairs are fast because the damage is easy to find. But there are more repairs.

## Permits and ownership

- **Underground** routes are in the public right-of-way. You need permits from the city and you must restore the surface.
- **Aerial** routes need the pole owner's permission. In the US, this follows pole attachment rules, and in practice it depends on the owner's engineering queue.

In India, aerial fiber is very common in cities, often with many operators on the same poles. Several municipalities are now pushing to move cables underground for safety and appearance. In Australia, suburbs with overhead power often have fiber on those poles too, while newer housing estates are fully underground from the start.

## How I decide

I start with what is already there:

1. Existing poles with space are hard to beat on cost.
2. Existing ducts with spare space are even better.
3. New poles are rarely approved in built-up areas. So a route with no poles is an underground route, whether I like it or not.

Then I look at risk. A cyclone-prone coast or an area with many trees pushes me underground. A flat, dry town with good poles pushes me to aerial.

## Summary

Neither method is right everywhere. Most real networks are a mix of both, joined at the pole base.
