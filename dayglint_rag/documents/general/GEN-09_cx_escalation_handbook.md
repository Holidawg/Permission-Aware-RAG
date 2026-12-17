---
document_id: GEN-09
title: "Customer Experience | Escalation handbook"
company: Dayglint Labs
classification: general
updated_at: 2026-11-18
owner: "Jonah Reed, Director Customer Experience"
---
# Customer Experience | Escalation handbook

**Dayglint Labs | Internal**  
**Document ID:** GEN-09 · **Owner:** Jonah Reed, Director Customer Experience · **Updated:** 2026-11-18  
**Distribution:** All employees

**Coverage:** Support, community, Trust and on-call coordination.

## Severity guide

| Queue | Example | Internal first-response target |
|---|---|---|
| P0 | Credible unauthorized exposure of private collections; widespread safety risk | Immediately, within 15 minutes |
| P1 | Paid access unavailable at scale, severe save failure, broad login disruption | 30 minutes |
| P2 | Reproducible individual issue with workaround | 1 business day |
| P3 | Feature suggestion, general how-to request | 2 business days |

Targets are operational goals, not promises to customers. When assigning priority, record customer impact and the affected feature, rather than relying solely on the wording of a ticket.

### Escalation packet

Use the ticket ID, platform and app build, approximate occurrence time, network conditions if relevant, and the smallest reproducible sequence. Include whether the user has already tried a workaround. Do not paste their precise coordinates, full account data, payment card information, or private collection contents into broad channels. Reference the ticket in the restricted support system instead.

A privacy complaint does not require a proven breach to receive urgent triage. If a user reports that a private place appeared in another person's circle, set tag PRIVACY_REVIEW and contact Trust and the duty manager. Do not ask the user to recreate a potentially exposing action. Trust and Engineering determine whether incident response is required.

### Saved-place sync complaints

Confirm the app version and whether the user is online. A place that is visible locally but missing on another device may indicate pending synchronization. Ask the user not to uninstall the app if they believe it contains unsynced saves. Escalate unresolved sync cases tagged SAVE_SYNC to Mobile Platform.

### Reporting and follow-through

CX publishes weekly totals by category, including reopened-ticket rate and median time to first response. The October target for reopened tickets is below 8%. For Lantern, use the three launch tags listed in GEN-08 and track circle-related privacy reports per thousand active beta users with Analytics.

At shift handoff, identify open P0 and P1 cases, the current owner, and the next expected update. Close cases only when the user has a resolution or the duty manager approves closure.
