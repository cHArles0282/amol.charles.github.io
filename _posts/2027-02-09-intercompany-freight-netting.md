---
title: 'Intercompany Freight Netting: Resolving Payables and Receivables Across Global
  Branches'
date: 2027-02-09 09:00:00 +0530
categories:
- Freight Tech & CargoWise
tags:
- intercompany netting
- freight accounting
- agent settlements
- reconciliation
- AX
- CargoWise
excerpt: Forwarding networks generate thousands of intercompany invoices between branches
  and agents. How multilateral netting cuts bank costs and disputes, and how to keep
  it clean.
topic_id: 64
permalink: /blog/intercompany-freight-netting/
header:
  teaser: /assets/carousels/064/01.jpg
carousel:
- /assets/carousels/064/01.jpg
- /assets/carousels/064/02.jpg
- /assets/carousels/064/03.jpg
- /assets/carousels/064/04.jpg
- /assets/carousels/064/05.jpg
- /assets/carousels/064/06.jpg
- /assets/carousels/064/07.jpg
- /assets/carousels/064/08.jpg
---

Every international shipment handled by a forwarding network involves at least two offices: origin and destination. The origin office might bill the destination for its share of the freight and services; the destination office bills the origin for its handling charges; and both may bill each other for profit shares. Multiply that by thousands of shipments, dozens of countries and multiple currencies, and you get a huge volume of **intercompany** and **agent** invoices.

Paying each invoice individually by international bank transfer is slow, expensive and hard to reconcile. **Netting** solves much of this.

## What Netting Is

In a **netting** system, each participant's payables and receivables with the other participants are collected over a period, typically a month, and offset. Instead of paying every invoice, each party pays or receives only its **net position**.

In **multilateral netting**, the calculation is done across all participants through a central netting centre. A branch that owes some entities and is owed by others makes one payment or receives one payment per cycle, rather than dozens.

Netting is common within large forwarding groups, and in some agent networks, which offer settlement systems to their members.

## Benefits

- **Far fewer cross-border payments**, which reduces bank charges
- **Lower foreign exchange costs**, as currencies are netted before conversion
- **Faster, predictable settlement** on a fixed calendar
- **A single view** of intercompany balances
- **Fewer old unpaid balances**, as the cycle forces regular settlement

## Where Netting Breaks Down

Netting depends on both sides agreeing what's owed. It breaks down when:

- **Invoices are missing**: one side has recorded a charge, the other hasn't received or accepted it
- **Job references are wrong**, so charges can't be matched to shipments
- **Amounts differ** because of rates, surcharges or exchange rates
- **Submissions are late**, missing the cycle's cut-off
- **Disputes aren't resolved** and roll from cycle to cycle

Unresolved items build up and undermine confidence in the balances.

## The Role of the Operating System

Forwarding systems like CargoWise One generate intercompany and agent charges from job data, which helps make sure both sides see the same charges. ERP systems such as Microsoft Dynamics AX are often used at group level for consolidation and netting. **Integration between the two**, with consistent job references, charge codes and currencies, is key to clean netting.

## Handling Disputes

1. **Log every dispute** in the netting system, with the job reference, amount and reason
2. **Settle undisputed items** in the current cycle, so disputes don't hold up everything
3. **Set a deadline** for resolving disputes, such as within one cycle
4. **Escalate** unresolved disputes to regional finance or management
5. **Analyse disputes** by cause: rate disagreements, missing charges and duplicate billing

## Keeping It Clean

- **Job reference on every invoice**, so charges can be matched
- **Agreed charge codes** across the network
- **Agreed currency and exchange rate rules**, such as the rate on the date of the invoice or a monthly fixed rate
- **Submission deadlines** respected by all participants
- **Regular reconciliation** of balances between pairs of entities

## Measure the Health of Netting

Useful indicators include the value and age of **disputed items**, the share of invoices **submitted late**, and the number of **unmatched charges** per cycle. When these trend down, netting is working well.

## A Note on Compliance

Netting arrangements across borders may need to comply with **foreign exchange regulations**, which in some countries restrict or set conditions for netting payables and receivables. Check local rules, and keep invoice-level records so every netted amount can be traced to real transactions.

## Agent Networks

Netting isn't limited to branches of the same company. Independent forwarders in agent networks often use settlement services offered by the network, where members submit invoices to a central platform and settle net positions periodically. The same disciplines apply: clean references, agreed rates and quick dispute resolution.

## SOP Tip

Before each netting cut-off, run a report of intercompany charges raised on jobs that haven't been submitted. Catching them before cut-off keeps each cycle complete and reduces next month's disputes.

Netting turns a flood of small payments into a single, predictable settlement. Its success depends on the same thing as every other part of freight accounting: clean data, captured at the job.
