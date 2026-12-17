---
document_id: ENG-07
title: "Infrastructure cost review | November actuals"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-12-07
owner: "Imani Cole, Platform Engineering"
---
# Infrastructure cost review | November actuals

**Dayglint Labs | Internal**  
**Document ID:** ENG-07 · **Owner:** Imani Cole, Platform Engineering · **Updated:** 2026-12-07  
**Distribution:** Engineering only

**Financial scope:** Direct production cloud and managed service spend, November 2026  
**Status:** Engineering allocation view; not audited corporate financials.

| Category | October | November | Delta |
|---|---:|---:|---:|
| Managed compute and networking | $119,400 | $126,800 | +$7,400 |
| PostgreSQL and backup storage | $72,100 | $79,300 | +$7,200 |
| Search and map services | $101,500 | $111,600 | +$10,100 |
| Event streaming and queues | $24,700 | $28,900 | +$4,200 |
| Observability | $36,200 | $38,500 | +$2,300 |
| Other managed tools | $18,600 | $18,200 | -$400 |
| **Total** | **$372,500** | **$403,300** | **+$30,800** |

November spend was 8.3% above October. Approximately 1.96M provisional MAU implies about $0.206 of direct monthly infrastructure cost per MAU. That denominator is useful for tracking but does not measure margins; it excludes payroll, revenue share, commercial costs and many other expenses.

### Drivers

Search requests rose following the first-session search suggestion rollout. Atlas index refresh traffic explains part of the search-service increase. Keepsake storage grew during the Lantern migration; some temporary index overhead remains until validation and cleanup. The visibility-aware hydration path increased BFF-to-Keepsake traffic during dogfood, but its isolation cost has been accepted as a privacy tradeoff.

### Proposals

- Review Atlas query templates and remove redundant facet lookups before increasing cache exposure.
- Shorten retention of low-value duplicate development telemetry; preserve production incident evidence and required security records.
- Reassess Keepsake temporary index utilization after migration completion. Do not remove an index solely to meet a cost target.
- Review commitment discounts for steady baseline compute in January after the release forecast stabilizes.

The cost workstream is named **Project Quiet Meter**. The engineering target is to keep January direct infrastructure spend below $435,000 at expected traffic, subject to actual load and reliability constraints. Reliability and authorization correctness override this planning target.

Finance receives approved aggregate forecasts. Resource-level allocations, internal thresholds and the working project name remain within Engineering unless explicitly authorized.
