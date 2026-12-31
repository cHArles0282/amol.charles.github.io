---
date: 2026-12-07 18:35:27 +0530
title: "Duct Sizing for Fiber: The 40% Fill Rule and Jam Ratio Explained"
excerpt: "How fiber designers choose conduit size, with the 40 percent fill guideline, a fill ratio calculation, and why jam ratio matters with three cables."
categories:
  - "Underground infrastructure"
tags:
  - "conduit fill ratio"
  - "duct sizing"
  - "jam ratio"
  - "fiber conduit design"
  - "40 percent fill"
header:
  overlay_image: /assets/images/posts/007-duct-sizing-for-fiber-the-40-fill-rule-a-photo.jpg
  overlay_filter: 0.55
  teaser: /assets/images/posts/007-duct-sizing-for-fiber-the-40-fill-rule-a-photo.jpg
  og_image: /assets/images/posts/007-duct-sizing-for-fiber-the-40-fill-rule-a-photo.jpg
queue_number: 7
---

Before laying a duct, we must decide its size. If the duct is too small for the cables, the cable gets stuck during pulling. If the duct is too big, we waste money. In this post I will explain the 40% fill rule and the jam ratio. Both are simple calculations.

{% capture steps %}
1. Too small: the cable gets stuck. Too big: money is wasted.
2. Fill = area of all cables ÷ inside area of the duct.
3. 6 cables fill about 38%. This is OK.
4. 7 cables fill about 44%. Take a bigger duct.
5. With 3 cables of the same size, also check the jam ratio.
6. In a bend they can line up side by side and lock.
7. Jam ratio = duct inside diameter ÷ cable diameter.
8. Here the duct is only 33% full, but it can still jam.
9. Keep 3 or more cables under 40% fill. With 3 cables of the same size, stay out of the jam ratio from 2.8 to 3.2. Count the future cables too.
{% endcapture %}
{% include explainer.html name="duct-sizing-40-percent-fill-and-jam-ratio" title="Duct sizing: 40% fill and jam ratio" caption="Why a duct must not be full, and how three cables can jam. 49 seconds, with calm music." text=steps %}

## The 40% fill rule

Fill ratio means: total area of all cables divided by the inside area of the duct.

Most designers take this rule from Chapter 9 of the NEC (National Electrical Code, USA). It allows:

- 53% fill for 1 cable.
- 31% fill for 2 cables.
- 40% fill for 3 or more cables.

Telecom ducts do not always come under the NEC. But 40% is now the normal planning rule in the industry.

Why keep it at 40%? When the fill is more, friction is more and pulling tension is more. Also, there is no space to add a new cable later. In my experience, this rule also gives safety when the drawings are a little wrong. And drawings are wrong many times.

## How to calculate

1. List every cable that will go in the duct. Include future cables also. Take the outside diameter of each cable from the data sheet.
2. Find the area of each cable: π × D² ÷ 4. Add all the areas.
3. Find the inside diameter of the duct. Do not use the nominal size. A 2-inch duct does not have a 2-inch inside diameter.
4. Divide total cable area by duct inside area. If the answer is more than 40%, take a bigger duct, or divide the duct with innerducts.
5. If there are exactly 3 cables of about the same size, check the jam ratio.
6. Check that the bend radius of the biggest cable is OK for the bends on the route.

## Jam ratio

Jamming happens when 3 cables of similar size come side by side in the duct during pulling. It mostly happens at a bend. The cables press against each other and against the duct wall, and the cable stops moving.

The risk depends on this ratio:

**Jam ratio = duct inside diameter ÷ cable outside diameter**

- If the ratio is between about 2.8 and 3.2, there is a high risk of jamming.
- If it is more than 3.2, the cables can move over each other.
- If it is less than 2.8, the 3 cables cannot come side by side at all.

At bends the duct becomes a little oval. So many designers multiply the duct inside diameter by 1.05 before checking.

**Example:** 3 cables of 0.5 inch in a duct with 1.5 inch inside diameter. Ratio = 1.5 ÷ 0.5 = 3.0. This is in the jam zone, even though the fill is only 33%.

## Innerduct and microduct

When a big duct is divided with innerducts, apply the fill rule to each innerduct separately, not to the big duct.

In North America, one fiber cable in a 1.25-inch innerduct is the normal setup. The fill is far below the limit.

In India, the standard is a 40/33 mm PLB HDPE duct (permanently lubricated). One outdoor cable inside it is far below 40% fill. This is one reason why cable blowing works so well in India.

## Summary

Duct sizing takes only 5 minutes of calculation. But it saves a full day of stuck cable, or a route that cannot take an upgrade later. Always do the calculation with future cables included, not only today's cables.
