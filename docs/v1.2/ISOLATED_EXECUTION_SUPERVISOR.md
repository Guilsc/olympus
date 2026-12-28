# Isolated execution safety boundary

Status: **validated isolated development component; live/native execution remains blocked**.

The authority for this change is the strict execution safety hardening request, not permission to activate a pilot. Existing native findings in [NATIVE_EXECUTION_GATE.md](NATIVE_EXECUTION_GATE.md) remain in force. No Hermes core/container patch, gateway change, profile permission change, service restart, Telegram operation, production Kanban operation or live provider request is part of this work.

## Scope and trust boundary

`olympus/supervisor.py` adds `ExecutionSupervisor`, composing the existing immutable `ExecutionRequest`, exclusive registry and host-only `DispatchGate`. `olympus/isolated_worker.py` supplies a bounded-output POSIX `ProcessWorker`. Only standard-library dependencies are added. Neither component is registered with a native profile, plugin, CLI route or gateway.

The constructor, policy callback, dispatcher/handlers, worker handle, usage verifier and operator reconciliation APIs are **trusted host code**, not model-controlled inputs. Authenticated host metadata supplies principals. Model JSON cannot approve admission, attest usage/controller absence/cancellation, choose arbitrary handlers or obtain grants. A Governor output alone is not authority. Orchestrated admission uses the orchestrator principal; tool execution uses the capability's actual Owner.

This is not an OS sandbox. Scrubbing environment and changing HOME do not prevent same-UID code from accessing files/network or escaping a process group. Untrusted/arbitrary workers, hidden provider transports and native tools bypassing the broker are not authorized by this implementation.

## Technically enforced within this boundary

- Admission revalidates the complete immutable request and requires affirmative host policy. Missing/false/erroring policy or an unavailable dispatcher denies. `live=True` is explicitly rejected; it is not a production enable flag.
- Each execution has a random execution ID, hashed idempotency key and fingerprint binding the request, target, payload, requested route, accounting reservation, deadline and attempt limits. Identical admission returns existing metadata without another reservation/launch; a conflicting fingerprint denies.
- Dedicated SQLite transactions persist admission, global accounting reservation, execution claim, counters, grants, operation reservations and sanitized events. This ledger has no cards, boards, scheduling or Kanban APIs and is not a second task engine.
- The `admitted -> running` claim is serialized; only one caller can launch. Opening another supervisor does not recover or take ownership of a live execution. A restarted controller receives no original request/inner grants and cannot resume old authority.
- Tool dispatch requires a host-held random grant bound to execution ID, Owner, capability, full request fingerprint, operation ID and expiry. Missing, forged, expired, replayed, mismatched and revoked grants deny. Policy and secondary `DispatchGate` checks remain effective. The dispatcher instance is bound to the admitted context; replacement/unavailability cannot become a permissive fallback.
- **Authorization linearizes at the committed transaction** that consumes a grant, reserves its globally unique semantic operation ID and records authorization. Only afterward is the bound handler invoked. Audit/commit failure before that point invokes no handler.
- Duplicate operation IDs are never automatically redispatched, including with fresh grants/execution IDs and after abrupt controller exit. This is at-most-once dispatch, **not exactly-once effects**. The trusted caller must use a stable semantic operation ID; different IDs for the same real-world action cannot be inferred as duplicates.
- Model-request, recovery, tool and mission counters are separate and durable. Recovery also consumes the model-request limit. Defaults are one model request, zero recoveries, one tool call and one mission claim. There is no automatic retry loop, tool retry or whole-mission replay.
- A mediated provider call reserves its declared accounting units before invoking the host-bound provider exactly once. This cannot count retries hidden inside an arbitrary callback or the unchanged Hermes transport. Such adapters remain ineligible for live use.
- Monotonic deadlines/TTL apply during the controller lifetime, with persisted wall timestamps for conservative checks/recovery. Rolling wall time backward cannot extend an owned execution. Every new permit/grant checks status and deadline; expired/cancelled/interrupted work receives no further authority.
- `run()` bounds its control wait and cancellation acknowledgement wait. Slow start/poll/result/verifier/cancel callbacks run outside that control wait; their threads may outlive it but receive no new broker authority. This is not a real-time OS guarantee or a hard termination guarantee for arbitrary callbacks.
- Cancellation persists revocation before attempting cleanup: `cancellation_requested -> cancelled` only with trusted local-stop **and remote acknowledgement**, with no unresolved authorized effect; otherwise `uncertain`. An already-authorized effect may still happen after cancellation wins later. Its late result does not restore running/completed authority.
- `ProcessWorker` starts only explicitly, uses an owned process group, no shell, scrubbed environment, bounded JSON input/output, discarded stderr and TERM/KILL cleanup. Workers get correlation IDs, not grants, credentials, dispatchers or host handlers. Cancellation racing process creation cleans up a late-created process. Its remote acknowledgement is always false, even after successful local cleanup.
- Budget admission caps global reservations in integer **accounting units**, not currency. Unknown usage stays reserved. Worker-reported usage alone never releases a reservation: an independent trusted verifier or explicit verified operator receipt is required. Completion and verified settlement are atomic; repeated equal settlement does not charge/refund twice. Overage records the actual units, marks uncertainty and halts new admissions **and subsequent permits/launches of already-admitted work**, rather than clamping reported usage.
- Recovery requires a trusted controller-absence attestation or expired wall deadline, revokes pending grants, records uncertainty and retains unknown usage. It does not restart work, infer cancellation or clear uncertain operation IDs. Post-effect persistence failure fences local authority; the durable pre-effect reservation survives for conservative recovery even if a subsequent outcome cannot be written.

Events contain correlation/state/reason metadata, not raw prompts, task payloads, grant values, provider exceptions, credentials or worker stdout. Returned successful output is in-memory caller data, not persistent audit evidence.

## Verification

[Generated evidence](evidence/isolated-execution-safety.json) records the actual targeted execution, exact test names and preserved baseline. All test databases/files/processes live in temporary scratch directories. Fake providers have no credentials/network clients. Actual POSIX child processes test transport, timeout and abrupt exit, not model generation.

| Target | Tests |
| --- | ---: |
| `tests/test_supervisor.py` | 24 |
| `tests/test_isolated_worker.py` | 11 |
| Existing `tests/test_execution.py` | 7 |
| Existing native default/failed-attestation deny test | 1 |
| **Targeted total** | **43** |

All passed under `python -B -X dev -W error::ResourceWarning`, with no skipped tests or resource warnings in the final run. No full repository suite was run.

Required scenarios covered: valid grant; missing grant; expired grant; replayed grant; wrong Owner/capability/execution/operation; authorization exception; worker timeout; cancellation failure/hanging cancellation; provider unavailable; request/recovery/tool/mission exhaustion; duplicate side-effect attempt; accounting exhaustion/overage; concurrent reservation/claim/effect conflict; recovery after interruption. Additional fault injection checks pre-/post-effect audit failure, stale completion, backwards wall time and actual `os._exit(27)` immediately before/after a fake file effect. A restarted controller never redispatches either uncertain operation.

Retained development failures: expected RED missing supervisor/lifecycle methods; a cancellation-during-launch test exposing a late-process leak, corrected before acceptance; four unclosed SQLite connections in fault-injection fixtures, corrected with explicit closing; and an evidence-collector tool response parsing failure, resolved by using the direct test runner. Post-commit scope verification also found bytecode generated by the abrupt-exit fixture's project imports: Python fixture commands now explicitly use `-B`; the generated cache was hash-verified and preserved in scratch instead of discarded. The final generated report is actual execution evidence, not reconstructed output. The child design challenge was pre-implementation review, not security approval of the final code; final standards/intent checks were parent self-review.

## Remaining production gates

1. Establish unavoidable tool **and provider-transport** mediation for the selected native Hermes delegation path. The unchanged native runner still denies without trusted effective-policy attestation; isolated success does not satisfy that attestation.
2. Verify authenticated host/session identity, per-profile/tool allowlists, grant ownership and end-to-end cancellation receipts. A model response or local subprocess exit is not a remote acknowledgement.
3. Establish trusted actual provider usage and billing semantics. There is **no absolute monetary spending cap** here. If external enforcement cannot guarantee one, an explicit cost-risk decision is required before any future live test; this development task grants none.
4. Establish appropriate filesystem/network isolation before allowing untrusted workers; environment scrubbing alone is insufficient.
5. Resolve uncertain effects/usage using independent evidence before proposing another semantic attempt. No automatic refund, retry, fallback, resumed lease or production activation is introduced.

Do not run the live Zeus/Hermes/two-Owner pilot, enable unrestricted profiles, change native tool permissions or operate the production board as a consequence of these tests. Stop at this isolated boundary.
