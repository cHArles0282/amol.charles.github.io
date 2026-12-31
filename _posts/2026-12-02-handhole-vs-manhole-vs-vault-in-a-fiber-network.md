---
date: 2026-12-02 12:43:01 +0530
title: "Handhole vs Manhole vs Vault in a Fiber Network"
excerpt: "The difference between a handhole, a manhole and a vault in fiber networks, covering size, access, safety rules and where each one is used."
categories:
  - "Underground infrastructure"
tags:
  - "handhole vs manhole"
  - "fiber vault"
  - "underground fiber access"
  - "confined space manhole"
  - "OSP design"
header:
  overlay_image: /assets/images/posts/002-handhole-vs-manhole-vs-vault-in-a-fiber--photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/002-handhole-vs-manhole-vs-vault-in-a-fiber--photo.jpg
  og_image: /assets/images/posts/002-handhole-vs-manhole-vs-vault-in-a-fiber--photo.jpg
reel: https://www.instagram.com/reel/DgemHqYCH3N/
reel_youtube: LEVdenQVx8Y
queue_number: 2
---

People often use the words handhole, manhole and vault as if they mean the same thing. But they are different structures. The difference affects the cost, the safety process, and what work can be done at that point. In this post I will explain each one and when to use it.

A simple example: at a busy junction in the city, a team puts cones around a round cover, sets up a tripod and an air blower, and a technician wearing a harness goes down a ladder. On a small residential street, another technician sits on the grass, opens a rectangular lid and works with both hands inside the box. Same network, same fiber, but very different structures.

{% capture steps %}
1. Same network, same fiber, but three different structures.
2. Handhole: a shallow box. Work from the top, nobody goes in.
3. Manhole: an underground room. A person climbs down inside.
4. Safety first: gas test, fresh air, a person on top, a rescue plan.
5. Vault: a bigger room for equipment, often with steps.
6. Cost goes up from left to right.
7. Use the smallest one that is safe to work in. Where duct banks meet, use a manhole. For equipment, use a vault. Everywhere else, use a handhole.
{% endcapture %}
{% include explainer.html name="handhole-manhole-and-vault" title="Handhole, manhole and vault" caption="The same network and three structures, with the difference between them. 36 seconds, with calm music." text=steps %}

## Handhole: work from the top

A handhole is a shallow box, normally not more than about 36 inches (900 mm) deep. Nobody goes inside it. The technician opens the lid and works from the top.

It holds:

- Splice closures.
- Slack loops.
- Drop connections.

It is also used as a pull point on a duct route. It is the cheapest access structure, so on distribution routes you will find one every few hundred feet. The main risks are lifting heavy lids and traffic.

<figure>
  <img src="{{ "/assets/images/posts/002-handhole-vs-manhole-vs-vault-in-a-fiber--diagram.jpg" | relative_url }}" alt="Diagram: Handhole vs Manhole vs Vault in a Fiber Network">
  <figcaption>Handhole vs Manhole vs Vault in a Fiber Network</figcaption>
</figure>

## Manhole: a person goes inside

A manhole is an underground room, normally made of precast concrete. It has a narrow neck and a round cover at the top. A person goes down by ladder and works inside.

Duct banks enter from different walls. Cables are supported on racks, and big splice cases are fixed on those racks. Manholes are used on backbone and feeder routes in cities, mainly at junctions where many duct banks meet.

In the US, a manhole is a "permit-required confined space" under OSHA rules. Before anyone goes in, you need:

- Gas testing of the air inside.
- Forced ventilation with a blower.
- A person standing at the top to watch.
- A rescue plan.

This safety process is the real cost of a manhole, more than the concrete.

## Vault: space for equipment

A vault is a bigger chamber, made to hold equipment, not only splices. For example:

- An underground splitter cabinet.
- The cable entry room below a building.
- A chamber with doors and steps instead of one round cover.

In telecom, the word "vault" is used loosely. In some places, vault and manhole mean the same thing. In my experience, vaults are used in heritage areas where above-ground cabinets are not allowed, and at the entrance of big buildings.

## How to choose

| | Handhole | Manhole | Vault |
|---|---|---|---|
| Access | From the top | Person goes in by ladder | Person goes in, often by hatch or steps |
| Depth | Up to about 36 inches | Several feet, full standing height | Varies, often standing height |
| Used for | Drops, distribution splices, slack, pull points | Duct bank junctions, backbone splice cases | Underground equipment, building entry |
| Safety | Lifting, traffic control | Confined space permit, gas test, ventilation | Same as manhole, plus equipment risks |
| Cost | Low | High | Highest |

The names change from country to country. In India, the words "chamber" and "manhole" are often used for both small and big structures. Many are built at site with brick or RCC. In Australia, the small box is called a pit, with a size number, and "manhole" is used only for the type a person goes into.

## Summary

Use the smallest structure that lets the next technician do the work safely. Put manholes where duct banks meet, handholes everywhere else, and vaults only when equipment must go underground.
