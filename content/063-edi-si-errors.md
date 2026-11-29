---
id: 63
title: "EDI Shipping Instruction Errors: Why Data Gets Lost Between Your System and the Carrier"
slug: edi-shipping-instruction-errors
category: Freight Tech & CargoWise
excerpt: "Electronic shipping instructions sometimes arrive at the carrier with missing or garbled fields. Why EDI messages fail, and how validation and exception dashboards catch problems early."
tags: [EDI, shipping instructions, IFTMIN, X12 304, carrier integration, data quality]
carousel:
  - h: "Sent by EDI. Arrived incomplete."
    b: "Why shipping instructions lose data between forwarder systems and carrier portals."
  - h: "How it works"
    b: "Forwarder systems send SIs to carriers as structured messages, such as EDIFACT IFTMIN or ANSI X12 304."
  - h: "What goes wrong"
    list: ["Fields too long, so text is cut", "Special characters rejected", "Codes not mapped (ports, packages)", "Messages rejected without anyone noticing"]
  - h: "The result"
    list: ["Draft BL missing details", "Wrong package counts", "Missing marks or remarks", "Late SI, rolled cargo"]
  - h: "Validate before sending"
    list: ["Check required fields", "Check field lengths", "Use standard code lists", "Flag free text that may be cut"]
  - h: "Watch the acknowledgements"
    b: "Every message should get an acknowledgement. No acknowledgement = an exception to investigate."
  - h: "Build an exception dashboard"
    ordered: true
    list: ["Sent, accepted, rejected per SI", "Alerts for rejections", "Draft BL vs SI comparison", "Root-cause log"]
  - h: "Trust the EDI. Verify the result."
    b: "Save this for your ops and IT teams. Follow for more freight tech insights."
caption: |
  The shipping instruction was sent by EDI, but the carrier's draft BL is missing half the details. 🔌

  EDI messages fail because of field lengths, special characters, unmapped codes and silent rejections.

  Validate before sending, watch acknowledgements and compare draft BLs against what you sent.

  #EDI #freightforwarding #logisticstech #shipping #dataquality
---

Electronic data interchange (EDI) between forwarders and ocean carriers is supposed to remove retyping errors. Shipping instructions created in the forwarder's system are sent electronically to the carrier, and the carrier produces the bill of lading from that data. In theory, what you send is what you get.

In practice, data is often lost, truncated or rejected along the way, and the problem is only discovered when the draft BL arrives with missing details, or doesn't arrive at all.

## How Shipping Instruction EDI Works

Shipping instructions are typically sent as structured messages, such as:

- **EDIFACT IFTMIN** (instruction message), widely used internationally
- **ANSI X12 304** (shipping instructions), common in North American systems
- Carrier-specific **APIs** or portal integrations, increasingly common

The carrier's system receives the message, validates it and loads it into its booking. It then sends back an **acknowledgement** or status message, and eventually a draft BL.

## What Goes Wrong

**Field length limits.** EDI standards and carrier systems limit how many characters a field can hold. A long cargo description, address or marks and numbers field can be cut off without warning.

**Special characters.** Some characters, such as certain accents, symbols or line breaks, may be rejected or converted incorrectly.

**Unmapped codes.** Package types, port codes, container types and other coded values must match the code lists used by the carrier. A code that isn't mapped may be dropped or replaced with a default.

**Missing required fields.** If the carrier requires a field the forwarder system didn't populate, the message may be rejected.

**Silent rejections.** A message is rejected by the carrier, but the rejection message doesn't reach the operator, or isn't noticed. The team believes the SI was sent; the carrier hasn't received a valid one.

**Version differences.** Carriers may use different versions or implementations of the same standard, with slightly different rules.

## The Result

- **Draft BLs with missing information**, such as incomplete descriptions, wrong package counts or missing notify parties
- **Late SIs**, missing the cutoff because nobody noticed the rejection, leading to rolled cargo or late fees
- **Amendments** after BL issue
- **LC discrepancies** when BL data doesn't match the LC requirements

## Validate Before Sending

Build validation into the process before messages go out:

1. **Required fields** are populated for each carrier
2. **Field lengths** are within limits, with warnings when text may be cut
3. **Codes** use the standard or carrier-specific code lists
4. **Characters** are within the accepted set
5. **Consistency checks**, such as package counts and weights matching container totals

Many forwarding systems allow rules like these to be configured, so errors are caught before transmission.

## Watch the Acknowledgements

Every EDI message should receive an acknowledgement. Monitor them:

- **Accepted**: the carrier has loaded the SI
- **Rejected**: the SI needs fixing and resending
- **No response**: investigate, because the message may not have been delivered

## Compare the Draft BL

When the draft BL arrives, compare it to the SI. Automated comparison tools, or at least a structured checklist, catch differences in descriptions, parties, weights and counts.

## Build an Exception Dashboard

A simple dashboard showing every SI sent in the last few days, with status (sent, accepted, rejected, no response) and draft BL received, lets the team focus on problems instead of checking everything manually.

## Keep a Root-Cause Log

Log every EDI failure by carrier, field and cause. Common patterns, such as one carrier always truncating descriptions or one code always failing, can be fixed permanently by adjusting mappings or data entry standards, often in cooperation with the carrier's EDI team.

## Work With the Carrier's EDI Team

Carriers usually have integration or e-commerce teams who can explain their specific limits, code lists and validation rules. When failures repeat, a short call with them often resolves the cause faster than internal trial and error. Ask for their implementation guide and keep it with your mapping documentation.

Keep your mappings documented and version-controlled too.

## SOP Tip

Set an alert for any SI without a carrier acceptance within one hour of sending. Most silent failures are caught that day, while there's still time before cutoff.

EDI removes typing, not errors. A validation step before sending and an exception check after are what make it reliable.
