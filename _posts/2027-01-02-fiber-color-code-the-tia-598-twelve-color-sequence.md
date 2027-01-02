---
date: 2027-01-02 15:40:46 +0530
title: "Fiber Color Code, the TIA-598 Twelve Color Sequence"
excerpt: "Learn the standard 12-color order for fibers and buffer tubes under TIA-598, how to find fiber number 87 in a cable, and where the code varies."
categories:
  - "Fiber cable and splicing"
tags:
  - "fiber color code"
  - "TIA-598"
  - "buffer tube colors"
  - "fiber optic color sequence"
  - "fiber identification"
header:
  overlay_image: /assets/images/posts/033-fiber-color-code-the-tia-598-twelve-colo-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/033-fiber-color-code-the-tia-598-twelve-colo-photo.jpg
  og_image: /assets/images/posts/033-fiber-color-code-the-tia-598-twelve-colo-photo.jpg
queue_number: 33
---

When you open a splice closure, the first thing you see is colour. Twelve tubes come out of the cable, each a different colour. Inside each tube are twelve thin fibers in the same twelve colours again. A splicer can find fiber number 87 in a 144-fiber cable in a few seconds without any label, because the colour order is fixed.

In my experience, this is the most useful thing a new designer can memorise. Splice diagrams, test reports and as-built records all expect you to know it. In this post I will explain the colour code and how to find any fiber by its number.

{% capture steps %}
1. Each fiber has a colour, in a fixed order called TIA-598: blue, orange, green, brown, slate, white, red, black, yellow, violet, rose, aqua.
2. The tubes in the cable have the same 12 colours. 12 tubes with 12 fibers each make 144 fibers.
3. Example: find fiber number 87.
4. Take away 1, then divide by 12. 87 − 1 = 86, and 86 ÷ 12 = 7, remainder 2.
5. The tube is 7 + 1 = 8. Tube 8 is black.
6. The fiber is 2 + 1 = 3. Fiber 3 is green.
7. But not every country uses this order. It is the North American standard, and also common in Australia and much of Asia. Some Indian and European cables differ.
8. Learn the 12 colours in order. Tube colour first, then fiber colour. If you are not sure, check the cable data sheet.
{% endcapture %}
{% include explainer.html name="fiber-colour-code" title="The 12 colours of fiber" caption="The colour order, and how to find fiber number 87 in a cable. 40 seconds, with calm music." text=steps %}

## The twelve colours

This order comes from TIA-598, the North American standard for fiber colour coding. The same order is used for fibers and for tubes.

| Position | Colour |
|---|---|
| 1 | Blue |
| 2 | Orange |
| 3 | Green |
| 4 | Brown |
| 5 | Slate (grey) |
| 6 | White |
| 7 | Red |
| 8 | Black |
| 9 | Yellow |
| 10 | Violet |
| 11 | Rose (light pink) |
| 12 | Aqua |

Most technicians remember it with a sentence, for example: "**B**ig **O**range **G**orillas **B**ite **S**mall **W**hite **R**abbits **B**ut **Y**ellow **V**iolets **R**eally **A**ttract." Any sentence is OK, as long as the first letters stay in order.

Slate is just grey, and rose is a light pink. These two confuse people in low light.

## How to find a fiber by its number

Fibers are numbered by tube colour first, then fiber colour.

- Tube 1 is blue and has fibers 1 to 12.
- Tube 2 is orange and has fibers 13 to 24.
- And so on.

To find any fiber:

1. Subtract 1 from the fiber number.
2. Divide by 12.
3. Tube = quotient + 1.
4. Fiber position = remainder + 1.

**Example: fiber 87.**

- 87 − 1 = 86.
- 86 ÷ 12 = 7, remainder 2.
- Tube = 7 + 1 = 8, which is **black**.
- Fiber = 2 + 1 = 3, which is **green**.

So fiber 87 is the green fiber in the black tube.

Cables with more than 12 tubes repeat the same colours with a mark, normally a black dashed stripe or ring on tubes 13 to 24. Tubes with 24 fibers mark fibers 13 to 24 in the same way.

## Ribbon cables

In ribbon cable, each ribbon of 12 fibers follows the same colour order from one edge to the other. The ribbon itself has a printed number or a colour stripe to show which ribbon it is. The rule is the same: ribbon number first, then fiber colour inside the ribbon.

## Where practice is different

TIA-598 is a North American standard. The same 12-colour order is also common in Australia and much of Asia. But it is not used everywhere. Some European and Indian manufacturers supply cables with a different order, for example starting with red. On any project where I am not sure, I treat the cable data sheet as the only correct reference.

The same colours are also used on connectors and cable jackets, but with a different meaning. A yellow jacket means single-mode fiber, not fiber number 9.

## Summary

The colour code looks simple on paper, but it saves hours at site. Learn the 12 colours, practise the tube and remainder calculation, and always confirm the colour order for cables from outside North America.
