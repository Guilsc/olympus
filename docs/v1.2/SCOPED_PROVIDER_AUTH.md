# Scoped OmniRoute provider linkage

## Mechanism and attribution

Hermes 0.22.7 officially supports [`secrets.command`](https://hermes-agent.nousresearch.com/docs/user-guide/secrets/) as an external secret **resolution** source, including user-authored helpers. It does not provide a built-in `share_from: default` property. The installed implementation is `agent/secret_sources/command.py`; per-profile hydration/composition is implemented by `hermes_cli/env_loader.py` and `agent/secret_scope.py`.

This implementation uses that official extension with the explicit project helper `olympus/provider_secret_helper.py`. The hook is native; the restricted resolver is Olympus code, not an undocumented built-in cross-profile credential API. No new secret manager, credential file, symlink, copied auth store or environment inheritance is substituted for native scope enforcement.

The existing default credential remains its sole persistent source. This was checked without printing values. No external vault was already configured; no vault client or service was installed. Administrator-managed global environment injection was rejected because it would grant broader profile access than the authorized eight.

## Scope and data flow

Only the eight exact canonical Olympus profile homes can resolve only `custom:omniroute-vps`'s existing credential-variable reference. The helper:

1. Rejects an unlisted home, home/identity/config/source symlinks, unknown requested credential key and mismatched canonical identity before reading credential material.
2. Reads native root/profile config with the installed native reader, not a JSON-only parser.
3. Requires the exact authorized provider/key reference and identical HTTPS endpoint with no URL userinfo. Endpoint or provider drift fails closed.
4. Reads the existing source through Hermes's native dotenv tokenizer and returns only the selected variable. No unrelated provider, Telegram or other service secret is exported. Missing, multiline, non-ASCII or values that the native command parser could alter are refused, never normalized.
5. Emits the one value only to the pipe captured by native `CommandSource`. The native source discards helper stderr and enforces configured timeout/output limits. Native per-home hydration stores the value in memory for that profile; no profile secret file receives a copy.

**Never run the helper directly through a terminal or log its stdout.** A successful helper response contains a credential. Use native hydration/resolver probes that print only safe names/counts/booleans.

The configured command contains only a fixed interpreter and helper path. `override_existing` is false, timeout is five seconds and no model/task argument reaches the helper. No secret value appears in a command, prompt, commit or evidence record.

Native process/profile isolation is not an operating-system sandbox against arbitrary trusted host code running as the same Unix user. All eight profiles retain deny-default tools, no copied skills/auth, no autonomous jobs, no paid fallback, isolated memory and the existing delegation allowlist. Supplying provider authentication does not grant tool execution or mission authority.

## Staged live validation

[Sanitized evidence](evidence/scoped-provider-auth.json) records the verified results:

- Zeus first: native hydration yielded exactly one variable; native profile scope contained exactly that variable; native provider resolver became ready.
- One authenticated HTTPS metadata request, `GET /models`, succeeded through the selected native-resolved provider. The SDK used `max_retries=0`; redirects and environmental proxy inheritance were disabled for the probe. The request counter was exactly one. The requested logical route was advertised. No model generation was requested.
- Only after that success: configured Hermes, then Apollo/Athena, then the other four Owners. Each native scope yielded exactly one variable and each native resolver became ready. No additional HTTP or inference request was sent.
- Read back all eight native source configurations, unchanged blank profile `.env` files, absence of copied `auth.json`, empty fallbacks and the deny-default policy. For the seven subsequent profiles the config outside `secrets` was compared byte-independent as native data and remained identical.

The metadata request proves authentication, not a real mission, provider inference, observed model identity or the financial properties of a future `free-auto` inference. No paid route or fallback was authorized. Actual no-charge model routing, native budget/retry policy and per-call host grants remain prerequisites for the pilot.

## Tests and operational limits

Four focused tests cover one-key export from a single source, no credential-file creation, unauthorized profiles/keys/symlinks, provider/endpoint drift and malformed values. Negative fixture tests do not read production credentials. Native hydration and the one metadata request are separate actual live evidence, not mocked success.

Native secret-source caches and already-built clients can retain values in memory. Disabling the source in config does not prove immediate revocation of an existing turn/client. A revocation/rotation procedure must quiesce affected turns, use supported per-home cache refresh/reset and rebuild affected clients; do not claim a service restart is required or perform one without approval. The source files remain unchanged and unique throughout.

The implementation does not bypass `NativeHermesRunner`'s default policy refusal, enable native `delegate_task`, authorize a paid route, create a Group Chat, alter Telegram or write Native Kanban. The [budget/retry/grant review](NATIVE_EXECUTION_GATE.md) is now complete and blocks the current execution path before any real mission; authentication success does not clear those independent failure-path gates.
