---
title: "What a QC Reviewer Checks in an OSP Fiber Design Package"
excerpt: "The checklist a quality reviewer runs on an outside plant fiber design before submission: counts, loss budget, splice diagrams, clearances and permits."
categories:
  - "Testing and quality"
tags:
  - "OSP design QC"
  - "fiber design review"
  - "design package checklist"
  - "FTTx design quality"
  - "splice diagram review"
header:
  image: /assets/images/posts/050-what-a-qc-reviewer-checks-in-an-osp-fibe-card.png
  teaser: /assets/images/posts/050-what-a-qc-reviewer-checks-in-an-osp-fibe-card.png
  og_image: /assets/images/posts/050-what-a-qc-reviewer-checks-in-an-osp-fibe-card.png
queue_number: 50
---

In this post I will explain what a QC (quality control) reviewer checks in an OSP (outside plant) fiber design package before it goes to construction.

Mistakes are cheap to fix on a computer screen and very costly to fix on the street. For example: the drawing shows a new terminal on a pole that has no space, the homes are actually fed from the next street, and two of the addresses are empty plots. The crew calls the office, the office calls the designer, and the work stops. A good QC review catches these problems before the drawings leave the office.

{% capture steps %}
1. QC (quality control) finds mistakes before the crew does. They are cheap to fix on the screen and costly to fix at site.
2. All the documents must agree with each other: the route map, the splice diagram, the BOM (bill of materials), the photos and the permits.
3. Counts: every house needs a port. Here there are 9 houses, but only 8 ports.
4. Splitter: not more customers than outputs. Spare ports follow the operator's rule.
5. Loss budget: the farthest house must also pass.
6. Splice diagram: every fiber must go somewhere.
7. Slack: the cable loop must fit in the handhole.
8. Then check these points also: heights on poles and space in ducts, a permit for every road and railway crossing, the title, scale, legend and revision, the survey photos, and a complete BOM.
9. Use the same checklist every time. Most mistakes are simple counts and locations. Good QC needs discipline more than expertise.
{% endcapture %}
{% include explainer.html name="what-a-qc-reviewer-checks" title="What a QC reviewer checks" caption="The main checks on a fiber design before it goes to the crew. 49 seconds, with calm music." text=steps %}

## What is in a design package

A typical package has:

- a **route map**
- **splice diagrams**
- a **BOM** (bill of materials)
- supporting notes like **survey photos** and **permit references**

The reviewer's job is not to redesign. The job is to confirm two things:

1. All the documents **agree with each other** and with the real site.
2. Light will reach **every address** the design says it serves.

## The QC checklist

1. **Counts match.** Every address has a terminal port, every terminal has a splitter output, and the totals on the map, splice sheet and BOM are the same.
2. **Splitter maths.** No splitter has more customers than outputs, and spare ports follow the operator's rule for future growth.
3. **Loss budget.** The worst-case address (usually the farthest) passes with margin at the worst wavelength.
4. **Splice diagrams.** Every cable end goes somewhere, every fiber is accounted for, and colours follow TIA-598 or the cable datasheet.
5. **Slack and closures.** Slack loops fit where they are drawn without breaking the bend radius, and closures can be reached.
6. **Clearances and capacity.** Aerial heights and clearances follow the code (NESC in the US). Underground, duct fill and handhole sizes are checked.
7. **Permits and boundaries.** Railway, highway and private land crossings are marked, and the design stops at the correct boundary.
8. **Drawing standards.** Title block, revision, legend, scale and naming follow the required format.
9. **Field evidence.** Survey photos and notes support the design, especially pole condition and existing structures.
10. **BOM complete.** All hardware, closures, terminals and consumables are listed in the right quantity.

## Mistakes that come again and again

In my experience, a few errors cause most of the rejections:

- Address count does not match port count.
- Terminal drawn on the wrong side of the road because the aerial photo was read wrongly.
- Splitter with more customers assigned than it has outputs.
- Slack loop that cannot fit in its handhole.
- A crossing with no permit reference.

None of these need deep expertise to catch. They only need someone to check carefully.

## What changes by country

| Country | Common build | Where the reviewer spends more time |
| --- | --- | --- |
| US | Aerial on shared utility poles | Make-ready, clearances, pole loading |
| India | Underground along road sides, municipal permissions | Duct route, chamber spacing, permit boundaries |
| Australia | Existing pit and pipe | Pit capacity, duct availability |

The principles are the same everywhere. Only the focus changes.

## Summary

- QC catches mistakes on screen before they become costly on site.
- The reviewer checks that all documents agree and that every address gets enough light.
- Use the same 10-point checklist every time: counts, splitters, loss budget, splices, slack, clearances, permits, drawing standards, field evidence and BOM.
- Most rejections come from simple count and location errors.
- Good QC is about discipline more than expertise.
