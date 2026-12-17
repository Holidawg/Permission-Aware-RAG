---
document_id: ENG-10
title: "Core Services and Platform | Holiday on-call handoff"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-12-16
owner: "Caleb Morgan, Engineering Manager"
---
# Core Services and Platform | Holiday on-call handoff

**Dayglint Labs | Internal**  
**Document ID:** ENG-10 · **Owner:** Caleb Morgan, Engineering Manager · **Updated:** 2026-12-16  
**Distribution:** Engineering only

**Handoff period:** December 24, 2026 through January 1, 2027  
**Internal Engineering coverage note** · Rotations use the approved paging system.

## Coverage

| Period (UTC calendar dates) | Primary | Backup |
|---|---|---|
| Dec 24–25 | Nico Hart | Imani Cole |
| Dec 26–28 | Imani Cole | Caleb Morgan |
| Dec 29–Jan 1 | Caleb Morgan | Nico Hart |

Named individuals are synthetic. The duty schedule is effective only once confirmed in the paging system; this handoff note is not the system of record. Backups should be available during the assigned window. If you cannot cover a shift, request a formal swap rather than assuming acknowledgment in chat transfers responsibility.

### Escalation triggers

For suspected unauthorized collection visibility, contact Trust Engineering immediately and page Core Services regardless of ordinary service health. Use INC-2641 (ENG-05) as prior context but do not assume every visibility complaint has the same cause. For general collection read failures, check Keepsake availability, saturation, and recent deployment history. For sync delay, confirm Relay consumer health and client-version breakdown.

The Lantern expansion decision is scheduled for December 18 as described in ENG-09. During the recharge, nonessential rollout expansions and schema cleanup are frozen unless on-call leadership and required reviewers approve an exception. Additive emergency fixes follow the incident process. The deferred legacy cleanup from ENG-04 is not a holiday task.

### Handoff checklist

- Confirm dashboard ownership and approved paging rules before December 23.
- Check backup-reader lag and database backup status using authorized dashboards.
- Confirm that relevant runbooks and tested mitigation steps are readable by the assigned on-call engineers.
- Escalate to the duty manager if the primary does not acknowledge a SEV-1 page within 10 minutes.
- Record the next update owner and scheduled check-in for any open incident.

### Notes

The main Atlas risk remains peak search latency, and Keepsake must preserve current authorization even if replicas are delayed. The production response process must never substitute historical authorization results for authoritative checks after membership revocation.

Equivalent recharge time and personal scheduling arrangements are coordinated through managers and People Operations. Do not include individual HR cases or reasons for availability changes in the engineering roster.
