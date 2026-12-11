# Native execution safety gate after scoped authentication

## Decision

**BLOCKED for real missions through the current gateway-backed execution path.** Scoped provider authentication is passed; it is no longer the blocker. No production callback is made permissive, no native tool is enabled and no inference is attempted to test a known-unsatisfied prerequisite.

The parent verified the decisive installed-source paths below after the independent read-only review. This assessment applies to the current Hermes 0.22.7 installation, not a claim about every future release. No gateway/core file, budget setting or deployment was changed by this review.

## Verified controls and counterexamples

| Control | Verified semantics and acceptance consequence |
| --- | --- |
| `agent.api_max_retries` | `agent/agent_init.py:1340-1345` clamps to at least one. Setting 1 gives one ordinary attempt; setting 0 is not a universal retry-off switch. |
| Recovery before ordinary retry count | `agent/turn_api_error.py:145-152` returns `continue` after recovery before incrementing the ordinary counter. Therefore ordinary-attempt limit 1 cannot prove no API reissue. |
| `agent.auto_recovery_cycles` | `agent/agent_init.py:1346-1351` clamps to >=0; 0 disables that post-exhaustion ladder only. It does not disable all format/empty/thinking recovery. |
| Empty-response guard | `agent/empty_response_guard.py:229-237` selects a normal or reduced retry budget; disabling the guard restores the normal budget rather than setting zero. Do not invent a zero-recovery YAML switch. |
| Primary OpenAI-compatible SDK retry default | `agent/agent_runtime_helpers.py:2032-2040` sets SDK `max_retries` to 0 by default. The config-default comment suggesting SDK retries of 2 is stale for this primary path. Hermes-level recovery remains separate. This is not proof of a user-facing SDK YAML key or no auxiliary/proxy retries. |
| Native run budget | `agent/chat_completion_helpers.py:678-700` caps only implicit stale timeouts with a 60-second floor and allows explicit timeout settings to win. Together with the gateway-owned execution path, the requested profile budget/client timeout does not prove a hard worker deadline. |
| `pre_tool_call` outer dispatch failure | `agent/tool_executor.py:661-675` explicitly returns no block when outer hook dispatch raises. A well-behaved plugin returning `block` does not make this outer layer fail closed. It cannot be the sole single-use mission-grant boundary. |

The existing adapter correctly denies missing/failed verification before spawn. Its subprocess timeout controls only its own client process group, not necessarily the gateway-owned task. A single wrapper launch and an empty fallback list do not establish one provider request, a hard cancellation boundary or no auxiliary/empty/format recovery.

## Authority and preserved state

- The official `secrets.command` provider link remains restricted to the exact eight profiles and one existing credential, with no file copies or unrelated grants.
- All native execution toolsets remain denied. Advanced Delegation stays installed/enabled only on Olympus Hermes, but its native execution tool is not exposed.
- Current native budget/retry settings were not changed merely to make a readiness flag appear green. Local temporary-grant/audit/realm boundaries remain intact.
- No LLM mission, native board write, Telegram change, service restart or paid route occurred. The prior one-request metadata authentication remains the only new live provider operation.

## Safe alternatives, not executed

The preferred next development path is a reviewed isolated execution path or supported upstream/native correction that can demonstrate **at the actual invocation boundary**:

1. A second inference request is denied even during format, empty, auxiliary and fallback recovery; proxy behavior is independently accounted for.
2. Deadline/cancellation targets the owned worker and reconciles any already-started remote effect, not only a detachable client.
3. Grant absence, expiry, replay and enforcement errors block before the tool/child invocation; no reliance solely on fail-open observers.
4. The selected route is demonstrably nonpaid under the current authorization, with real provider/model receipts preserved when available.

Develop/validate against local controlled fault fixtures before one real pilot. Do not patch the active gateway, create a duplicate service, switch to the unsafe direct oneshot/YOLO path, weaken the verifier, or substitute a raw SDK call while claiming it is the requested governed Hermes mission. Any production/core activation or changed security contract needs its applicable approval.

A separate alternative is an explicit user-approved change to the no-retry/deadline contract accepting native bounded recovery semantics. It is **not approved**, is not the preferred way to satisfy a safety requirement, and must never be inferred from provider-link authorization. Paid routes remain unauthorized either way.

## Targeted verification

The existing default/failed-attestation and explicit-tool-policy tests are the relevant offline checks: missing/false/erroring native verification must not spawn a process. They are checked after the source review; no model call is used to probe a failed gate. The broad historical suites and deployment audits are not repeated.

The source findings are sufficient to retain denial even if a hypothetical simple successful prompt would happen not to retry. A successful happy-path inference would not prove these failure-path guarantees.
