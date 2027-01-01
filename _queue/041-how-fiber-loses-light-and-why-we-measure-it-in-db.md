---
title: "How Fiber Loses Light and Why We Measure It in dB"
excerpt: "A plain-English guide to fiber attenuation, decibels, dBm and why 1550 nm travels further than 1310 nm, written for new FTTx designers and technicians."
categories:
  - "Testing and quality"
tags:
  - "fiber attenuation"
  - "decibel"
  - "dBm vs dB"
  - "optical loss"
  - "single-mode fiber"
header:
  overlay_image: /assets/images/posts/041-how-fiber-loses-light-and-why-we-measure-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/041-how-fiber-loses-light-and-why-we-measure-photo.jpg
  og_image: /assets/images/posts/041-how-fiber-loses-light-and-why-we-measure-photo.jpg
queue_number: 41
---

In this post I will explain how light is lost inside fiber, and why we use decibels (dB) to measure it. New people often hear readings like "minus 23.4 at the terminal" and get confused. Is minus good or bad? After this post, these numbers will be easy to understand.

The basic idea is simple. Light goes in at one end. Less light comes out at the other end. We write the difference in dB. Once you understand this, OTDR (optical time domain reflectometer) traces, loss budgets and test sheets become easy to read.

{% capture steps %}
1. Light goes in at one end, and less light comes out.
2. Scattering: tiny changes in the glass throw light around. This is the biggest loss in normal fiber.
3. Absorption: water inside the glass takes some light. Modern fiber has very little of this problem.
4. Bending: in a tight bend, the light leaks out.
5. The loss also depends on the wavelength of the light. It is about 0.35 dB per km at 1310 nm and 0.2 dB per km at 1550 nm, so light at 1550 nm goes farther.
6. We measure loss in dB (decibels). At 3 dB, half of the light is gone. At 10 dB, 10% is left, and at 20 dB, only 1% is left.
7. DB is easy to use. You just add the losses: 10 km of fiber (3.5 dB), 6 splices (0.6 dB) and 2 connectors (0.6 dB) make 4.7 dB.
8. DBm is a level. dB is the difference between two levels. If the source gives −2 dBm and the meter reads −20 dBm, the loss is 18 dB.
9. Scattering, absorption and bending take the light. 3 dB less means half of the light is gone. If only 1550 nm is bad, look for a tight bend.
{% endcapture %}
{% include explainer.html name="how-fiber-loses-light" title="How fiber loses light" caption="Scattering, absorption and bending, and how we count the loss in dB. 56 seconds, with calm music." text=steps %}

## Why fiber loses light

Glass fiber is very clear, but not perfect. Light is lost in three main ways.

**1. Scattering**
- Very small changes inside the glass send a little light in all directions.
- This is called Rayleigh scattering. It is the biggest loss in modern single-mode fiber.
- Longer wavelengths scatter less.

This is why standard single-mode fiber (ITU-T G.652) has these typical losses:

| Wavelength | Typical loss |
| --- | --- |
| 1310 nm | about 0.35 dB per km |
| 1550 nm | about 0.2 dB per km |

**2. Absorption**
- Impurities in the glass absorb light at some wavelengths. Water is the main one.
- Old fiber had a high loss around 1383 nm because of water. Modern "low water peak" fiber has mostly removed this problem.

**3. Bending**
- If the fiber is bent too tightly, light hits the core edge at a steep angle and leaks out.
- Bend loss is also higher at longer wavelengths.


<figure>
  <img src="{{ "/assets/images/posts/041-how-fiber-loses-light-and-why-we-measure-diagram.jpg" | relative_url }}" alt="Diagram: How Fiber Loses Light and Why We Measure It in dB">
  <figcaption>How Fiber Loses Light and Why We Measure It in dB</figcaption>
</figure>

## What is a decibel

A decibel is not an amount of light. It is a **ratio** between output power and input power, on a log scale:

```
Loss (dB) = 10 × log10 (input power ÷ output power)
```

You do not need to calculate the log every time. Just remember this table:

| Loss in dB | Power left at the end |
| --- | --- |
| 0 dB | 100% |
| 1 dB | about 79% |
| 3 dB | about 50% |
| 10 dB | 10% |
| 20 dB | 1% |
| 30 dB | 0.1% |

The big advantage of dB is that **losses simply add**. Fiber loss, splice loss, connector loss and splitter loss are all in dB, so you just add them. You can do it on paper at site.

**Example:** 10 km of fiber at 1310 nm (3.5 dB) + 6 splices at 0.1 dB (0.6 dB) + 2 connectors at 0.3 dB (0.6 dB) = **4.7 dB** total.

## dB and dBm are different

This is where the minus sign comes from.

- A power meter shows **dBm**. This is power compared with a fixed value of 1 milliwatt (mW).
- 0 dBm = 1 mW
- −3 dBm = 0.5 mW
- −30 dBm = 0.001 mW (1 microwatt)

So −23.4 dBm does not mean "negative light". It means a small but normal amount of power, which is fine for an ONT.

The rule I tell every new tester:

> **dBm is a level. dB is a difference.**

If you subtract one dBm reading from another, the answer is a loss in dB. For example, source = −2 dBm and meter at far end = −20 dBm, so link loss = 18 dB. Mixing up dB and dBm is the most common mistake on test sheets.

## Why we test at more than one wavelength

Loss changes with wavelength, so one reading does not tell the full story. Most access networks are tested at **1310 nm and 1550 nm**, and sometimes also at **1625 nm**.

If a link passes at 1310 nm but fails at 1550 nm, there is almost always a tight bend somewhere. Bends affect the longer wavelength much more.

The physics is the same in India, the US and Australia. What changes is the paperwork: each operator's acceptance specification decides which wavelengths to test and what the pass limit is.

## Summary

- Fiber loses light by scattering, absorption and bending.
- Typical single-mode loss is about 0.35 dB/km at 1310 nm and 0.2 dB/km at 1550 nm.
- dB is a ratio. 3 dB means half the power is lost, 10 dB means only 10% is left.
- Losses in dB can be added directly.
- dBm is a power level compared with 1 mW. dB is the difference between two levels.
- Test at 1310 and 1550 nm. A failure only at 1550 nm usually means a bend.
