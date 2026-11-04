# Local host runtime: capabilities and dispatch

## Executable now

The stdlib-only `olympus` package validates immutable v1.2 execution requests, loads an exclusive capability inventory and mediates explicitly bound Python host adapters. It runs without Hermes upgrades, third-party dependencies, provider calls or services.

```sh
python -m olympus registry
python -m olympus check-envelope /path/to/authorized-envelope.json
```

Both commands are inspection/validation only. `check-envelope` never issues a grant or executes a native tool. The schema/parser/companion contract live under `config/runtime/` and `olympus/contracts.py`; legacy prompts and exact output schemas remain intact.

## Registry and capability acquisition

The inventory has one domain capability/resource per existing Realm Owner plus one explicit Foundation read adapter declaration. Resources were observed in the existing native tool/skill catalogue. They are references, not cloned/installed resources and not proof a provider is configured. Unknown capabilities, duplicate native resources, multiple Owners and domain capabilities disguised as Foundation entries are rejected. The default loader reads only the project inventory.

New capability discovery must first use the Owner's installed skills, then Hermes Knowledge/Hub, then reviewed external catalogues. Catalogue presence never authorizes execution. No skill acquisition or automatic installation occurs here. The initial registry is intentionally bounded, not a claim to classify every capability in the global environment; an unregistered capability is denied.

## Trusted host API

`DispatchGate(registry, handlers, authorize=host_policy)` is constructed by trusted host code only. `handlers` is an explicit capability-to-callable binding; there are no built-in shell, network, provider or MCP handlers. The `authorize` callback must independently authenticate principal, actual assignment/readiness, target scope, approvals and route. Never derive authorization from model JSON or use an unconditional allow callback outside isolated tests. Caller identity is a trusted host argument, not model input.

`issue(principal, request, governance=...)` checks:

- Exact contract and immutable payload snapshot; only canonical identities.
- Direct mode: authenticated issuer is the requested domain Owner.
- Orchestrated mode: issuer is Olympus Hermes/`orchestrator`, exact Governor output is `proceed`, and host policy authenticates that flow. Merely parsing a Governor-shaped mapping is insufficient.
- The registry permits the executor for that capability, an adapter is explicitly bound, host policy allows the complete request, and grant lifetime is positive and no longer than 300 seconds.

The host receives an opaque single-use grant. `execute(executor, token)` requires the exact Owner identity, a nonexpired grant and a fresh host policy check. Consumption is atomic in-process before the adapter starts. Invalid, forged, wrong-owner, revoked, expired or cancelled grants do not invoke the handler. A grant cannot be widened by mutating a source dict or parsed payload. `cancel(token)` prevents invocation; it cannot undo already-started external effects.

Adapter errors consume the grant, emit a sanitized failure and do not retry or fallback. Do not automatically issue a fresh grant after uncertain effects: reconcile using the mission ledger and native task identity. Grant state is in memory and fails closed after restart; this is not durable exactly-once delivery of arbitrary external operations.

## Routing, audit and limitations

The result separates requested provider/model from trusted-adapter resolved and observed values. An `AdapterResult` carries provenance captured by a real adapter. A plain returned dict does not supply model provenance; absent values stay null. Tests use explicit fixture strings, never simulated real-provider evidence.

The gate's bounded in-memory audit records only canonical principal, mission/task/capability identity and lifecycle status. It excludes payloads, target values, grant tokens and raw adapter exception messages. Supplying `audit_sink=room.capture_access` additionally persists mission-associated access events in the dedicated Planning Room ledger. A sink failure blocks a new effect before an adapter is invoked; failure recording completion after an effect requires reconciliation, not retry. Unknown forged-token events have no authenticated mission association and stay in the bounded local audit. Native access-audit interception still needs host integration. The gate does not intercept tools called outside this API, implement OS isolation, create profiles or activate native delegation. Per-profile isolation and native adapter acceptance remain rollout gates.

## Minimal test evidence

`python -m unittest discover -s tests -p test_execution.py -v` passes seven focused scenarios: admitted Owner action, cross-realm/forged denial and sanitized audit, expiry/revocation/cancellation/wrong executor, valid/denied orchestration, requested/resolved/observed distinction, adapter failure without retry and duplicate-ownership rejection. Handler fixtures are local deterministic doubles; no native tool or provider was called.
