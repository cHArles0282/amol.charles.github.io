---
title: "Bidirectional OTDR Testing and the Gainer Problem"
excerpt: "Why a one-direction OTDR trace can show a splice gaining light, how averaging traces from both ends gives the true splice loss, and how to run the test."
categories:
  - "Testing and quality"
tags:
  - "bidirectional OTDR"
  - "OTDR gainer"
  - "splice loss measurement"
  - "fiber acceptance testing"
  - "OTDR averaging"
header:
  image: /assets/images/posts/048-bidirectional-otdr-testing-and-the-gaine-card.png
  teaser: /assets/images/posts/048-bidirectional-otdr-testing-and-the-gaine-card.png
  og_image: /assets/images/posts/048-bidirectional-otdr-testing-and-the-gaine-card.png
queue_number: 48
---

In this post I will explain bidirectional OTDR testing and the "gainer" problem. This is why many specifications ask you to test each fiber from both ends.

Sometimes the OTDR (optical time domain reflectometer) shows a splice that seems to **add** light, a small step **up** on the trace. From the other end, the same splice shows a high loss, more than the pass limit. The splicer says the splice is perfect. The inspector says it fails. In fact, neither single reading is correct.

The upward step is called a **gainer**.

{% capture steps %}
1. Sometimes the OTDR line goes up at a splice. This is called a gainer. A splice cannot add light, so what happens?
2. The reason: the two fibers are a little different. Less light comes back from one, and more light from the other. The OTDR compares these two levels.
3. From end A, the line goes up: minus 0.08 dB.
4. From end B, the same splice looks bad: 0.25 dB.
5. The true loss is the average of the two readings: (−0.08 + 0.25) ÷ 2 = 0.085 dB. The limit is 0.1 dB, so the splice passes.
6. Test from end A, then from end B, with the same wavelength, pulse width and IOR (index of refraction).
7. Only one person? Join two fibers at the far end with a short jumper. This is the loopback method.
8. Where do we need it? Feeder, backbone and long routes are usually tested from both ends. Distribution and drops are often tested from one end, with a power meter test.
9. A gainer is not real gain. The true loss is the average of both ends. Name each file with the fiber number and the direction.
{% endcapture %}
{% include explainer.html name="bidirectional-otdr-and-the-gainer" title="The gainer and the test from both ends" caption="Why an OTDR sometimes shows a splice that adds light, and how to find the true loss. 52 seconds, with calm music." text=steps %}

## Why one direction can give a wrong result

An OTDR does not measure the light passing through a splice. It compares the backscatter level **before** and **after** the splice, and calls the drop "loss". This works only when the fiber on both sides is the same.

In real life, fibers are often slightly different:

- Cables from different manufacturers or batches can have a slightly different mode field diameter (MFD).
- So they have a slightly different backscatter level.

What happens:

- Light goes from a fiber with **lower** backscatter into one with **higher** backscatter. The trace steps up and the OTDR shows a **gain**.
- From the other end, the trace steps down more than it should and the OTDR shows **extra loss**.

The splice is the same. Only the direction of testing changed.

## The fix: take the average

The error is equal and opposite from the two ends. So the true splice loss is the **average** of both readings.

```
True splice loss = (loss from end A + loss from end B) ÷ 2
```

**Example:**

| Event | From end A | From end B | Average |
| --- | --- | --- | --- |
| Splice at closure 3 | −0.08 dB (gainer) | 0.25 dB | 0.085 dB |

(−0.08 + 0.25) ÷ 2 = 0.085 dB. The splice **passes** the 0.1 dB limit.

Without the second reading, this splice would be cut and redone, and the new splice would probably show the same gainer again.

You will see this often where standard G.652 fiber is spliced to bend-insensitive G.657 fiber, for example at the start of a drop.

## How to do the test properly

1. Use a **launch cable** at the near end and a **receive cable** at the far end, so the end connectors are measured from both directions.
2. Use the **same settings** from both ends: wavelength, pulse width, range and IOR (index of refraction).
3. **Name every file** with the fiber number and direction, for example `F012_A-to-B`. Unnamed files are useless after one month.
4. Use **analysis software** that matches the events from both traces and calculates the averages.
5. Report the average loss for each splice, and keep both original traces.

**Only one technician?** Use the **loopback method**. At the far end, connect two fibers together with a short jumper. Test the pair from one end. The OTDR sees each splice from both sides in one trace.

## When is it required

| Section | Usual requirement |
| --- | --- |
| Feeder, backbone, long-distance routes | Bidirectional OTDR, every splice checked |
| Distribution and drops | Often one-direction OTDR plus a power meter test |

This is similar in India, the US and Australia. The difference is mostly in the report format.

## Summary

- An OTDR compares backscatter before and after a splice. Different fibers give a wrong reading from one end.
- A "gainer" is not real gain. The same splice shows extra loss from the other end.
- True splice loss = average of the readings from both ends.
- Use the same settings, launch and receive cables, and clear file names.
- Bidirectional testing is standard on feeder and backbone routes.
