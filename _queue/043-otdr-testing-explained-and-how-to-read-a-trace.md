---
title: "OTDR Testing Explained and How to Read a Trace"
excerpt: "How an optical time domain reflectometer sends pulses down a fiber, what the trace shows, and the settings that decide whether your results mean anything."
categories:
  - "Testing and quality"
tags:
  - "OTDR testing"
  - "OTDR trace"
  - "fiber testing"
  - "launch cable"
  - "dead zone"
header:
  overlay_image: /assets/images/posts/043-otdr-testing-explained-and-how-to-read-a-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/043-otdr-testing-explained-and-how-to-read-a-photo.jpg
  og_image: /assets/images/posts/043-otdr-testing-explained-and-how-to-read-a-photo.jpg
queue_number: 43
---

In this post I will explain OTDR testing and how to read an OTDR trace. OTDR means optical time domain reflectometer. Even if you never operate one yourself, as a designer or supervisor you will see OTDR reports every week, so it is good to know how to read them.

An OTDR trace looks like a line going slowly down, with some small steps and spikes. To a new person it looks like a share market chart. To an experienced technician, it is a map of the fiber. It shows where the splices, connectors and faults are, and how far away they are.

{% capture steps %}
1. An OTDR (optical time domain reflectometer) sends a short pulse of light into the fiber.
2. A little light comes back. The time shows the distance: a longer time means farther away.
3. The line goes down slowly. This is the normal loss.
4. A spike and a step down: this is a connector.
5. A small step without a spike: a splice or a bend.
6. A big spike, then only noise: the end, or a break.
7. Splice or bend? Test at 1310 nm and at 1550 nm. A splice shows the same step. A bend shows a bigger step at 1550 nm.
8. After a spike, the OTDR is blind for a short distance. This is called the dead zone, and a splice there is not seen.
9. So we add an extra cable at both ends: a launch cable and a receive cable. Now both end connectors are measured.
10. Pulse width is the main setting. A short pulse shows events that are close together. A long pulse sees very far.
11. Slope means fiber, a step means a splice or a bend, and a spike means a connector or the end. Set the IOR (index of refraction) correctly, or the distances are wrong. A power meter test shows the total loss.
{% endcapture %}
{% include explainer.html name="how-to-read-an-otdr-trace" title="How to read an OTDR trace" caption="What the slope, the steps and the spikes on the screen mean. 57 seconds, with calm music." text=steps %}

## How an OTDR works

An OTDR works like a radar. It sends a short laser pulse into the fiber and then listens for light coming back. Two types of light come back:

1. **Rayleigh backscatter.** The glass scatters a very small amount of light backwards all along the fiber. This comes back continuously as the pulse travels. It makes the sloping line on the trace.
2. **Fresnel reflection.** A sharp reflection where the light meets a sudden change, such as a connector, a crack or the open end of a broken fiber. It makes a spike on the trace.

The OTDR measures the time taken for each reflection and converts it into distance. For this it uses the fiber's **IOR (index of refraction)**. If the IOR setting is wrong, all distances will be wrong by the same percentage. This is a common reason why the OTDR distance does not match the meter marking on the cable sheath.


<figure>
  <img src="{{ "/assets/images/posts/043-otdr-testing-explained-and-how-to-read-a-diagram.jpg" | relative_url }}" alt="Diagram: OTDR Testing Explained and How to Read a Trace">
  <figcaption>OTDR Testing Explained and How to Read a Trace</figcaption>
</figure>

## How to read the trace

| What you see on the trace | What it usually means |
| --- | --- |
| Steady downward slope | Normal fiber loss |
| Small step down, no spike | Fusion splice, or a bend |
| Spike and a step down | Connector or mechanical splice |
| Big spike, then only noise | End of the fiber, or a break |
| Step going up (called a "gainer") | Splice between two fibers with different backscatter |

- The **slope** tells you the loss per km.
- A **bend** looks like a splice, but its loss is much higher at 1550 nm than at 1310 nm. This is why we test at two wavelengths.
- A **gainer** is not real gain. Test from the other end too and take the average to get the true splice loss.

## Settings that matter

**Pulse width** is the main setting.

| Pulse width | Good for | Problem |
| --- | --- | --- |
| Short pulse | Seeing events that are close together | Cannot see very far |
| Long pulse | Testing long distances | Events close together merge into one |

**Dead zone.** Just after any reflection, the OTDR is "blind" for a short distance and cannot see another event there.

## Launch and receive cables

Because of the dead zone, we use extra cables at both ends:

- A **launch cable** of a few hundred metres goes between the OTDR and the link. It moves the OTDR's own dead zone away, so the first connector of the real link can be measured.
- A **receive cable** at the far end does the same for the last connector.

If you skip these cables, the report may look fine, but it does not measure the two end connectors. This is one of the most common mistakes.

## What the OTDR cannot do

An OTDR tests from one end and calculates loss from backscatter. It is excellent for finding where events are. But it does not measure how much light actually reaches the far end. For that you still need a light source and power meter test (Day 44).

A typical acceptance package, in India, the US or Australia, includes:

- OTDR traces at two wavelengths (1310 and 1550 nm)
- a power meter result for each fiber
- bidirectional (both ends) OTDR traces on backbone routes

The exact list depends on the operator's specification.

## Summary

- An OTDR sends a pulse and reads the light that comes back, to make a map of the fiber.
- Slope = fiber loss. Small step = splice or bend. Spike = connector or break.
- A bend is much worse at 1550 nm than at 1310 nm.
- Set the correct IOR, or all distances will be wrong.
- Choose pulse width carefully, and always use launch and receive cables.
- The OTDR finds faults. The power meter confirms the real end-to-end loss.
