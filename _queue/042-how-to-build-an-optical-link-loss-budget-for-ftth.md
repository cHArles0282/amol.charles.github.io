---
title: "How to Build an Optical Link Loss Budget for FTTH"
excerpt: "Learn how to add fiber, splice, connector and splitter losses into a link loss budget, with typical planning values and a worked GPON example."
categories:
  - "Testing and quality"
tags:
  - "link loss budget"
  - "GPON loss budget"
  - "optical power budget"
  - "FTTH design"
  - "splitter loss"
header:
  overlay_image: /assets/images/posts/042-how-to-build-an-optical-link-loss-budget-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/042-how-to-build-an-optical-link-loss-budget-photo.jpg
  og_image: /assets/images/posts/042-how-to-build-an-optical-link-loss-budget-photo.jpg
queue_number: 42
---

In this post I will explain how to make an optical link loss budget for an FTTH (fiber to the home) network. A loss budget answers one simple question: will enough light reach the last customer on the route?

You cannot answer this question by looking at the map. You have to list every item between the transmitter and the receiver, write its loss in dB, add everything, and compare the total with what the equipment can handle. It is the most useful calculation in FTTH design, and it fits on one page.

{% capture steps %}
1. Will enough light reach the last house? The light starts at the OLT (optical line terminal), which is the equipment in the exchange.
2. List every item on the way, and write its loss: 4 connectors 2.0 dB, 20 km of fiber 7.0 dB, a 1:32 splitter 17.5 dB, and 10 splices 1.0 dB.
3. The splitter takes the most. It divides the light in 32, so each output gets only a small part.
4. Add everything: 7.0 + 17.5 + 1.0 + 2.0. The total loss is 27.5 dB.
5. Now the equipment: GPON optics of class B+ work from 13 to 28 dB.
6. It fits, but only 0.5 dB is left. That is too close.
7. Every repair of a cut cable adds two more splices.
8. So keep a few dB free. There are three ways: make the route shorter, use a 1:16 splitter for that part, or use class C+ equipment, which works up to 32 dB.
9. List every item, add the loss, and compare it with the equipment. Use 1310 nm, because the fiber loss is higher there. Keep a few dB free for future repairs.
{% endcapture %}
{% include explainer.html name="optical-link-loss-budget" title="Loss budget for a fiber link" caption="How to add up the loss of every item, and check if the last house gets enough light. 57 seconds, with calm music." text=steps %}

## What goes into the budget

Every passive item in the path takes away some light. The planning values below are commonly used in the industry. They are kept a little worse than what a good installer achieves, because the budget should still pass on a bad day.

| Item | Typical planning value |
| --- | --- |
| Single-mode fiber at 1310 nm | about 0.35 dB per km |
| Single-mode fiber at 1550 nm | about 0.2 dB per km |
| Fusion splice | 0.1 dB each |
| Mated connector pair | 0.5 dB each |
| 1:32 splitter | about 17.5 dB |
| 1:64 splitter | about 21 dB |

The splitter is the biggest loss. When light is divided into 32 parts, each output gets only 1/32 of the input. That alone is 15 dB, even with a perfect splitter. This is why the split ratio is an important design decision, not a small detail.


<figure>
  <img src="{{ "/assets/images/posts/042-how-to-build-an-optical-link-loss-budget-diagram.jpg" | relative_url }}" alt="Diagram: How to Build an Optical Link Loss Budget for FTTH">
  <figcaption>How to Build an Optical Link Loss Budget for FTTH</figcaption>
</figure>

## Worked example

Take a GPON (Gigabit Passive Optical Network) link with these items:

- 20 km of fiber from the OLT (optical line terminal) to the farthest customer
- one 1:32 splitter
- 10 fusion splices
- 4 mated connector pairs

We calculate at **1310 nm**, because that is the upstream wavelength and it has more loss.

| Item | Calculation | Loss |
| --- | --- | --- |
| Fiber | 20 km × 0.35 dB | 7.0 dB |
| Splitter 1:32 | | 17.5 dB |
| Splices | 10 × 0.1 dB | 1.0 dB |
| Connectors | 4 × 0.5 dB | 2.0 dB |
| **Total** | | **27.5 dB** |

## Compare with the optics class

GPON optics are sold in classes. Each class supports a loss range:

| GPON class | Loss range supported |
| --- | --- |
| B+ | 13 dB to 28 dB |
| C+ | 17 dB to 32 dB |

Our link is 27.5 dB. It passes on B+, but only with 0.5 dB to spare. That is too close. A good designer will do one of these:

1. Make the route shorter.
2. Change that leg to a 1:16 split.
3. Use C+ optics.

Also check the **lower limit**. A customer very close to the OLT may get too much light. In that case an attenuator may be needed.

## Budget and measured value

The budget is a worst-case estimate at the worst wavelength. Field test results should come **below** the budget. The difference is your margin.

I always keep a few dB of margin. The reason is simple: every time a cable cut is repaired later, it adds two more splices and some extra fiber. A network built with zero margin will fail after its first repair.

## Different design habits

- In the US, one 1:32 split at a cabinet or distribution hub is common.
- In India, cascaded splits are common in dense areas, for example 1:4 at one point and then 1:8 closer to the homes. This saves feeder fiber, but the budget is harder to track.
- In Australia, FTTP designs also use central splitting in distribution hubs.

In every case the method is the same: list every item, add the losses, and compare with the optics class.

## Summary

- A loss budget adds the loss of every item between OLT and ONT.
- The splitter is the biggest loss: about 17.5 dB for 1:32 and 21 dB for 1:64.
- Calculate at the worst wavelength, usually 1310 nm.
- Compare the total with the optics class (for example GPON B+ 13 to 28 dB, C+ 17 to 32 dB). Check both upper and lower limits.
- Keep a few dB of margin for future repairs.
- You can try your own numbers with the [loss budget calculator]({{ "/tools/loss-budget/" | relative_url }}).
