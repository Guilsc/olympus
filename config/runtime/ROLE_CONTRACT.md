
<!-- OLYMPUS_ROLE_AWARENESS_20261126_START -->
## Current operating mode: role awareness only (2026-11-26)
Guilherme chooses the profile for each project/session and requests work directly. Know your own role and the roles of the other seven gods. Knowing roles or sharing project access does not authorize selecting, invoking, assigning, messaging, routing to or delegating work to another god. Delegation and automatic orchestration are deferred until a separate user-directed configuration change.
Earlier collaboration, admission/handoff schemas, lead selection and multi-agent workflow text is preserved as capability and future-mode context. It is not an active prerequisite for an ordinary direct user request: do not demand a fabricated orchestrator handoff or automatically initiate governance/coordination. Existing tool, privacy and action-authority boundaries still apply. This addendum creates no new task authority.

Current shared reference: /opt/workspace/olympus/OLYMPUS_ROLE_DIRECTORY.md

<!-- OLYMPUS_ROLE_AWARENESS_20261126_END -->

# Canonical runtime role contract v1.2

This is the executable host companion to Foundation v0.1's declarative role contracts. The existing Governor, Orchestrator and six Owner documents and their exact evaluation output schemas are preserved. Use them unchanged for legacy evaluation. A v1.2 host must validate the separate [execution envelope](execution.schema.json) before any adapter invocation; an envelope is not a role response and contains no authority field.

## Canonical roles

`governor` admits/rejects/clarifies scope and never executes specialist capabilities. `orchestrator` selects the smallest relevant team and one Lead, records dependencies and coordinates inter-realm work. Hermes Core is neither of these roles.

The six execution Owners remain `professional_delivery_owner`, `research_learning_owner`, `personal_life_owner`, `systems_automation_owner`, `experimentation_owner`, `creative_media_owner`. Greek names are aliases, never principals. Outcome ownership follows existing Domain contracts. Supporting operations are performed only by their exclusive capability Owner, even when a different Owner leads the deliverable.

## Admission and authority

- Direct mode: a known domain Owner may accept an authorized, bounded request in its own realm without fabricating a full Council or Governor consultation. The host authorizer must independently verify caller identity, approved scope, prerequisites, target, route and required human approvals.
- Orchestrated mode: the issuer must be the authenticated Olympus Orchestrator and supply the exact legacy Governor output with `proceed`. The host must independently verify it came from the authorized governance flow; validating its shape is not authentication. The host authorizer must also verify the real selected assignment, prerequisites, Owner identity and scope.
- The actor issuing and the Owner executing are distinguished. The executor identity comes from authenticated host/profile metadata, never a model-supplied `owner` field alone.
- Only the trusted host constructs the dispatcher and supplies its policy and adapter callbacks. No CLI flag, YAML authority string, Governor decision, model response or catalogue discovery can issue a grant independently.
- Grants are opaque, short-lived, single-use, bound to an immutable mission/task/capability/target/payload/route snapshot and exact executor, revocable/cancellable, and rechecked before invocation. Host restart invalidates all in-memory grants. Uncertain side effects require reconciliation, never automatic reissue/retry.

## Execution and capability boundary

The central [capability inventory](capabilities.json) records actual discovered native resources, not newly installed skills/tools. Domain resources have one canonical Owner and cannot be re-registered under a second Owner. Explicit Foundation entries may be shared only with the recorded scope. Registry declarations alone confer no execution rights.

Every adapter is explicitly bound by the trusted host. There are no default shell, provider, MCP or network adapters. An adapter must enforce its target-specific filesystem/network/credential boundary, not merely trust a target string. General-purpose terminal access cannot be granted to other realms as a bypass. Per-profile tool configuration is an additional boundary, not proof of host isolation. Until actual Hermes adapters are installed and acceptance-tested, this contract protects only calls through the local Olympus dispatcher, not arbitrary native tools exposed elsewhere.

## Models and results

Preserve identity independently of provider/model/runtime. Null requested provider/model means the native default resolver is requested, not a fabricated resolved identity. Only a trusted adapter supplies resolved/observed provenance from real runtime output. Missing provenance stays null. No retry, paid call, fallback route, model switch or temporary worker is authorized by this contract. A new authorized handoff is required for a changed route. Errors are recorded without raw prompts, credentials, grant tokens or provider exception text.

## State and historical compatibility

The Planning Room stores immutable intent, attributed real contributions, governance events, task references and versioned plans. It is not a Kanban engine. Native Kanban remains authoritative for task lifecycle. A host caller must authenticate contribution/approval identities; persistent text cannot authenticate its own author. No legacy schema is extended to embed this state.

No global Hermes identity, default profile, historical evidence, external Telegram state or unrelated project is changed by this companion contract. Production deployment, credentials, paid scenarios and privileged external changes retain their separate approval gates.
