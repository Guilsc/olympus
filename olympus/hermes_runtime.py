"""Trusted-host native Hermes callable; no profile provisioning or implicit authority."""

from dataclasses import dataclass
import json
import os
import re
import signal
import subprocess
from types import MappingProxyType

from .contracts import ExecutionRequest
from .execution import AdapterResult, ExecutionFailed, PermissionDenied


PROFILES = MappingProxyType({
    "professional_delivery_owner": "olympus-apollo",
    "research_learning_owner": "olympus-athena",
    "personal_life_owner": "olympus-hestia",
    "systems_automation_owner": "olympus-hephaestus",
    "experimentation_owner": "olympus-prometheus",
    "creative_media_owner": "olympus-aphrodite",
})


def bind_native_handlers(registry, **policy_options):
    """Bind model generation only to its registered runtime capabilities.

    No native web/search skill is impersonated by a tool-free model call.
    Missing trusted policy verification continues to deny before process launch.
    """
    bindings = {
        "research.analysis": ("research_learning_owner", "olympus.hermes_runtime.research_analysis"),
        "professional.brief": ("professional_delivery_owner", "olympus.hermes_runtime.professional_brief"),
    }
    handlers = {}
    for capability_id, (owner, resource) in bindings.items():
        entry = registry.get(capability_id)
        if entry.owner != owner or entry.kind != "runtime_adapter" or entry.resource != resource:
            raise ValueError("Native runtime registry binding differs")
        handlers[capability_id] = NativeHermesRunner(profiles={owner: PROFILES[owner]}, **policy_options)
    return handlers


@dataclass(frozen=True)
class NativePolicy:
    """Exact policy a trusted host must verify against the effective native profile."""

    profile: str
    max_turns: int
    run_budget_seconds: float
    toolsets: tuple[str, ...]


class NativeHermesRunner:
    """Inject as a DispatchGate handler, never construct from model-supplied JSON.

    verify_policy(policy) must return exactly True after checking live profile
    identity/readiness, effective native budget, no retries/fallbacks, and tools.
    None (the default) denies every invocation. See docs/v1.2/HERMES_RUNTIME.md.
    """

    def __init__(self, *, profiles, verify_policy=None, max_turns=1,
                 run_budget_seconds=30, timeout_seconds=None, toolsets=(), tool_policy=None):
        self._profiles = MappingProxyType(dict(profiles))
        if any(role not in PROFILES or name != PROFILES[role]
               for role, name in self._profiles.items()):
            raise ValueError("Invalid native profile allowlist")
        if type(max_turns) is not int or not 1 <= max_turns <= 8:
            raise ValueError("Invalid native turn limit")
        if (type(run_budget_seconds) not in (int, float)
                or not 0 < run_budget_seconds <= 300):
            raise ValueError("Invalid native run budget")
        if verify_policy is not None and not callable(verify_policy):
            raise ValueError("Invalid native policy verifier")
        if timeout_seconds is None:
            timeout_seconds = run_budget_seconds + 10
        if (type(timeout_seconds) not in (int, float)
                or not run_budget_seconds <= timeout_seconds <= 310):
            raise ValueError("Invalid native client timeout")
        if (not isinstance(toolsets, tuple) or len(toolsets) > 16
                or any(not isinstance(name, str) or name == "all"
                       or not re.fullmatch(r"[a-z][a-z0-9_-]{0,63}", name) for name in toolsets)):
            raise ValueError("Invalid native tool allowlist")
        if tool_policy is not None and not callable(tool_policy):
            raise ValueError("Invalid trusted tool policy")
        self._verify_policy = verify_policy
        self._max_turns = max_turns
        self._run_budget = run_budget_seconds
        self._timeout = timeout_seconds
        self._toolsets = toolsets
        self._tool_policy = tool_policy

    def __call__(self, request):
        if not isinstance(request, ExecutionRequest):
            raise PermissionDenied("An execution contract is required")
        try:
            request = ExecutionRequest.parse({
                "schema_version": "1.2", "mission_id": request.mission_id,
                "task_id": request.task_id, "owner": request.owner,
                "capability": request.capability, "target": request.target,
                "mode": request.mode, "payload": request.payload,
                "requested_route": {"provider": request.requested_provider, "model": request.requested_model},
            })
        except (ValueError, TypeError, RecursionError):
            raise PermissionDenied("Invalid execution contract") from None
        profile = self._profiles.get(request.owner)
        if profile is None:
            raise PermissionDenied("Native profile not allowlisted")
        # Route strings in the envelope are intent, never permission for an override.
        if request.requested_provider is not None or request.requested_model is not None:
            raise PermissionDenied("Native route override not authorized")
        policy = NativePolicy(profile, self._max_turns, self._run_budget, self._toolsets)
        try:
            verified = self._verify_policy is not None and self._verify_policy(policy) is True
        except Exception:
            verified = False
        if not verified:
            raise PermissionDenied("Native profile policy not verified")
        if self._toolsets:
            try:
                tools_allowed = self._tool_policy is not None and self._tool_policy(request, policy) is True
            except Exception:
                tools_allowed = False
            if not tools_allowed:
                raise PermissionDenied("Native tools not authorized")
        try:
            prompt = json.dumps({"mission_id": request.mission_id, "task_id": request.task_id,
                                 "owner": request.owner, "capability": request.capability,
                                 "target": request.target, "payload": request.payload},
                                ensure_ascii=False, allow_nan=False).encode("utf-8")
        except (ValueError, UnicodeError):
            raise PermissionDenied("Invalid execution prompt") from None
        command = ["/opt/hermes/bin/hermes", "-p", profile, "chat", "--query-file", "-",
                   "--format", "stream-json", "--max-turns", str(self._max_turns),
                   "--toolsets", ",".join(self._toolsets)]
        # No inherited credential, bypass, remote-gateway or model-routing environment.
        env = {key: os.environ[key] for key in ("PATH", "HOME", "LANG", "LC_ALL", "TMPDIR")
               if key in os.environ}
        env["HERMES_HOME"] = "/opt/hermes-state"
        try:
            process = subprocess.Popen(command, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE,
                                       env=env, start_new_session=True)
        except OSError:
            raise ExecutionFailed("Native launch failed; no retry") from None
        try:
            stdout, _ = process.communicate(prompt, timeout=self._timeout)
        except subprocess.TimeoutExpired:
            self._terminate(process)
            raise ExecutionFailed("Native client timed out; reconcile gateway work; no retry") from None
        except (OSError, UnicodeError):
            self._terminate(process)
            raise ExecutionFailed("Native transport failed; reconcile gateway work; no retry") from None
        if process.returncode != 0:
            raise ExecutionFailed("Native execution failed; reconcile gateway work; no retry")
        try:
            events = [json.loads(line) for line in stdout.splitlines() if line.strip()]
            if not events or events[0].get("type") != "system" or events[0].get("subtype") != "init":
                raise ValueError
            if any(event.get("type") not in ("text", "tool_use", "tool_result", "result")
                   for event in events[1:]):
                raise ValueError
            if not self._toolsets and any(event.get("type") in ("tool_use", "tool_result") for event in events):
                raise ValueError
            results = [event for event in events if event.get("type") == "result"]
            if len(results) != 1 or events[-1] is not results[0]:
                raise ValueError
            result = results[0]
            if (type(result.get("exit_code")) is not int or result["exit_code"] != 0
                    or result.get("error") or not isinstance(result.get("text"), str)
                    or not result["text"].strip()):
                raise ValueError
            session = result.get("session_id")
            if session is not None and not isinstance(session, str):
                raise ValueError
            session = session or None
        except (ValueError, TypeError, AttributeError, UnicodeError, RecursionError):
            raise ExecutionFailed("Invalid native result; reconcile gateway work; no retry") from None
        # Init.model is CLI intent; native stream-json drops resolved/observed route fields.
        return AdapterResult({"text": result["text"], "session_id": session})

    @staticmethod
    def _terminate(process):
        # This session/group belongs to our child, never the gateway owner or other agents.
        for sig in (signal.SIGTERM, signal.SIGKILL):
            try:
                os.killpg(process.pid, sig)
            except ProcessLookupError:
                pass
            try:
                process.communicate(timeout=1)
                if sig == signal.SIGKILL:
                    return
            except (subprocess.TimeoutExpired, OSError):
                continue
        for stream in (process.stdin, process.stdout, process.stderr):
            if stream is not None:
                stream.close()
