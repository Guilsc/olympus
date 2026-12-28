# Durable Planning Room API

This is the small local Olympus mission/governance ledger described by
[ADR-05](IMPLEMENTATION_ADRS.md#adr-05-native-task-truth-separate-missiongovernance-truth).
It is **not** Hermes Native Kanban, an execution engine, a chat room, or evidence
that any Owner/provider was invoked. No runtime integration is activated here.

## Storage and API

Use `from olympus.planning import PlanningRoom` and a dedicated writable database
path whose parent directory already exists. `PlanningRoom(path)` opens/creates
that file; use a `with` block or call the idempotent `close()`. All test databases
are created inside temporary directories under `$TMPDIR` and removed afterwards.
Never supply a Hermes database or a live service's database. Resolved paths named
`kanban.db` are rejected before opening, and existing databases containing other
tables are refused before schema creation. These guards are not a filesystem
security boundary: the host must select and protect the correct dedicated file.

| Method | Result / rule |
| --- | --- |
| `intake(source_event_id, original_intent, lead_owner, participants)` | Mission dict; one UUID mission per source event. Lead must be a canonical domain Owner in the unique canonical Council participant list (1–32); aliases are rejected. |
| `get(mission_id)` | Current mission dict: `mission_id`, `source_event_id`, immutable `original_intent`, `lead_owner`, sorted `participants`, UTC `created_at`, current `plan` or `None`, and deduplicated `task_ids`. |
| `contribute(mission_id, author, text, event_id)` | Attributed contribution event; author must be a participant. No synthetic testimony is added. |
| `record_decision(mission_id, actor, text, event_id)` | Participant-authored decision event. |
| `update_plan(mission_id, actor, text, event_id)` | Participant-authored full text snapshot event with monotonically increasing `version`, starting at 1. |
| `approve(mission_id, approver, scope, event_id, *, authenticated=False)` | Requires the trusted host to supply `authenticated=True`; records approver and scope, not authority to execute. |
| `capture_access(event)` | Trusted dispatch audit sink: validates canonical/sanitized metadata and persists mission-associated grant/start/completion/failure/denial events. Unassociated forged-token events remain only in the gate's bounded audit. |
| `record_handoff(mission_id, source, target, task_id, event_id)` | Requires both selected canonical participants and an Orchestrator-to-Owner or Owner-to-Orchestrator route. Direct Owner-to-other-Owner bypass is rejected. |
| `link_task(mission_id, task_id, event_id)` | Stores only an opaque external task reference; never reads or changes a native task. |
| `events(mission_id)` | Ordered event dicts: `sequence`, `event_id`, `mission_id`, `kind`, `payload`, UTC `created_at`. |

Plan snapshots are included because mutable planning must not overwrite original
intent. `get()['plan']` is only `{version, text}`; event history retains the actor
and every prior snapshot. Approval scope is caller-defined text: the host must
explicitly identify the intended plan version and authorized effects when needed.
An old approval does not automatically approve a revised plan.

## Identity and authority boundary

The ledger cannot authenticate people, Owners, model output, or event origins.
The trusted host **must derive author/actor/approver identities and event IDs from
authenticated ingress**, validate mission access, and bind the submitted text to
its real author before calling this API. Participant membership is a local
consistency check, not proof of identity. Do not expose ledger methods as direct
untrusted model/tool calls or accept a model's `authenticated` claim as evidence.

Approvers may be authenticated humans outside the Owner participant list.
`authenticated=True` is only an explicit host attestation, never external
authentication performed by this module. Missing/false/non-boolean attestations
are denied. The host must also authorize intake, participant selection, task
links, and approval scope. A stored approval or decision is not a capability
grant, dispatch authorization, task completion record, or execution receipt.

## Replay, persistence and validation

- Source IDs and all other event IDs share one database-wide namespace. The host
  must scope them to their ingress source; generated subtasks must not be admitted
  as new initiatives. This API does not watch a board or identify initiative labels.
- A repeated event ID with the same mission, kind and content returns its stored
  event unchanged. Reusing it for different content, author, mission or kind
  raises `ValueError('conflicting event replay')` without changing the ledger.
  Participant ordering is not significant for intake identity.
- Intake replay returns the **current** mission snapshot with the same stable ID.
  Replaying an older plan event returns that event without reverting the current
  plan or incrementing its version. Event timestamps and sequence remain stable.
- Mission creation and its intake event commit together. Each event write and
  plan-version selection runs in a SQLite `BEGIN IMMEDIATE` transaction; failures
  roll back. Schema creation is transactional too. Reopening the file preserves
  missions, events, snapshots and replay identity.
- Original intent, source identity, Lead and participants have no mutation API.
  Returned dictionaries are detached data, not mutable handles to stored state.
- Inputs must be nonblank UTF-8-encodable strings without NUL. Identifiers are
  limited to 256 characters, original intent/contributions/decisions/plans to
  16,000, and approval scope to 4,000. Values are not trimmed or silently repaired.
  Queries bind data as SQL parameters. Validation, unknown-mission and conflict
  errors do not echo submitted input values. SQLite write failures are sanitized.

## Verification and acceptance limits

Run from the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 python -m unittest discover -s tests -p test_planning.py -v
```

The focused tests exercise durable intake/reopen, a two-Owner authored scenario,
plan versions, decisions, explicit approval attestation, task references, exact
replay, conflicting replay, participant denials, bounded input validation, closed
connections, and rejection of the native database filename. They use only the
public API and temporary files, not live services or native databases.

This is the authorized local persistence/integration slice, **not full OLY-05 live acceptance**.
The [intake/CLI integration](INTAKE_INTEGRATION.md) now supplies deterministic
capability-based Council selection, local planning/inspection, typed orchestrated
handoffs and persistent sanitized access metadata. Native board/channel adapters,
real model outputs and native runtime authorization remain unconnected. Decisions
can record supplied rationale but do not invoke specialists. No external effects
are performed; delivery outboxes, uncertain-effect reconciliation, schema
migrations, backup/restore, adversarial multi-process stress, crash/power-loss
injection, and production access controls were not implemented or verified.
SQLite commits are durable within the guarantees of SQLite and the host's
filesystem; the ledger is not tamper-proof, encrypted, or an authentication
service. Use one connection per thread and close it before moving/removing files.
