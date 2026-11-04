# Initiative intake and local integration

## Implemented boundary

`olympus.intake.Council` registers all eight canonical roles and selects active participants from explicitly requested, registered domain capabilities. It selects no unnecessary specialist, requires a Lead who owns a requested capability and includes the Orchestrator only for cross-realm work. A single-domain request stays direct. Foundation capabilities alone do not invent a domain Lead. This is deterministic triage of host-classified requirements, not an AI classifier of arbitrary intent or fabricated Council contributions.

`NativeCardIntake(room, council).consume(envelope, authenticated=True)` consumes the **Olympus-normalized contract below**. It does not fetch native cards, infer undocumented native field names, open the board database, watch a gateway or install hooks. A future trusted adapter must authenticate the receiving channel/user, verify labels and generated-subtask provenance against Native Kanban, and normalize real source events before calling it. `authenticated=True` is an explicit caller attestation, not authentication performed by this module. Never forward that value from a model.

The envelope has exactly these fields:

| Field | Rule |
| --- | --- |
| `schema_version` | `1.2` |
| `board_id`, `card_id` | Exact bounded source identifiers; no guessed external IDs |
| `kind` | `created` or `moved_to_planning` |
| `initiative` | Host-derived boolean, true only for explicitly designated initiative cards |
| `generated_subtask` | Host-derived boolean; true suppresses intake |
| `original_intent` | Immutable source request, not a model rewrite |
| `capabilities` | Nonempty bounded list of registered capability IDs, classified/authorized by the host |
| `lead_owner` | Canonical Owner of a requested domain capability |

Unknown fields, aliases, unknown capabilities, untrusted attestation and malformed classification fail closed. Noninitiative cards and generated subtasks return no mission. No native task is created, moved or marked complete here.

## Idempotency and native task truth

The stable mission source key hashes the exact `(board_id, card_id)` pair, not the delivery/transition event ID. Both creation and later movement therefore address the same mission. An opaque board/card task reference is linked idempotently. Exact replay returns the existing mission; changed intent, Lead or team conflicts instead of overwriting the original. If interrupted after durable intake but before task linking, replay repairs the missing link. This two-step operation does not claim a distributed transaction or exactly-once external effects.

Native Kanban remains task lifecycle authority. The mission ledger stores only intent/governance, cross-references and attributed handoffs/access events. There is no second task engine, SQLite copying, direct native database access or background polling loop. Live pre-dispatch enforcement/event cursor consumption is still a deployment integration gate; native fail-open observers cannot be treated as authorization vetoes.

## Operational local CLI

The CLI now supports real local planning and durable inspection:

```sh
python -m olympus plan --ledger /approved/private/path/missions.sqlite3 \
  --source-id local-initiative-1 --intent-file /approved/path/intent.txt \
  --lead-owner professional_delivery_owner \
  --capability professional.business_prospecting --capability research.web_search
python -m olympus mission --ledger /approved/private/path/missions.sqlite3 --mission-id MISSION_ID
```

Supply an existing private parent directory and a dedicated Olympus database. Never use a live Hermes database. `plan` is local host-operator planning, not authenticated Telegram/Native Kanban ingress. It neither calls Owners nor grants tools. `mission` refuses a nonexistent path instead of creating a database. Results explicitly state `native_execution_active: false`. The CLI has no grant, human-approval or live-execution command.

## Exercised integration

The integration tests create an initiative with exactly two requested Owners and the Orchestrator, persist the plan and explicit host-attested fixture approval, record real local-fixture handoffs, execute both registered Python fixture handlers through grants, persist attributed outputs and sanitized access records, close/reopen the database and replay intake without duplication. The requested/resolved/observed model values stay unknown when no real adapter reports them. Test outputs are explicitly labelled local fixtures, not provider evidence or specialist model contributions.

An unavailable audit sink prevents adapter invocation. The integration additionally rejects wrong leads, untrusted ingress, generated subtasks, changed original intent and direct cross-Owner handoff bypass. These deterministic tests use temporary dedicated mission files only; they do not invoke a provider, read the native board, send Telegram messages or restart a service.

## Remaining gates

- Compatible Hermes deployment and owner-profile delegation, not an incompatible plugin install.
- Verified effective native permissions and trusted host adapters that enforce actual target/route/credential scope.
- Authenticated native event normalization and durable integration with pre-dispatch routing.
- Exact approved Telegram chat/topic/user route identities and existing ingress ownership.
- Real profile identity smoke calls, live initiative acceptance and consistent backup/restore/release authorization.

None of these dependencies prevent use of the local registry, contracts, planning ledger or explicitly constructed trusted-host Python dispatch boundary.
