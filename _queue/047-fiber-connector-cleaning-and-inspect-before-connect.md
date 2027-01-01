---
title: "Fiber Connector Cleaning and Inspect-Before-Connect"
excerpt: "Why a dirty connector is the most common fiber fault, the inspect-clean-inspect routine, and the IEC zones that decide whether an end face is clean."
categories:
  - "Testing and quality"
tags:
  - "fiber connector cleaning"
  - "fiber inspection"
  - "inspect before connect"
  - "IEC 61300-3-35"
  - "dirty connector"
header:
  image: /assets/images/posts/047-fiber-connector-cleaning-and-inspect-bef-card.png
  teaser: /assets/images/posts/047-fiber-connector-cleaning-and-inspect-bef-card.png
  og_image: /assets/images/posts/047-fiber-connector-cleaning-and-inspect-bef-card.png
queue_number: 47
---

In this post I will explain why connector cleaning is so important, and the simple "inspect before connect" routine that every technician should follow.

Ask any experienced fiber engineer what the most common fault is. The answer is not a cable break. It is **dirt** on the connector end face. Many times a fault is chased for two days with an OTDR, and in the end the problem is a dirty connector that nobody looked at.

{% capture steps %}
1. Light passes through a core of only 9 microns.
2. One dust particle can be bigger than the core.
3. Dirt also keeps a gap between the two connectors.
4. And dirt moves. Now both connectors are dirty.
5. Inspect the end with a fiber scope. Even a connector with a cap can be dirty.
6. Dry clean: wipe in one direction only. Do not rub back and forth.
7. Inspect again. Still dirty? Use a little IPA (isopropyl alcohol), then dry it.
8. Check inside the port also. Most dirt is there.
9. The centre must be the cleanest. On the core, almost no marks are allowed. On the cladding, small scratches are OK. On the glue ring, marks are mostly OK. In the contact area, few marks are allowed.
10. Three things you should not do: use canned air, leave ports open without a cap, or join green APC to blue UPC.
11. Inspect, clean, inspect again, then connect. Clean the plug and the port. A scope costs less than one more site visit.
{% endcapture %}
{% include explainer.html name="fiber-connector-cleaning" title="Clean before you connect" caption="Why dust is a big problem, and the steps to inspect and clean a connector. 56 seconds, with calm music." text=steps %}

## Why small dirt is a big problem

- The core of single-mode fiber is only about **9 micrometres** wide. A human hair is about 70 to 100 micrometres.
- All the light passes through this tiny core.
- One dust particle is often **bigger than the core**.

Dirt on the end face can:

1. Block the light.
2. Scatter the light.
3. Hold the two ferrules apart and create an air gap.

Oil from your finger spreads into a thin film and causes the same problems.

Two more things make it worse:

- **Dirt transfers.** If you connect a clean connector to a dirty one, now you have two dirty connectors.
- **Dirt can burn in.** With high optical power, a trapped particle can burn into the glass and leave a permanent pit. Then cleaning will not help.

## The inspect before connect routine

This routine takes five minutes to learn:

1. **Inspect** the end face with a fiber scope or video probe. Do not assume a connector with a dust cap is clean. Caps also leave dirt.
2. If it fails, **dry clean** with a click cleaner or a fresh lint-free wipe. Wipe in one direction only.
3. **Inspect again.**
4. If it still fails, **wet clean**: put a little reagent-grade isopropyl alcohol (IPA) on a wipe, clean, and then dry immediately on a clean part of the wipe.
5. **Inspect again.** Connect only when it passes.
6. **Inspect the port (female side) too.** Use a probe with a bulkhead tip to look inside the adapter. Most dirt in cabinets is inside the ports.
7. **Put caps back** on every port you leave open.

**Do not use canned air.** It can leave propellant on the end face and only moves the dust to another place.

## What "clean" means

Most of the industry uses the pass/fail rules from **IEC 61300-3-35**. The end face is divided into zones:

| Zone | Rule |
| --- | --- |
| Core | Strictest. Almost no defects allowed |
| Cladding | Some small scratches allowed |
| Adhesive ring | Defects mostly allowed |
| Contact area | Limited defects allowed |

Modern probes check these rules automatically and show a green PASS or red FAIL. This stops most arguments on site.

## Do not mix APC and UPC

- UPC (ultra physical contact) connectors are polished flat and are usually blue.
- APC (angled physical contact) connectors are polished at 8 degrees and are usually green. They are standard in PON networks.

Never connect APC to UPC. It damages both connectors, and no amount of cleaning will fix the loss.

## Dust and climate

In hot and dusty areas, like many parts of India in the dry season, outdoor cabinets collect fine dust quickly. So the cleaning routine is needed more often there. The procedure itself is the same in India, the US and Australia. What matters most is that the team has a working scope in the van and uses it every time.

## Summary

- Dirt on the end face is the most common fiber fault.
- The single-mode core is only 9 micrometres. One dust particle can block it.
- Follow inspect, clean, inspect again, then connect. Check the port side too.
- Dry clean first. Use IPA only if needed. Never use canned air.
- IEC 61300-3-35 defines what "clean" means. Most probes check it automatically.
- A fiber scope costs less than one repeat site visit.
