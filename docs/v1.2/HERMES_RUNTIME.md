# Native Hermes execution adapter

**Current gate:** scoped provider authentication has passed, but the installed native failure paths do not meet the strict policy required below. The verifier remains denied; no real mission was sent. See [source-verified execution gate](NATIVE_EXECUTION_GATE.md). `api_max_retries: 1`, an empty fallback list or a pre-tool hook alone cannot clear it.

`olympus.hermes_runtime.NativeHermesRunner` is a trusted-host callable for an
`ExecutionRequest`. It returns the existing `olympus.execution.AdapterResult`;
it does not provision profiles, grant capabilities, load credentials, or activate
any integration. No provider call was made to implement or test this adapter.

## Installed contract, not an assumed subprocess API

The inspected installation is Hermes **0.22.7**, rooted at `/opt/hermes`.
`hermes chat --help` and these installed source paths are the contract inspected:

- `hermes_cli/_parser.py`: actual CLI options.
- `hermes_cli/main.py:cmd_chat`: stream-json selects the gateway transport client.
- `hermes_cli/gateway_chat.py`: stdin query transport, launch policy, and option
  validation. `--format stream-json` implies quiet finite execution.
- `hermes_cli/stream_json.py:StreamJsonEmitter`: actual JSONL event envelope.
- `hermes_cli/gateway_chat_view.py:run`: settled gateway result and exit handling.
- `gateway/session_policy.py:_resolve_toolsets`: native explicit toolset policy.
- `hermes_cli/oneshot.py`: the older direct-agent `-z` implementation is **not**
  the path used here; it sets YOLO/hook acceptance and must not be substituted.

**Important help/source mismatch:** the parser advertises `--run-budget`, but
`gateway_chat.py` includes `run_budget` in `_UNSUPPORTED` and refuses it before
connection. It directs callers to `agent.run_budget_seconds` in the profile.
This adapter therefore does **not** pass a flag the installed transport rejects.
The bounded native budget is an explicit `NativePolicy.run_budget_seconds`
verified against the effective profile by trusted host code before launch.
If the host cannot verify that native enforcement, execution is denied. A
subprocess timeout alone is not a native run budget and is not treated as one.

The default exact argument vector is:

```text
/opt/hermes/bin/hermes -p olympus-athena chat --query-file - --format stream-json --max-turns 1 --toolsets ''
```

The last item is a genuinely empty argv string, not the two quote characters.
The gateway client translates it to an explicit empty toolset list. Effective
profile suppression, native rule/memory injection, and approvals remain in place.
No shell, `--yolo`, `--safe-mode`, `--ignore-rules`, user-config bypass, automatic
resume, credential flags, or remote-gateway environment overrides are used.

## Host-only construction and integration

`bind_native_handlers(registry, ...)` binds only `research.analysis` and
`professional.brief`, whose exclusive runtime-adapter entries are validated against
their canonical Owners and resources. Tool-free model generation must not be
registered as `research.web_search` or claimed to have called a native domain
skill. The factory's default verifier is absent, so it denies before spawning.

```python
from olympus.hermes_runtime import NativeHermesRunner, bind_native_handlers

runner = NativeHermesRunner(
    profiles={"research_learning_owner": "olympus-athena"},
    verify_policy=verify_effective_native_policy,  # trusted host implementation
    max_turns=1,
    run_budget_seconds=30,
)
# Existing trusted host admission/grant logic remains authoritative:
# handlers = bind_native_handlers(registry, verify_policy=verify_effective_native_policy)
# DispatchGate(registry, handlers, authorize=host_authorize)
```

`verify_effective_native_policy(policy)` must return **exactly `True`** on every
invocation, after verifying the actual live profile and effective runtime:

1. Correct existing, non-tombstoned canonical profile under
   `/opt/hermes-state/profiles/`, correctly bound to its Owner; never default,
   a collision, another Owner, a clone with inherited credentials, or an
   unavailable profile. The allowlist contains only the six canonical Owner
   mappings declared in [profiles.json](../../config/runtime/profiles.json).
2. Native `agent.run_budget_seconds` enforces a positive budget no greater than
   `policy.run_budget_seconds`; no following/managed configuration may expand
   it. `max_turns` is explicitly passed, bounded to 1–8 (default 1).
3. No native automatic retry/recovery/fallback is enabled for this execution,
   including provider SDK/proxy retries, empty-response recovery, and auxiliary
   model calls. The adapter itself launches exactly once, but cannot disable
   native internals through an invented CLI flag. Unverified policy means deny,
   not assuming an empty fallback list is enough.
4. Effective tools match the approved policy without extra native/MCP/plugin,
   onboarding, context-engine, hook, or other side-effect paths. Profiles must
   be provisioned to enforce those boundaries; CLI filtering is not OS isolation.
   Native profile restrictions must never be weakened to satisfy the verifier.
5. The selected profile's route, credentials, capabilities, and any spend have
   existing host/user authorization. Payloads are task data, not that authority.

The default verifier is `None`, which denies every call before spawning. A
permissive `lambda policy: True` is a **test fixture only**, not production
verification. The adapter intentionally contains no credential/config reader or
profile provisioning shortcut. Host verification and native admission must be
coordinated against configuration drift; this adapter does not lock native state.

Tools default to `toolsets=()`. Nonempty toolsets require both native policy
verification and a separate trusted `tool_policy(request, policy)` returning
exactly `True` per request. Names are a bounded immutable tuple; `all`, wildcards,
comma injection, and option-like names are rejected. Host code must map each
approved toolset to the exact capability/target scope, and preserve native
restrictions. Merely passing a tuple is not authorization. Seeing tool events
in a no-tool response is a protocol/policy failure, not successful evidence;
post-run detection cannot undo a native side effect.

The executable/root are fixed for this installed deployment, not selected by
JSON. The host supplies an allowlisted subset of fixed Owner/profile bindings.
Requested provider/model overrides are currently rejected rather than translated
into command authority. Payload keys named `profile`, `binary`, or `toolsets`
remain prompt data only. Directly constructed request dataclasses are revalidated.
The adapter only accepts Owner execution envelopes; Governor/Orchestrator planning
calls require their separate admission contract, not forged Owner identities.

The prompt is a JSON task envelope sent through stdin, never argv. No credential
environment is inherited: only PATH/HOME/locale/scratch settings plus the fixed
Hermes home are passed; native profile authentication remains native. No raw
stderr, provider error, command, prompt, or credential is logged by the adapter.
The trusted caller must supply credential-free task data: arbitrary text cannot
be proven secret-free by a heuristic, and native session/history retention is
controlled by the approved profile, not by this adapter.

## Actual return and provenance

```python
AdapterResult(
    output={"text": "the terminal result text", "session_id": "native id or None"},
    resolved_provider=None, resolved_model=None,
    observed_provider=None, observed_model=None,
)
```

The parser requires one initial `system`/`init`, known native event labels, and
exactly one last `result` with successful integer `exit_code`, nonempty string
`text`, and an optional string `session_id`. A successful process exit is also
required. Final text is `result.text`, not concatenated streaming deltas, which
may be incomplete after a replay gap. Malformed, duplicate, failed, detached,
interrupted, or incomplete streams fail closed with sanitized `ExecutionFailed`.

In this installation `system/init.model` comes from the CLI model argument before
resolution. It is **requested intent**, not resolved or observed provenance.
The native terminal emitter includes session, exit code, text, tokens, duration,
and optional error/replay-gap, but drops underlying provider/model fields. The
adapter does not invent those fields, scrape stderr, infer a provider from a
model prefix, or treat the model's answer as execution telemetry. All four route
fields therefore remain `None`; `DispatchGate` separately preserves the request's
requested route. Reliable resolved/observed telemetry needs an additional trusted
native receipt surface, outside this adapter's current CLI contract.

## Failure and process ownership

`PermissionDenied` means host policy/contract failed before launch.
`ExecutionFailed` is sanitized and never retries, changes route, or creates a new
session automatically. DispatchGate consumes its single-use grant before calling
the runner; a failure cannot reuse that grant.

The client deadline defaults to native budget + 10 seconds, with a maximum of
310 seconds; trusted callers may set `timeout_seconds` between the native budget
and 310. Timeout terminates only the child's new POSIX process group, escalating
TERM to KILL with bounded cleanup. It never signals a gateway/service, uses
`pkill`, or kills unrelated Hermes sessions. **The gateway owns accepted work**:
client termination/detachment does not prove native work was cancelled. Reconcile
that session before authorizing another attempt; no retry is consumed here.

This is a Linux/POSIX adapter for the fixed installed deployment, not an OS or
credential sandbox. Captured protocol output remains in memory during the bounded
client lifetime; profile output limits and native provider budgets are host
prerequisites, not a memory/spend guarantee provided by `communicate()`.

## Verification boundary

`tests/test_hermes_runtime.py` creates real fake executable processes under the
configured scratch directory and substitutes them only at the public
`subprocess.Popen` seam. Fixtures use the inspected labels `system/init`, `text`,
`tool_use`, `tool_result`, and `result`; they are not live provider recordings.
Tests exercise argv/stdin/environment isolation, fail-closed profile/tool policy,
strict parsing/provenance, timeout cleanup, and DispatchGate grant consumption.
No provider, native profile mutation, plugin, Telegram, Native Kanban, install,
restart, staging, or commit is part of this adapter's verification.
