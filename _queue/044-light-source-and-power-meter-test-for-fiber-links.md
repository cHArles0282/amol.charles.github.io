---
title: "Light Source and Power Meter Test for Fiber Links"
excerpt: "The simplest end-to-end fiber test: referencing, the one-jumper method, a step-by-step procedure, and the mistakes that produce wrong loss figures."
categories:
  - "Testing and quality"
tags:
  - "optical power meter"
  - "light source test"
  - "insertion loss test"
  - "OLTS"
  - "fiber acceptance testing"
header:
  overlay_image: /assets/images/posts/044-light-source-and-power-meter-test-for-fi-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/044-light-source-and-power-meter-test-for-fi-photo.jpg
  og_image: /assets/images/posts/044-light-source-and-power-meter-test-for-fi-photo.jpg
queue_number: 44
---

In this post I will explain the light source and power meter test, also called the LSPM test. It is the simplest fiber test, and also the most honest one.

The setup is simple. One technician stands at one end of the cable with a light source (a laser in a box). The other technician stands at the far end with a power meter. They talk on the phone, test one fiber, write the reading, and move to the next fiber.

An OTDR (optical time domain reflectometer) calculates loss from backscatter. The power meter does not calculate anything. It puts a known amount of light in one end and measures what comes out at the other end. The difference is the **insertion loss** of the link. This is the number the loss budget predicted, and it is the number the equipment cares about.

{% capture steps %}
1. One person sends light. The other person measures it.
2. First clean every connector, and your test jumpers also.
3. Use the same wavelength on both instruments, and wait a few minutes until the source is stable.
4. Set the reference: join them with one short jumper, and set zero. Now zero means that nothing is lost.
5. Do not take this jumper out of the source after that.
6. Now add the link. The meter shows the loss of the link.
7. This way, both end connectors are also in the result. This is called the one-jumper method.
8. Test at two wavelengths and compare with the loss budget. Example for 10 km of fiber, 6 splices and 2 connectors: 4.7 dB at 1310 nm (budget 5.1 dB) and 3.2 dB at 1550 nm (budget 3.6 dB). Both pass.
9. Three mistakes to avoid: two instruments on different wavelengths, a green APC connector joined to a blue UPC, and dBm written on the sheet in place of dB.
10. Set the reference first, then leave that jumper in. The reading must be lower than the loss budget. The OTDR shows where the problem is, and the meter shows how much light is lost.
{% endcapture %}
{% include explainer.html name="light-source-and-power-meter-test" title="Light source and power meter test" caption="The simplest end to end fiber test, step by step. 58 seconds, with calm music." text=steps %}

## What is a reference

We do not know the exact power of the source, so first we measure it. This is called **setting the reference**:

1. Connect the source to the meter with a short test jumper.
2. Tell the meter that this reading is zero (set reference).
3. Now put the link between the jumper and the meter. The meter will show the loss of the link in dB.

An instrument that does this from both ends together is called an **OLTS (optical loss test set)**.


<figure>
  <img src="{{ "/assets/images/posts/044-light-source-and-power-meter-test-for-fi-diagram.jpg" | relative_url }}" alt="Diagram: Light Source and Power Meter Test for Fiber Links">
  <figcaption>Light Source and Power Meter Test for Fiber Links</figcaption>
</figure>

## Test procedure step by step

1. Inspect and clean every connector that will be connected, including your own test jumpers.
2. Switch on the source and wait a few minutes so it becomes stable. Set the **same wavelength** on the source and the meter.
3. Connect the source to the meter with one test jumper and set the reference to zero.
4. **Do not remove that jumper from the source** until the full test is finished.
5. Connect the jumper to the link. At the far end, connect the meter with a second jumper.
6. Note the loss at each required wavelength, usually 1310 nm and 1550 nm. Test in both directions if the specification asks for it.
7. Compare each result with the loss budget. Mark any fiber that is close to the limit.

## Why the one-jumper reference is used

The method above is called the **one-jumper reference method**. It is preferred for a good reason:

- The reference is taken with only one connection.
- So when the link is added, **both end connectors of the link** are included in the reading.

Two-jumper and three-jumper reference methods remove one or both end connectors from the result. The link then looks better than it really is. The operator's acceptance document usually says which method to use. If you use a different method, your results cannot be compared.

## Common mistakes on test sheets

1. **Wrong wavelength on one instrument.** The meter still shows a number, so nobody notices.
2. **Connecting APC (green) to UPC (blue).** This gives high loss and can damage both end faces.
3. **Writing dBm instead of dB.** This happens when the technician forgets to set the reference. dBm is a power level, dB is a loss.
4. **Comparing the 1550 nm result with the 1310 nm limit.** This is an office mistake, not a field mistake.

## Quick test at the customer end

For drop cables, many operators in the US and in India use a simpler check: one power reading in dBm at the customer's ONT (optical network terminal), compared with a minimum level. It is fast and good for high-volume work. But it is not a replacement for a proper referenced insertion loss test on feeder and distribution cables.

## Summary

- The LSPM test puts known light in one end and measures what comes out of the other end.
- Always set a reference first, and do not disturb the source jumper after that.
- The one-jumper reference method includes both end connectors, so it gives the true loss.
- Use the same wavelength on both instruments, and test at 1310 nm and 1550 nm.
- Do not mix dB and dBm, and do not connect APC to UPC.
- OTDR finds where the problems are. The power meter confirms the real loss.
