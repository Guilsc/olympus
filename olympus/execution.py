"""Host-only capability boundary; no default native/provider execution adapters."""

from collections import deque
from dataclasses import dataclass
import secrets
from threading import RLock
import time

from .contracts import ContractError, ExecutionRequest, ROLES, validate_governance


class PermissionDenied(PermissionError):
    """Denied without exposing task payloads, provider errors or grant tokens."""


class ExecutionFailed(RuntimeError):
    """Adapter failure; never retried or silently routed elsewhere."""


@dataclass(frozen=True)
class AdapterResult:
    output: object
    resolved_provider: str | None = None
    resolved_model: str | None = None
    observed_provider: str | None = None
    observed_model: str | None = None


@dataclass(frozen=True)
class _Grant:
    request: ExecutionRequest
    expires: float


class DispatchGate:
    """Only a trusted host may construct this object and supply its authorizer.

    Identity arguments must come from authenticated host/session metadata, never
    model JSON. In-memory single-use grants fail closed after host restart.
    """

    def __init__(self, registry, handlers, *, authorize, clock=time.monotonic, audit_sink=None):
        if audit_sink is not None and not callable(audit_sink):
            raise TypeError("Invalid host audit sink")
        self._audit_sink = audit_sink
        if not callable(authorize):
            raise TypeError("A host authorizer is required")
        self.registry = registry
        self._handlers = dict(handlers)
        for key, handler in self._handlers.items():
            registry.get(key)
            if not callable(handler):
                raise TypeError("Invalid host adapter")
        self._authorize = authorize
        self._clock = clock
        self._grants = {}
        self._audit = deque(maxlen=1000)
        self._lock = RLock()

    @property
    def audit(self):
        with self._lock:
            return [dict(item) for item in self._audit]

    def _record(self, status, principal, request=None):
        event = {
            "status": status, "principal": principal if isinstance(principal, str) and principal in ROLES else None,
            "mission_id": request.mission_id if request else None,
            "task_id": request.task_id if request else None,
            "capability": request.capability if request else None,
        }
        self._audit.append(event)
        if self._audit_sink is not None:
            try:
                self._audit_sink(dict(event))
            except Exception:
                raise ExecutionFailed("Audit persistence failed; no new effect authorized; reconcile any earlier effect") from None

    def issue(self, principal, request, *, governance=None, ttl=60):
        with self._lock:
            if not isinstance(request, ExecutionRequest):
                raise ContractError("An execution contract is required")
            # Revalidate even directly constructed dataclasses at this boundary.
            request = ExecutionRequest.parse({
                "schema_version": "1.2", "mission_id": request.mission_id,
                "task_id": request.task_id, "owner": request.owner,
                "capability": request.capability, "target": request.target,
                "mode": request.mode, "payload": request.payload,
                "requested_route": {"provider": request.requested_provider, "model": request.requested_model},
            })
            if isinstance(ttl, bool) or not isinstance(ttl, (int, float)) or not 0 < ttl <= 300:
                raise ContractError("Invalid grant lifetime")
            try:
                owner_allowed = self.registry.permits(request.owner, request.capability)
                admission = principal == request.owner if request.mode == "direct" else principal == "orchestrator" and validate_governance(governance) == "proceed"
                allowed = owner_allowed and admission and request.capability in self._handlers and self._authorize(principal, request) is True
            except Exception:
                # Untrusted policy/provider errors must not escape as grant evidence.
                self._record("denied", principal, request)
                raise PermissionDenied("Host admission denied") from None
            if not allowed:
                self._record("denied", principal, request)
                raise PermissionDenied("Host admission denied")
            token = secrets.token_urlsafe(32)
            self._record("granted", principal, request)
            self._grants[token] = _Grant(request, self._clock() + ttl)
            return token

    def cancel(self, token):
        with self._lock:
            grant = self._grants.pop(token, None)
            if grant is not None:
                self._record("cancelled", None, grant.request)
            return grant is not None

    def execute(self, principal, token):
        with self._lock:
            grant = self._grants.get(token) if isinstance(token, str) else None
            if grant is None or principal != grant.request.owner or self._clock() >= grant.expires:
                if grant is not None and self._clock() >= grant.expires:
                    del self._grants[token]
                self._record("denied", principal)
                raise PermissionDenied("Invalid, expired or unauthorized grant")
            # Recheck revocation before consumption and all side effects.
            try:
                authorized = self._authorize(principal, grant.request) is True
            except Exception:
                authorized = False
            if not authorized:
                del self._grants[token]
                self._record("denied", principal, grant.request)
                raise PermissionDenied("Host authority revoked")
            del self._grants[token]
            self._record("started", principal, grant.request)
        try:
            value = self._handlers[grant.request.capability](grant.request)
        except Exception:
            with self._lock:
                self._record("failed", principal, grant.request)
            raise ExecutionFailed("Adapter failed; grant consumed; reconcile before any new attempt") from None
        result = value if isinstance(value, AdapterResult) else AdapterResult(value)
        with self._lock:
            self._record("completed", principal, grant.request)
        return {
            "status": "completed", "mission_id": grant.request.mission_id,
            "task_id": grant.request.task_id, "owner": grant.request.owner,
            "capability": grant.request.capability, "output": result.output,
            "routing": {"requested_provider": grant.request.requested_provider,
                        "requested_model": grant.request.requested_model,
                        "resolved_provider": result.resolved_provider,
                        "resolved_model": result.resolved_model,
                        "observed_provider": result.observed_provider,
                        "observed_model": result.observed_model},
        }
