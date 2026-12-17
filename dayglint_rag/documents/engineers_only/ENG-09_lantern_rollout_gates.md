---
document_id: ENG-09
title: "Lantern rollout checklist | 5% to 25% decision"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-12-15
owner: "Elena Ruiz / Core Services Release Team"
---
# Lantern rollout checklist | 5% to 25% decision

**Dayglint Labs | Internal**  
**Document ID:** ENG-09 · **Owner:** Elena Ruiz / Core Services Release Team · **Updated:** 2026-12-15  
**Distribution:** Engineering only

**Release:** Lantern · **Change:** RL-26-1210 · **Current exposure:** 5% eligible accounts  
**Decision status:** HOLD

Eligibility: signed-in supported US or Canadian accounts using version 8.14+ that are not excluded by the approved abuse/age-restriction rules. Employee traffic is separately labelled and not included in ordinary external-cohort progression.

## Required gates

| Gate | Threshold / requirement | Dec 15 status |
|---|---|---|
| Cross-audience collection reads | Zero failures in privacy authorization regression suite | Pass in staging; production verification pending |
| Revoked-member activity shells | Zero unauthorized/stale shell results in the synthetic convergence suite | Retest scheduled |
| Collection read p95 | ≤250 ms for 72 consecutive hours in eligible cohort | Pass (230 ms) |
| Ember projection p95 age | ≤45 s for 72 consecutive hours | Pass (34 s) |
| Circle privacy reports | ≤0.5 per 1,000 active beta users | Pass (0.30 observed) |
| Trust and CX sign-off | Recorded approvals | Pending |

The planned December 10 expansion was deferred following INC-2641 (ENG-05), despite acceptable latency numbers. Product and Reliability cannot waive the privacy test or Trust review on the basis of business milestones. The rollout is still at 5%.

### Verification plan

December 16: Core Services replays synthetic membership-change scenarios covering delayed, duplicated and out-of-order events. Database Platform reviews migration reconciliation counts. Mobile validates that a stale inaccessible activity no longer presents as an openable collection.

December 18: Trust Engineering reviews evidence and CX confirms escalation readiness. Decision owners meet at 2 p.m. Eastern. If the full checklist passes, the team may authorize a scheduled expansion; the checklist is not approval itself. If any gate is unmet, retain the current exposure or reduce it under incident guidance.

### Rollback controls

The release owner controls eligibility separately from service-level authorization. Reducing eligible exposure does not change existing collections' visibility or bypass authorization. Do not use a stale projection as authoritative when diagnosing customer reports.

The internal rollout worksheet uses flag name lantern_visibility_guard_v2 (ENG-02). This identifier is for engineering coordination; it is not a credential. The release target in GEN-03 is January 19, 2027, contingent on the completed reviews.
