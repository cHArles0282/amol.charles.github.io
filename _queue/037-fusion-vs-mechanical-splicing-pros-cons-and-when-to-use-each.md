---
title: "Fusion vs Mechanical Splicing, Pros, Cons and When to Use Each"
excerpt: "How fusion and mechanical fiber splices work, how they compare on loss, reflection, cost and speed, and where each one belongs in a network."
categories:
  - "Fiber cable and splicing"
tags:
  - "fusion splicing"
  - "mechanical splice"
  - "fiber splice loss"
  - "fusion splicer"
  - "fiber optic repair"
header:
  overlay_image: /assets/images/posts/037-fusion-vs-mechanical-splicing-pros-cons--photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/037-fusion-vs-mechanical-splicing-pros-cons--photo.jpg
  og_image: /assets/images/posts/037-fusion-vs-mechanical-splicing-pros-cons--photo.jpg
queue_number: 37
---

There are two ways to join fibers: fusion splicing and mechanical splicing. Think of a cable cut at 2 AM after a storm. One technician sets up a fusion splicer and looks for a dry place to work. The other takes out a small plastic sleeve that needs no power. Both will make a splice. In my experience, the choice is less about which is better and more about what the situation allows. In this post I will compare both.

{% capture steps %}
1. Fusion splice: first strip the coating and clean the glass.
2. Cleave: cut each end flat.
3. The machine lines up the two cores.
4. An electric arc melts the glass, and it becomes one fiber.
5. A sleeve with a stiff rod protects the joint.
6. Mechanical splice: no melting. The ends are only held together.
7. A drop of gel fills the small gap, and a clamp locks it.
8. Fusion is better, but it needs a machine and power. The loss is under 0.1 dB, and it is permanent. A mechanical splice has a loss of a few tenths of a dB, and it is often temporary.
9. Mechanical splices are useful in three cases: an emergency repair, a small indoor job, and a field connector at the customer end.
10. Fusion is the standard, mechanical is the exception. After an emergency, replace it with a fusion splice. Write in the records which type is where.
{% endcapture %}
{% include explainer.html name="fusion-vs-mechanical-splicing" title="Fusion and mechanical splice" caption="How both splices are made, and when to use each one. 51 seconds, with calm music." text=steps %}

## How a fusion splice works

A fusion splice melts two fiber ends together.

1. Strip the coating.
2. Clean the glass.
3. Cleave each end to a flat face.
4. Place both ends in the splicer.
5. The machine aligns the cores using cameras.
6. It fires an electric arc between two electrodes. The glass softens and joins into one continuous fiber.
7. A heat-shrink sleeve with a stiff rod protects the joint.

The result is almost a perfect joint. Loss is usually much less than 0.1 dB, and reflection is so low it is hard to measure. On the OSP networks I have worked on, in the US, Australia and India, all permanent splices are fusion splices.

<figure>
  <img src="{{ "/assets/images/posts/037-fusion-vs-mechanical-splicing-pros-cons--diagram.jpg" | relative_url }}" alt="Diagram: Fusion vs Mechanical Splicing, Pros, Cons and When to Use Each">
  <figcaption>Fusion vs Mechanical Splicing, Pros, Cons and When to Use Each</figcaption>
</figure>

## How a mechanical splice works

A mechanical splice does not melt anything.

1. The two cleaved fiber ends are pushed into a small housing.
2. The housing holds them end to end in a precise groove.
3. A drop of index-matching gel fills the small gap between them, so the light crosses easily.
4. A clamp locks the fibers in place.

You need a cleaver, a stripper and a steady hand, but no power and no splicer.

Loss is higher than fusion, usually a few tenths of a dB. Reflection is also higher, because the gel does not match glass perfectly. Over the years, the gel can degrade. That is why most operators treat mechanical splices as temporary.

## Comparison

| | Fusion splice | Mechanical splice |
|---|---|---|
| Loss | Much less than 0.1 dB | A few tenths of a dB |
| Reflection | Very low | Higher, depends on gel |
| Equipment | Fusion splicer, cleaver, power | Cleaver and hand tools only |
| Time per splice | Fast after setup | Fast, no setup |
| Cost per splice | Low material cost, high machine cost | Higher material cost, no machine |
| Life | Permanent | Often temporary |

## Where to use each one

**Fusion** is the normal choice for any splice that will stay in the ground, on a pole or in a cabinet. The cost of the splicer is spread over thousands of splices. The low loss keeps the optical budget healthy on long PON links, where every 0.1 dB matters.

**Mechanical** splices are useful in three cases:

1. **Emergency restoration.** Getting traffic back in minutes is more important than the last small part of a dB.
2. **Small indoor jobs,** where carrying a splicer is not practical.
3. **Field connectors.** These are really a mechanical splice inside a connector body. They are now common at the customer end of a drop cable.

A restoration splice should be recorded and replaced with a fusion splice when the route is properly repaired.

## Summary

Think of fusion as the standard, and mechanical as the exception you plan for. Carry both, know the loss each one adds, and make sure the as-built records show which type is where.
