---
document_id: ENG-03
title: "Keepsake database schema | Collections and membership"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-11-20
owner: "Core Services"
---
# Keepsake database schema | Collections and membership

**Dayglint Labs | Internal**  
**Document ID:** ENG-03 · **Owner:** Core Services · **Updated:** 2026-11-20  
**Distribution:** Engineering only

**Database:** keepsake_prod schema reference · **Migration generation:** 2026.11.3  
**Source:** Repository schema snapshots, not a live production extract.

### collections

| Column | Type | Constraint / meaning |
|---|---|---|
| id | uuid | Primary key |
| owner_user_id | uuid | NOT NULL, owning user |
| title | text | NOT NULL |
| audience | enum | PRIVATE, CIRCLE, LINK |
| audience_circle_id | uuid | Required only for CIRCLE |
| visibility_version | bigint | NOT NULL, increments on updates |
| created_at | timestamptz | NOT NULL |
| archived_at | timestamptz | Nullable soft archive time |

### circle_memberships

Composite primary key: (circle_id, user_id). Columns include role (OWNER or MEMBER), joined_at, revoked_at, and membership_version. Active membership requires revoked_at IS NULL. A revoked membership record is retained for reconciliation rather than deleted immediately. The membership version is incremented inside the same transaction as a state change.

### collection_places

Composite primary key: (collection_id, place_id). Stores saved_at, contributor_user_id, optional note and sort_key. Place IDs resolve against Atlas. A missing Atlas record is represented as an unavailable place; it is not grounds for revealing another collection.

### share_links

Columns: id UUID, collection_id UUID, token_digest bytea, issued_visibility_version bigint, created_at and revoked_at. The database stores token digests rather than plaintext tokens. A LINK collection must pass audience and version checks in addition to a successful token lookup.

### Invariants

A collection audience update must write the collection and its outbox event atomically. Relay can deliver an event more than once, so consumers use collection_id plus visibility_version to deduplicate and reject older projections. Membership lookup joins are backed by idx_circle_memberships_active, a partial index where revoked_at IS NULL. The owner index supports browsing an employee's own collections only after request authorization.

### Data lifecycle

Archived collections are hidden from ordinary reads. Retention cleanup follows the approved deletion workflow and must not interfere with active privacy requests or holds. Development fixtures must use generated IDs and synthetic content. Never populate local databases with production customer dumps.

ENG-02 explains the audience policy, while ENG-04 documents the deployment order. The schema reference does not itself grant permission to query a live database.
