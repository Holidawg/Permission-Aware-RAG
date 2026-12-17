---
document_id: ENG-04
title: "Change plan | Lantern visibility migration"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-11-24
owner: "Imani Cole, Database Platform"
---
# Change plan | Lantern visibility migration

**Dayglint Labs | Internal**  
**Document ID:** ENG-04 · **Owner:** Imani Cole, Database Platform · **Updated:** 2026-11-24  
**Distribution:** Engineering only

**Change reference:** CHG-261124-KS · **Status:** Approved for staged deploy  
**Affected service:** Keepsake · **Owner:** Imani Cole

## Context

RFC-184 adds resource audience and version fields. Existing clients still read the legacy visibility_flag field, so a single destructive cutover would create incompatible requests. This rollout uses additive schema changes, dual writing, validation, and eventual removal after client migration.

| Phase | Change | Planned date |
|---|---|---|
| A | Add audience columns and indexes, nullable while backfill runs | Nov 10 |
| B | Backfill existing records by explicit legacy visibility | Nov 12–14 |
| C | Deploy compatibility writers; validate old and new readings | Nov 15 |
| D | Enable employee dogfood with guard | Nov 16 |
| E | Enforce new constraints for eligible writes | Nov 30 |
| F | Remove legacy field | After independently approved client sunset |

The backfill on November 14 processed approximately 18.7 million collection records. The final comparison found a 0.006% discrepancy rate caused by legacy records with expired links. These rows were conservatively backfilled as PRIVATE and queued for Trust-approved review. Do not re-enable an expired link based on its previous public flag.

### Preflight

Confirm the compatible application version is available in every active deployment. Verify that the outbox queue is within normal throughput bounds. Compare a sample of old/new read results using synthetic fixtures plus approved aggregate counts; do not export individual collection values.

### Hold or rollback

If validation detects mismatched audience interpretation for active collections, stop the rollout. Disable new Lantern writes via the approved control plane while retaining the additive schema. Do not reverse-delete audience columns or restore a stale backup across privacy changes. Remediation must preserve revocations made after deployment. Application rollback must target a version compatible with both representations.

### Validation

Expected migration lag should remain below 60 seconds during backfill windows. No new cross-audience read should pass negative authorization tests. Database Platform records lock wait and replica lag; Core Services reviews conflict counts. Trust Engineering approves visibility comparison criteria before widening beta eligibility.

The cleanup phase is deliberately unscheduled. Old app versions may still depend on legacy reads; the Mobile team must provide client-version adoption evidence before removal.
