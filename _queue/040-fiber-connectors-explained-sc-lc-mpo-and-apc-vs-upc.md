---
title: "Fiber Connectors Explained, SC, LC, MPO and APC vs UPC"
excerpt: "A guide to SC, LC and MPO fiber connectors, the difference between APC and UPC polish, and why the green angled ones matter in FTTH networks."
categories:
  - "Fiber cable and splicing"
tags:
  - "fiber optic connectors"
  - "SC APC connector"
  - "LC connector"
  - "MPO connector"
  - "APC vs UPC"
header:
  image: /assets/images/posts/040-fiber-connectors-explained-sc-lc-mpo-and-card.png
  teaser: /assets/images/posts/040-fiber-connectors-explained-sc-lc-mpo-and-card.png
  og_image: /assets/images/posts/040-fiber-connectors-explained-sc-lc-mpo-and-card.png
queue_number: 40
---

In this post I will explain the common fiber connectors (SC, LC and MPO) and the difference between UPC and APC polish. This is basic knowledge, but connector mistakes cause a lot of unexplained loss in the field.

In my experience, more problems come from connectors than from bad splices. Connectors look similar to each other, and dirt or the wrong polish type cannot be seen with the eye. You find out only when you test.

{% capture steps %}
1. A connector holds the fiber in a small ceramic tube, called a ferrule.
2. Two ferrules are pressed face to face, and light can pass.
3. Three common types. SC has a 2.5 mm ferrule and is used in homes and outdoor panels. LC has a 1.25 mm ferrule and is used in equipment racks. MPO has 12 or 24 fibers and is used in data centres.
4. Blue UPC: flat end. Reflected light goes straight back.
5. Green APC: 8 degree angle. The light does not go back.
6. Return loss: a higher number means less light comes back. UPC has 50 dB or more, and APC has 60 dB or more.
7. Never connect APC to UPC. A gap stays between them.
8. Dirt is a very common problem. Follow three steps: inspect, clean, inspect again.
9. FTTH uses green APC connectors. Never connect green to blue. Inspect, clean and inspect again every time.
{% endcapture %}
{% include explainer.html name="fiber-connectors-explained" title="Fiber connectors: SC, LC, MPO, UPC and APC" caption="How connectors work, and why blue and green must never meet. 46 seconds, with calm music." text=steps %}

## How a connector works

A connector holds the fiber end inside a small ceramic tube called a **ferrule**. Inside an adapter, two ferrules are pressed face to face, so the two fiber cores line up and light can pass.

## The three common connector types

| Connector | Ferrule size | Locking | Where you see it |
| --- | --- | --- | --- |
| SC | 2.5 mm | Push and pull | FTTH terminals, ONTs, outdoor panels |
| LC | 1.25 mm | Small clip, like a phone jack | SFP transceivers, high-density patch panels |
| MPO | One flat ferrule with many fibers | Push and pull, with a key | 12 or 24 fiber ribbon links, data centres |

- **SC (subscriber connector).** Square and strong. Good for field terminals and the customer's ONT (optical network terminal).
- **LC (Lucent connector).** The ferrule is half the size of SC, so double the number of ports fit on one panel. That is why LC is used on most equipment racks and SFP modules.
- **MPO (multi-fiber push-on).** One ferrule holds a full ribbon of 12 or 24 fibers. It is used for parallel optics and ready-made (pre-terminated) cabling.

You may still see older **ST** (twist lock) and **FC** (screw type) connectors on old equipment.

## UPC and APC polish

The end of the ferrule is polished so the two fiber cores touch each other directly. This is called physical contact. There are two common polish types.

**UPC (ultra physical contact)**
- The end face is flat, with a very small curve.
- Loss is low, but light that reflects at the joint goes straight back toward the laser.
- On single-mode fiber, UPC connectors are **blue**.

**APC (angled physical contact)**
- The end face is polished at an angle of **8 degrees**.
- Reflected light goes into the cladding and is lost. It does not go back down the core.
- On single-mode fiber, APC connectors are **green**.

**Return loss** tells us how little light comes back from the joint. A higher number is better.

| Polish | Typical return loss |
| --- | --- |
| UPC | 50 dB or better |
| APC | 60 dB or better |

## Why FTTH uses green APC connectors

Some systems are more sensitive to reflection than others. A PON (passive optical network) for FTTH has long links with no amplifier. Some PON designs also carry an analog video signal (RF video overlay). Light reflected back into the laser creates noise, and in analog video it shows as disturbance on the TV picture.

That is why FTTH networks in India, the US and Australia use green APC connectors from the OLT side right up to the customer. If even one blue UPC connector is in that path, it can spoil the return loss for every customer behind it.

**Never connect APC to UPC.** The angled face meets the flat face only at one edge. This leaves an air gap, which gives high loss and can even damage the ferrule. Adapters are colour coded to stop this, but people still force them.

## Clean and inspect every time

The fiber core is smaller than a grain of sand. Even one small dust particle can block a lot of light. Follow these steps every time you connect:

1. Inspect the end face with a fiber scope.
2. Clean it with a click cleaner or a lint-free wipe.
3. Inspect again before you plug it in.

Most "bad connectors" I have seen were only dirty connectors.

## Summary

- SC is big and strong (field and ONT). LC is small (equipment and dense panels). MPO carries 12 or 24 fibers in one ferrule.
- Blue means UPC. Green means APC with an 8 degree angle.
- FTTH networks use APC because reflection disturbs PON lasers and RF video.
- Never mate APC with UPC.
- Inspect, clean and inspect again before every connection.
