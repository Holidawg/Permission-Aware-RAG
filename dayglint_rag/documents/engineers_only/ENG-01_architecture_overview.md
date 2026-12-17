---
document_id: ENG-01
title: "Dayglint platform architecture | Engineering onboarding"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-10-06
owner: "Mateo Silva, CTO"
---
# Dayglint platform architecture | Engineering onboarding

**Dayglint Labs | Internal**  
**Document ID:** ENG-01 · **Owner:** Mateo Silva, CTO · **Updated:** 2026-10-06  
**Distribution:** Engineering only

**Technical overview** · Internal systems only · Last reviewed October 6

The production mobile clients are iOS (Swift/SwiftUI) and Android (Kotlin/Compose). Requests terminate at the API gateway, which validates the signed access token and routes calls to services running in managed Kubernetes. The BFF (backend-for-frontend) owns mobile response composition, not business authorization. Each service enforces authorization on the resource it owns.

## Service boundaries

| Service | Responsibilities | Persistence |
|---|---|---|
| Atlas | Place canonicalization, search facets, geospatial queries | PostgreSQL/PostGIS + OpenSearch |
| Keepsake | Saves, collections, membership and visibility | PostgreSQL |
| Ember | Circle activity, fanout, notification preferences | PostgreSQL + Redis |
| Beacon | Identity, account session workflow | PostgreSQL |
| Relay | Transactional outbox, delivery workers | Kafka + PostgreSQL |
| Harbor | Billing entitlements, Plus account status | PostgreSQL |

The main production region is us-east-1. The read replica for public place discovery is in us-west-2; writes remain in the primary region. Private collection reads that depend on recent membership changes must not silently fall back to a potentially stale replica. Architecture decisions for Lantern and visibility are documented in ENG-02 and ENG-03.

### Request path

Mobile clients submit an authenticated request to the gateway, BFF, and target service. The gateway creates or propagates a correlation identifier. Keepsake resolves the authenticated user, collection audience and membership before returning private collection data. Ember may reference identifiers in its activity projection but is not the authority for visibility. Typical collection reads are served from Keepsake unless the endpoint explicitly supports a validated public projection.

### Operational constraints

Our internal availability objective for authenticated API requests is 99.9% monthly; the collection read p95 target is 250 ms measured at the service boundary. Regional outage recovery is not transparent for all write paths. Owners must document recovery procedures and dependencies before adding a critical service.

Engineering access is job-scoped; repository access does not imply production data access. Production consoles require audited just-in-time access. Do not attach raw token values or user location history to tickets.

### Change process

Service changes require code review, automated tests and ownership declaration. Schema migrations need a compatible deploy phase and a reviewed rollback or remediation plan. Infrastructure changes require approval from the service owner and Platform on-call. For a suspected visibility issue follow the collection incident runbook in ENG-05.
