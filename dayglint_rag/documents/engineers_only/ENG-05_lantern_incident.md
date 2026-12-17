---
document_id: ENG-05
title: "Incident review | INC-2641 circle projection inconsistency"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-12-14
owner: "Platform Reliability"
---
# Incident review | INC-2641 circle projection inconsistency

**Dayglint Labs | Internal**  
**Document ID:** ENG-05 · **Owner:** Platform Reliability · **Updated:** 2026-12-14  
**Distribution:** Engineering only

**Severity:** SEV-2 · **Status:** Mitigated; follow-up verification open  
**Incident owner:** Caleb Morgan · **Window:** December 8, 2026, 15:42–16:19 UTC  
**Audience:** Engineering only

### Summary

During the 5% Lantern external beta, monitoring identified a disagreement between Ember's circle activity projection and Keepsake's authoritative membership state. In certain revocation cases a stale activity entry could remain in a user's activity list until a rehydration attempt. The authoritative read correctly denied access to the collection in the investigated cases, but the stale activity shell was visible longer than expected and generated an avoidable error.

Trust reviewed sampled access logs and confirmed no unauthorized collection content reads within the evidence reviewed. This is a bounded observation, not proof that every potentially affected interaction has been independently examined.

### Impact

The affected interval included 386 stale activity-shell render attempts across 112 beta accounts. No production account identities or collection titles are included in this review. Collection contents remained protected by the authoritative server check. The customer-facing symptom was a briefly visible outdated circle activity entry that failed to open. CX used LANTERN_SYNC for ordinary stale activity reports and escalated possible privacy complaints separately.

### Cause and containment

Ember's projection consumer correctly rejected old versions for collections, but membership invalidation was not consistently treated as equivalent to a visibility change for activity shells. The team paused expansion and invalidated affected activity projections through the approved repair workflow. A follow-up worker update now suppresses shells when authoritative membership is no longer active.

### Actions

| Owner | Action | Due |
|---|---|---|
| Core Services | Expand revoked-member and delayed-event integration fixtures | Dec 15 |
| Reliability | Alert on stale projection versus authoritative decision divergence | Dec 16 |
| Trust Engineering | Verify privacy regression suite and evidence | Dec 18 |
| Mobile Platform | Improve inaccessible-shell UX | Dec 18 |

The December 10 move to 25% was not authorized. The release remains at 5%. A return-to-expansion decision requires ENG-09's gates to be satisfied. Do not classify this as a confirmed content disclosure without appropriate Trust determination.

For recurrence: preserve the correlation identifiers, page Core Services and Trust, freeze rollout expansion, and verify authorization enforcement through approved synthetic checks.
