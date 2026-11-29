---
id: 72
title: "ERP and Forwarding TMS Integration: Ending Double Data Entry"
slug: erp-tms-integration-freight
category: Freight Tech & CargoWise
excerpt: "When purchase orders live in SAP, Oracle or Dynamics and shipments live in CargoWise, people re-key data between them. How integration removes the errors and the effort."
tags: [ERP integration, TMS, API, EDI, SAP, Dynamics AX, CargoWise]
carousel:
  - h: "Typed twice. Wrong once."
    b: "Why re-keying data between ERP and freight systems causes errors, and how integration fixes it."
  - h: "Two systems, one shipment"
    b: "ERP holds orders, products and invoices. The forwarding TMS holds bookings, milestones and documents."
  - h: "What gets re-keyed"
    list: ["PO and line details", "Product descriptions and HS codes", "Shipment milestones", "Freight costs and invoices"]
  - h: "The cost"
    list: ["Typing errors in documents", "Delays waiting for data", "Mismatched records", "Hours of low-value work"]
  - h: "Integration options"
    list: ["EDI messages (e.g. orders, status)", "APIs for real-time exchange", "Middleware / iPaaS platforms", "Flat-file transfers (simplest)"]
  - h: "What to connect first"
    ordered: true
    list: ["POs → shipment bookings", "Milestones → ERP", "Freight costs → ERP accruals", "Invoices ↔ accounts payable"]
  - h: "Get the data right"
    b: "Agree master data first: product codes, party codes, units and references must match in both systems."
  - h: "Enter once. Use everywhere."
    b: "Save this for your systems roadmap. Follow for more freight tech insights."
caption: |
  The PO is in the ERP. The shipment is in the freight system. Someone types the data in twice. ⌨️

  Re-keying causes errors, delays and wasted hours. Integration via EDI, APIs or middleware moves data automatically.

  Start with POs to bookings and milestones back to ERP, and fix master data first.

  #ERP #integration #freightforwarding #logisticstech #automation
---

In most trading companies and manufacturers, orders, products and finance live in an **ERP** such as SAP, Oracle or Microsoft Dynamics. Shipments, bookings, documents and milestones live in a **forwarding or transport management system (TMS)**, such as CargoWise One, either at the forwarder or in-house.

Between the two sits a person with two screens, copying purchase order numbers, product descriptions, quantities and weights from one system to the other, then copying shipment dates and freight costs back again.

## What Gets Re-Keyed

Typical double entry includes:

- **Purchase orders** and line items: supplier, products, quantities and delivery dates
- **Product data**: descriptions, HS codes, weights and dimensions
- **Shipment details**: bookings, container numbers and vessel information
- **Milestones**: shipped, departed, arrived and delivered dates
- **Freight costs** and **invoices**

## The Cost of Double Entry

**Errors.** Every manual transfer is a chance for a typing mistake: a wrong quantity on the packing list, a wrong HS code on the invoice, a wrong PO reference that stops the invoice being matched.

**Delays.** Shipments wait for someone to enter data. Finance waits for milestone dates to recognise revenue or accrue costs.

**Mismatched records.** The ERP says one thing, the TMS another. Reconciling them takes more time.

**Wasted skill.** Experienced staff spend hours on copying instead of managing exceptions and customers.

## Integration Options

**EDI.** Standard message formats, such as EDIFACT or ANSI X12, exchange orders, shipment status and invoices. EDI is mature and widely supported, and well suited to high-volume, structured exchanges.

**APIs.** Application programming interfaces allow systems to exchange data in real time. Many modern ERPs and TMSs offer APIs for orders, shipments and tracking events.

**Middleware or integration platforms (iPaaS).** Tools that sit between systems, transforming and routing data. They are useful when connecting several systems or partners.

**Flat-file transfers.** Scheduled exchange of files, such as CSV or XML, through secure file transfer. Simple and often a good starting point.

The right option depends on volumes, the systems involved, IT capability and how quickly data needs to move.

## What to Connect First

Prioritise integrations that remove the most manual work and the biggest error risks:

1. **POs to shipment bookings:** purchase order data flows from ERP to TMS, creating or updating bookings automatically
2. **Milestones to ERP:** shipped, departed and arrived dates flow back for planning, revenue recognition and customer updates
3. **Freight costs to ERP:** expected and actual costs for accruals and landed cost calculations
4. **Invoices:** freight invoices flow into accounts payable, matched against POs and accruals

## Master Data Comes First

Integration fails when the two systems don't agree on basic data. Before connecting, align:

- **Product codes** and descriptions
- **Party codes**: suppliers, customers, consignees and addresses
- **Units of measure**: kilograms vs tonnes, pieces vs cartons
- **Reference numbers**: PO, shipment and invoice numbering
- **HS codes** and country codes

Cleaning master data is often the largest part of an integration project, and the most valuable.

## Handle Exceptions

Integrations will sometimes fail: a message rejected, a code not recognised, a connection down. Build **monitoring and alerts** so failures are noticed and fixed quickly, and make sure someone owns them. A silent integration failure can be worse than manual entry, because everyone assumes the data is flowing.

## Security and Access

Integrations open connections between systems. Use secure authentication, limit each connection to the data it needs, and log every exchange.

## Start Small and Measure

Pilot with one supplier, one lane or one business unit. Measure time saved, error rates and data timeliness before and after. Use the results to justify the next phase.

## Involve Operations and Finance

Integration projects are often led by IT, but the people who know where data goes wrong are in operations and finance. Involve them in mapping fields, defining exception rules and testing. They'll spot the special cases, such as split shipments, partial deliveries and credit notes, that a technical specification can miss.

## SOP Tip

Before starting any integration project, spend one week logging every instance of re-keying between ERP and freight systems: what was copied, by whom and how long it took. The log becomes your business case and your priority list.

Every time data is typed twice, it can be wrong once. Integration makes the first entry the only one.
