# L45 recovery decision and L48 rationale — worked repository record

**Decision: HOLD restoration.** Not a runtime result or approval to change an image.

| Required input | Actual state / reasoning |
|---|---|
| Current deployed immutable image | NOT SUPPLIED. Source commit alone doesn't identify a running image. |
| Candidate old immutable image/code | NOT SUPPLIED. Narration 2.3.0/2.4.0 are illustrative, not available releases. |
| Current DB revision/schema/data | No DB queried in this batch. Source revision is `0001`; that is not current applied state. |
| Candidate requirements | Not established. Narrated bigint assigned_agent_id differs from actual nullable integer agent_id. |
| Stored-data meaning/constraints | No live read-only check. Names/types alone don't prove semantics. |
| Backup point and writes since it | No current point supplied. Don't invent backup recency or zero data loss. |
| Restored-copy candidate reads/writes/background rehearsal | NOT RUN. Earlier logical restore does not execute a candidate image. |
| Authorization/write control and stop condition | Unassigned. Hold until named owner reviews compatibility and preservation of intervening writes. |
| Post-change image/revision/API/worker checks | Expected gates only, no change performed. |

Why choose DB outage plus original-ticket retrieval for a later authorized case?
They compare availability and persisted identity/content across a dependency failure,
not merely a new successful create after recovery. Why separate the worker case?
An available API/DB can accumulate pending outbox work while no worker delivers it.
Neither demonstration is itself a backup restore or old-image compatibility proof.

The saved temporary-table exercise has no supplied SQL script. Do not invent an
executed version or mutate public.tickets to fill that gap. The initial example
missing old column implies HOLD image-only restoration. A reviewed/backfilled
compatibility migration might permit a candidate rehearsal, but schema/data and
representative behavior must all be checked first. A separately approved DB
restore/downgrade requires explicit lost-write reconciliation and rehearsal;
changing an app image never automatically reverses its database migration.
