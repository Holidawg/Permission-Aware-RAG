---
document_id: ENG-02
title: "RFC-184 | Circle collection authorization model"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-11-10
owner: "Nico Hart, Core Services"
---
# RFC-184 | Circle collection authorization model

**Dayglint Labs | Internal**  
**Document ID:** ENG-02 · **Owner:** Nico Hart, Core Services · **Updated:** 2026-11-10  
**Distribution:** Engineering only

**Status:** Accepted with conditions · **Reviewers:** Trust Engineering, Mobile Platform, Core Services  
**Supersedes:** RFC-171 (public-link-first model)

## Proposal

Keep collection audience as an explicit resource attribute rather than deriving it from activity-feed visibility. The authoritative record lives in Keepsake; clients and downstream services must treat its result as authoritative. We reject the earlier approach where Ember could make an independent authorization decision from a periodically refreshed projection.

| Audience | Allowed principal |
|---|---|
| PRIVATE | Owner only |
| CIRCLE | Owner and active members of the selected circle |
| LINK | Viewer possessing a valid share token, subject to link status |

For CIRCLE the circle ID is mandatory. For PRIVATE and LINK it must be null. A collection has exactly one audience at a time. Suggestions do not grant membership or ownership.

### Schema and evaluation

Proposed additions to collection record: audience enum, audience_circle_id nullable UUID, visibility_version bigint, visibility_updated_at timestamptz. Existing collections migrate to PRIVATE unless an existing explicit public-link record indicates LINK. The server increments visibility_version on each audience change. Membership edges retain a monotonically increasing version and a revoked_at value.

Evaluation at the service boundary uses authenticated identity, current audience and membership, if needed. Client-supplied audience strings are inputs to validated update operations only, never proof of access. The public-link endpoint verifies that the token is active and matches the current version before returning permitted fields. Revocation must be effective on the next authoritative read.

### Cache and projection decisions

Ember stores collection identifiers, event timestamps and contributor IDs. Content is hydrated through an authorization-aware read path. A projection entry is not proof of membership. We deliberately accept the cost of an additional lookup on circle activity reads to preserve authorization correctness.

Temporary migration gate name: **lantern_visibility_guard_v2**. New writes are allowed only after schema support and dual-read validation. The gate must default closed for unsupported app builds. It is not an authorization substitute.

### Open requirements

Privacy and Engineering must agree on telemetry that records the outcome without exposing private collection titles or coordinates. The load test must evaluate the extra lookup at expected 25% beta traffic. The mobile offline rule is in ENG-06; migration choreography is in ENG-04. A broad release requires Trust sign-off, negative authorization tests and the operational gates defined in ENG-09.
