---
document_id: ENG-06
title: "Offline saves | Mobile synchronization design note"
company: Dayglint Labs
classification: engineers_only
updated_at: 2026-10-28
owner: "Rina Patel, Mobile Platform"
---
# Offline saves | Mobile synchronization design note

**Dayglint Labs | Internal**  
**Document ID:** ENG-06 · **Owner:** Rina Patel, Mobile Platform · **Updated:** 2026-10-28  
**Distribution:** Engineering only

**Review:** Mobile platform design sync · **Status:** Approved for version 8.13

Users often save places while traveling with unreliable service. Prior clients kept optimistic state in memory and retried silently, creating confusion when an app restart discarded a pending operation. Version 8.13 moves pending saves into a durable local operation queue; version 8.14 adds Lantern-aware visibility handling.

## Operation model

Each local mutation has an operation_id (UUID), account_id, place_id, collection_id, action, client_created_at and retry_count. The operation queue is scoped to the active account, encrypted using supported OS storage, and never shared with another signed-in identity. Server-side idempotency uses the operation_id plus authenticated account scope. A retry must not create a second save if the first request succeeded but its response was lost.

Offline operations display a small pending indicator. The client reconciles with authoritative server state after successful synchronization. For competing collection audience changes, server visibility_version wins; an offline client cannot grant itself or another user an audience relationship that the server denies.

### Retry and conflicts

Retries use randomized exponential backoff with a 2-second base and 120-second maximum delay. HTTP 429 follows server retry guidance. A temporary network error remains pending. A server authorization denial is terminal for the affected operation: mark it as failed, refresh eligible collections, and show an actionable message rather than retry indefinitely.

### Account switching

On sign-out, the app warns about unsynced saves and removes account-specific cached private content from ordinary access. It must not display that content after a different user signs in. On iOS and Android, the user may be directed to attempt sync while authenticated before completing sign-out. No operation may be replayed under an account other than the originating account.

### Release validation

Test airplane-mode creation, app termination, background retry, duplicate acknowledgment, out-of-order visibility updates and account switching. The field experiment is expected to reduce support complaints about locally saved places missing from another device. Do not measure reliability using installs that have never produced a synchronization attempt. CX handling for users with unsynced saves is in GEN-09.
