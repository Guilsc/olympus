# Olympus v1.2 implementation decisions

Status: accepted for the owner-authorized v1.2 development scope. OLY-01 implements the separate [canonical host companion](../../config/runtime/ROLE_CONTRACT.md), [execution schema](../../config/runtime/execution.schema.json) and runtime parser with offline tests. Later sections remain target boundaries until their block acceptance; these decisions do not activate native tools or confer host authority.

## ADR-01: Preserve legacy contracts; version the execution boundary

**Context.** Foundation v0.1 and the existing eight role prompts are declarative. Earlier Block 2.1 was an unapproved, bounded Apollo experiment proposal; it is not authorization for a persistent runtime. The owner now explicitly authorizes sequential Olympus v1.2 implementation.

**Decision.** Preserve historical plans, fixtures, raw results and exact legacy role schemas. The new authorization supersedes historical implementation deferrals prospectively, not their recorded outcomes. Keep the Constitution's eight principles intact. Define a versioned host execution envelope instead of adding undeclared fields to exact legacy Governor, Orchestrator or Owner outputs. No declarative prompt may be silently treated as a tool-enabled runtime contract.

**Consequence.** Runtime identity, execution permissions, mission events and actual task status are host responsibilities. A prompt update cannot itself enable execution. The versioned companion now defines direct/orchestrated admission, immutable envelopes and host-only grants while legacy prompts and exact schemas remain byte-preserved.

## ADR-02: Host-owned grants and exclusive capabilities

**Context.** Outcome ownership and capability ownership can differ. Apollo can own a professional deliverable while Hephaestus owns a protected operational capability. Treating every technical artifact as systems ownership would break the existing domain model; allowing every Owner to execute the same tool would break exclusive realm ownership.

**Decision.** Keep canonical outcome boundaries. Each domain capability has one Owner; all cross-realm execution passes through Olympus Hermes to that Owner. Only explicitly classified, narrowly scoped Foundation Capabilities may be shared. Authenticate grants outside model output, scoped to mission, assignment, capability, target and expiry/revocation conditions. Governor `proceed`, a model-produced authority string or catalogue visibility never grants host authority. Enforce at the effective tool/adapter boundary on every execution surface.

**Consequence.** Tool allowlists are necessary but not OS/credential isolation. General shell execution or permissive MCP defaults cannot be left as a cross-realm escape. OLY-03 must prove allowed-owner and denied-cross-realm cases before live delegation.

## ADR-03: Separate Core, role, profile, model and runtime

**Decision.** Hermes Core remains the external execution environment; Olympus Hermes is the canonical `orchestrator`. Provision eight dedicated profiles only, using existing mappings:

| Alias | Canonical role/domain | Intended profile |
| --- | --- | --- |
| Zeus | governor | olympus-zeus |
| Hermes | orchestrator | olympus-hermes |
| Apollo | professional_delivery_owner | olympus-apollo |
| Athena | research_learning_owner | olympus-athena |
| Hestia | personal_life_owner | olympus-hestia |
| Hephaestus | systems_automation_owner | olympus-hephaestus |
| Prometheus | experimentation_owner | olympus-prometheus |
| Aphrodite | creative_media_owner | olympus-aphrodite |

Names are intended mappings, not claims these profiles exist. Reuse verified matching profiles; never overwrite a collision or repurpose default. Preserve isolated memory, credentials and sessions. Native least-privilege provisioning is preferred when an accelerator adds credential copying, extra gateways, broad grants or unapproved model calls.

**Model routing.** Use authorized native task-level provider/model overrides where compatible. Keep requested route, native resolved route and observed returned model separate; unknown values remain unknown. Select `profile_routes` for owner delegation once Advanced Delegation is compatible, not its mutually exclusive `model_map` backend. Model changes occur at explicit checkpoint/handoff boundaries; no assumed mid-call switching, retry or fallback authorization.

**Consequence.** Profiles are not eight services and identity is not a model name. The initial 0.22.2 compatibility gate was resolved by the independently maintained live 0.22.7 runtime. Advanced Delegation is now installed/enabled only for Olympus Hermes, with native execution still denied pending scoped provider authentication, effective native budget/retry policy and per-call host grants. Historical version evidence never authorizes another upgrade or a bypass.

## ADR-04: Proportional admission without weakening readiness

**Context.** Existing Owners accept only assigned work from a valid ready handoff. The v1.2 target permits direct, authorized, single-realm requests without a full Council.

**Decision.** Define an explicit host-validated direct-admission path in a versioned execution contract. Validate caller authority, single-realm scope, assignment, criteria and prerequisites; escalate uncertainty or cross-realm needs to Olympus Hermes. Do not forge a Governor response, invent specialist contributions or pretend the full Planning Room ran. Legacy evaluation mode retains its existing ready-handoff requirements until an explicit new mode is implemented.

**Consequence.** The minimum useful team may be one Owner. All eight belong in the Council Registry, not every mission. One Lead owns the outcome; each effect and work item has one active owner. A direct request cannot authorize cross-realm terminal work.

## ADR-05: Native task truth; separate mission/governance truth

**Decision.** Use Native Hermes Kanban for task lifecycle, assignment and dependencies. Use an Olympus mission ledger for immutable original intent, mission/plan identity, decisions, real authored contributions, handoffs, authenticated approvals and output provenance. Persist cross-references, not a second task engine. Agent memory and curated shared knowledge are separate from both.

An explicitly labelled initiative card triggers one idempotent intake keyed by source event/card identity. Generated subtasks cannot become fresh initiatives. Persist intake/event cursors and stable handoff identities before effects. Native observer hooks are fail-open notifications, not authorization vetoes; pre-dispatch grants and routing require explicit enforcement. Replay must not repeat already committed effects; uncertain effects are reconciled, not blindly retried.

**Consequence.** OLY-05/06 require restart/replay tests. A model's `planned` snapshot or a completed callback is not authoritative task execution evidence. No direct live SQLite access, database-file synchronization or second Kanban engine is introduced.

## ADR-06: Existing channels, privileged gates and rollback

**Decision.** Reuse the existing multiplexed gateway and authorized Telegram ingress. Prefer verified per-topic/profile routing over extra tokens/services. Preserve receiving-bot ownership, allowlists and conversation isolation. Do not create routes using guessed chat/topic identifiers. Dedicated bots, BotFather changes, external chat changes, public exposure, paid operations, sensitive credentials and production-affecting restarts require their specific approval. Define later Mission Control/Kronos integration contracts only when required; do not build those projects now.

**Rollback.** Keep changes in small feature-branch commits, preserve prior contracts/configuration and produce consistent state backups before runtime migration. Stop at block boundaries; never clear dirty work, rewrite historical evidence or copy live databases. Profile activation follows isolation/permission checks; temporary workers require an actual bounded need and inherit no ambient extra authority.

**Consequence.** Local deterministic tests cannot establish Telegram delivery, real provider behavior, consistent restore or production release. Mark each untested route and gate honestly. No service has been restarted and no Olympus runtime profile/plugin has been activated by this decision record.
