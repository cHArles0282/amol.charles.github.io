---
title: "Fiber Splice Loss vs Connector Loss and What Counts as Bad"
excerpt: "Typical fusion splice, mechanical splice and connector loss values, how each loss happens, and the thresholds that tell you when a result needs fixing."
categories:
  - "Testing and quality"
tags:
  - "splice loss"
  - "connector loss"
  - "fusion splicing"
  - "insertion loss"
  - "return loss"
header:
  image: /assets/images/posts/045-fiber-splice-loss-vs-connector-loss-and--card.png
  teaser: /assets/images/posts/045-fiber-splice-loss-vs-connector-loss-and--card.png
  og_image: /assets/images/posts/045-fiber-splice-loss-vs-connector-loss-and--card.png
queue_number: 45
---

In this post I will explain the difference between splice loss and connector loss, the normal values for each, and when a result should be called bad.

A splice and a connector both join two fibers end to end. The difference is that a splice is permanent. It is made once. A connector is made to be plugged and unplugged many times. That convenience costs some light.

{% capture steps %}
1. A splice is permanent. A connector can be unplugged.
2. Common reasons for loss at a splice: the cores are not in line, a bad cut, or dirt.
3. A connector can also have these three problems: an air gap, a scratch, or dirt.
4. Remember these values. Fusion splice: good is 0.02 to 0.05 dB, bad is over 0.1 dB. Mechanical splice: good is 0.1 to 0.3 dB, bad is over 0.5 dB. Connector pair: good is 0.2 to 0.3 dB, bad is over 0.5 dB.
5. A spike at a fusion splice means a gap or a crack. Splice it again.
6. The splicing machine shows only an estimate. The average of the OTDR readings from both ends is the final value.
7. High reading at a connector? Do not replace it first. Inspect it, clean it and test again. Replace it only if it is clean and still bad. Most bad connectors are only dirty.
8. A fusion splice should have 0.1 dB or less, and no spike. For a connector pair, plan 0.5 dB. Inspect and clean before you replace.
{% endcapture %}
{% include explainer.html name="splice-loss-vs-connector-loss" title="Splice loss and connector loss" caption="Why each joint loses light, and which values are good or bad. 45 seconds, with calm music." text=steps %}

## How the loss happens

**Fusion splice**
- The two fiber ends are cleaved (cut flat) and melted together with an electric arc.
- Loss comes from: cores not lined up, a bad cleave, dirt, or two fibers with different mode field diameter (MFD).

**Mechanical splice**
- The two ends are held together in a small groove with index-matching gel.
- It is faster to make, but the loss is higher than a fusion splice.

**Connector**
- Two polished ferrules are pressed against each other.
- Loss comes from: an air gap, dirt on the end face, a scratched ferrule, or cores that are slightly offset.
- The end faces are open every time the connector is unplugged, so **dirt is the most common cause**.

## Typical values

| Joint type | Good result | Planning value | Treated as bad |
| --- | --- | --- | --- |
| Fusion splice | 0.02 to 0.05 dB | 0.1 dB | More than 0.1 dB, or any reflection |
| Mechanical splice | 0.1 to 0.3 dB | 0.3 dB | More than 0.5 dB |
| Mated connector pair | 0.2 to 0.3 dB | 0.5 dB | More than 0.5 to 0.75 dB |

Connectors have one more specification called **return loss**. It tells how little light is reflected back toward the source. A higher number is better.

| Connector | Typical return loss |
| --- | --- |
| UPC (ultra physical contact, blue) | 50 dB or better |
| APC (angled physical contact, green, 8 degree) | 60 dB or better |

This is why APC is used in PON (passive optical network) systems. Reflection disturbs the lasers.

## When is a splice bad

Check two things:

1. **The loss value.** Take the average of the OTDR (optical time domain reflectometer) readings from both ends. The most common pass limit is **0.1 dB**.
2. **Reflection.** A good fusion splice shows **no reflection** on the OTDR. If you see a spike at a splice point, there is an air gap or a crack. Redo the splice, even if the loss number looks fine.

The loss shown on the splicing machine screen is only an **estimate**. The machine calculates it from a camera picture of the fiber. It catches big mistakes, but the OTDR result is the final answer.

## When is a connector bad

If a connector reading is high, do not replace it first. Follow this order:

1. Inspect the end face with a scope.
2. Clean it.
3. Inspect and test again.
4. Only if it is clean and still reads high, suspect a damaged ferrule or adapter sleeve.

In my experience, most bad connectors are just dirty connectors.

## Different design habits

The pass values above are almost the same everywhere. What changes is how many connectors are used.

- In the US, drop terminals with ready-made (pre-connectorised) ports are common. The customer path has more connectors and fewer splices.
- In India and Australia, many builds splice the drop cable instead. This gives lower and more stable loss, but takes more time on site.

Both methods are fine, as long as the loss budget includes them correctly.

## Summary

- A splice is permanent. A connector can be unplugged, but it costs more loss.
- Fusion splice: good result 0.02 to 0.05 dB, planning value 0.1 dB.
- Connector pair: good result 0.2 to 0.3 dB, planning value 0.5 dB.
- Any reflection at a fusion splice means redo it.
- The splicer screen value is only an estimate. Trust the OTDR average from both ends.
- For a high connector reading, inspect and clean first.
