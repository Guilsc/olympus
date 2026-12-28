"""Isolated, persistent execution authority; never activates native production work."""

from contextlib import contextmanager
from dataclasses import asdict, dataclass
import hashlib
import json
import math
import os
from pathlib import Path
import queue
import secrets
import sqlite3
import threading
import time
from uuid import uuid4

from .contracts import ExecutionRequest, identifier, validate_governance
from .execution import DispatchGate, ExecutionFailed, PermissionDenied


@dataclass(frozen=True)
class AttemptLimits:
    model: int = 1
    recovery: int = 0
    tool: int = 1
    mission: int = 1

    def __post_init__(self):
        if any(type(value) is not int or not 0 <= value <= 32 for value in asdict(self).values()) or self.mission != 1:
            raise ValueError("Invalid isolated attempt limits; mission replay is not supported")


def _digest(value):
    return hashlib.sha256(json.dumps(value, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class ExecutionSupervisor:
    """Trusted-host API with no public/model-facing admission or credential endpoint.

    Every permitted provider/tool effect must pass this boundary. Existing native
    paths that cannot establish that mediation remain blocked, not wrapped as safe.
    """

    def __init__(self, path, *, dispatcher: DispatchGate | None, authorize, capacity_units=10, clock=time.time,
                 monotonic=time.monotonic, receipt_verifier=None, cancel_timeout=0.2):
        self.path = Path(path)
        if self.path.suffix != ".sqlite3" or self.path.is_symlink() or self.path.resolve().is_relative_to(Path("/opt/hermes-state/profiles")):
            raise ValueError("A dedicated isolated execution database is required")
        if type(capacity_units) is not int or capacity_units <= 0 or not callable(authorize):
            raise ValueError("Explicit authority and accounting capacity are required")
        if receipt_verifier is not None and not callable(receipt_verifier):
            raise ValueError("Invalid receipt verifier")
        if type(cancel_timeout) not in (int, float) or not 0 < cancel_timeout <= 1:
            raise ValueError("Invalid bounded cancellation wait")
        self.dispatcher, self.authorize = dispatcher, authorize
        self.clock, self.monotonic = clock, monotonic
        self.receipt_verifier, self.cancel_timeout = receipt_verifier, cancel_timeout
        self._controller = str(uuid4())
        self._contexts, self._inner, self._workers = {}, {}, {}
        self._revoked = set()
        self._lock = threading.RLock()
        if not self.path.exists():
            fd = os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
            os.close(fd)
        with self._transaction() as db:
            tables = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if tables - {"supervisor_meta", "executions", "events", "grants", "effects"}:
                raise ValueError("Refusing an unrelated database")
            db.execute("CREATE TABLE IF NOT EXISTS supervisor_meta (id INTEGER PRIMARY KEY CHECK(id=1), capacity INTEGER NOT NULL, halted INTEGER NOT NULL DEFAULT 0)")
            db.execute("INSERT OR IGNORE INTO supervisor_meta VALUES (1,?,0)", (capacity_units,))
            if db.execute("SELECT capacity FROM supervisor_meta").fetchone()[0] != capacity_units:
                raise ValueError("Existing accounting capacity differs")
            db.execute("""CREATE TABLE IF NOT EXISTS executions (
                execution_id TEXT PRIMARY KEY, idem TEXT UNIQUE NOT NULL, fingerprint TEXT NOT NULL,
                mission_id TEXT NOT NULL, task_id TEXT NOT NULL, owner TEXT NOT NULL, capability TEXT NOT NULL,
                status TEXT NOT NULL, reason TEXT, deadline REAL NOT NULL, reserved INTEGER NOT NULL,
                held INTEGER NOT NULL, actual INTEGER, allocated INTEGER NOT NULL DEFAULT 0,
                limits TEXT NOT NULL, counts TEXT NOT NULL, controller TEXT NOT NULL)""")
            db.execute("CREATE TABLE IF NOT EXISTS events (sequence INTEGER PRIMARY KEY, execution_id TEXT, event TEXT NOT NULL, reason TEXT)")
            db.execute("""CREATE TABLE IF NOT EXISTS grants (digest TEXT PRIMARY KEY, execution_id TEXT NOT NULL,
                fingerprint TEXT NOT NULL, owner TEXT NOT NULL, capability TEXT NOT NULL, effect_key TEXT NOT NULL,
                expires REAL NOT NULL, consumed INTEGER NOT NULL DEFAULT 0, revoked INTEGER NOT NULL DEFAULT 0)""")
            db.execute("CREATE TABLE IF NOT EXISTS effects (effect_key TEXT PRIMARY KEY, execution_id TEXT NOT NULL, state TEXT NOT NULL)")

    @contextmanager
    def _transaction(self):
        db = None
        try:
            db = sqlite3.connect(self.path, timeout=0.2, isolation_level=None)
            db.row_factory = sqlite3.Row
            db.execute("BEGIN IMMEDIATE")
            yield db
            db.execute("COMMIT")
        except sqlite3.Error:
            if db is not None and db.in_transaction:
                db.execute("ROLLBACK")
            raise PermissionDenied("Execution authority store unavailable") from None
        except BaseException:
            if db is not None and db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            if db is not None:
                db.close()

    @staticmethod
    def _event(db, eid, event, reason=None):
        db.execute("INSERT INTO events(execution_id,event,reason) VALUES (?,?,?)", (eid, event, reason))

    @staticmethod
    def _row(db, eid):
        row = db.execute("SELECT * FROM executions WHERE execution_id=?", (eid,)).fetchone()
        if row is None:
            raise PermissionDenied("Unknown execution")
        return row

    def _stop(self, db, eid, reason, status="uncertain"):
        db.execute("UPDATE executions SET status=?,reason=? WHERE execution_id=?", (status, reason, eid))
        db.execute("UPDATE grants SET revoked=1 WHERE execution_id=? AND consumed=0", (eid,))
        db.execute("UPDATE effects SET state='uncertain' WHERE execution_id=? AND state='started'", (eid,))
        self._event(db, eid, "authority_revoked", reason)

    def _active(self, db, eid, *, admitted=False):
        row = self._row(db, eid)
        allowed = ("admitted",) if admitted else ("running",)
        if row["status"] not in allowed:
            return row, "execution_inactive"
        if db.execute("SELECT halted FROM supervisor_meta").fetchone()[0]:
            self._stop(db,eid,"accounting_halted")
            return row,"accounting_halted"
        context = self._contexts.get(eid)
        if eid in self._revoked:
            self._stop(db, eid, "local_authority_revoked")
            return row, "local_authority_revoked"
        if self.clock() >= row["deadline"] or (context and self.monotonic() >= context["deadline"]):
            self._stop(db, eid, "deadline")
            return row, "deadline"
        if context is None or row["controller"] != self._controller:
            return row, "controller_unavailable"
        if context["dispatcher"] is not self.dispatcher or self.dispatcher is None:
            return row, "dispatcher_unavailable"
        return row, None

    @staticmethod
    def _snapshot(row):
        fields = ("execution_id", "mission_id", "task_id", "owner", "capability", "status", "reason", "deadline", "reserved", "held", "actual", "allocated")
        result = {key: row[key] for key in fields}
        result.update(limits=json.loads(row["limits"]), counts=json.loads(row["counts"]))
        return result

    def get(self, eid):
        with self._transaction() as db:
            return self._snapshot(self._row(db, eid))

    def events(self, eid):
        with self._transaction() as db:
            self._row(db, eid)
            return [dict(row) for row in db.execute("SELECT sequence,event,reason FROM events WHERE execution_id=? ORDER BY sequence", (eid,))]

    def _authorized(self, principal, request):
        try:
            return self.dispatcher is not None and self.dispatcher.registry.permits(request.owner, request.capability) and self.authorize(principal, request) is True
        except Exception:
            return False

    def admit(self, principal, request, *, idempotency_key, reserved_units, deadline_seconds,
              limits=AttemptLimits(), governance=None, live=False):
        if live is not False:
            raise PermissionDenied("Live execution remains blocked; explicit risk and native enforcement are unverified")
        if not isinstance(request, ExecutionRequest) or not isinstance(limits, AttemptLimits):
            raise PermissionDenied("A versioned request and explicit attempt limits are required")
        request = ExecutionRequest.parse(dict(schema_version="1.2", mission_id=request.mission_id, task_id=request.task_id,
            owner=request.owner, capability=request.capability, target=request.target, mode=request.mode,
            payload=request.payload, requested_route={"provider": request.requested_provider, "model": request.requested_model}))
        identifier(idempotency_key)
        if type(reserved_units) is not int or reserved_units < 0 or type(deadline_seconds) not in (int, float) or not math.isfinite(deadline_seconds) or not 0 < deadline_seconds <= 300:
            raise ValueError("Invalid accounting reservation or execution deadline")
        admission = principal == request.owner if request.mode == "direct" else principal == "orchestrator" and validate_governance(governance) == "proceed"
        if not admission or not self._authorized(principal, request):
            raise PermissionDenied("Host execution admission denied")
        fingerprint = _digest([asdict(request), reserved_units, deadline_seconds, asdict(limits)])
        mono_deadline = self.monotonic() + deadline_seconds
        wall_deadline = self.clock() + deadline_seconds
        eid, created = str(uuid4()), False
        with self._transaction() as db:
            prior = db.execute("SELECT * FROM executions WHERE idem=?", (_digest(idempotency_key),)).fetchone()
            if prior is not None:
                if prior["fingerprint"] != fingerprint:
                    raise PermissionDenied("Conflicting idempotency replay")
                eid = prior["execution_id"]
            else:
                capacity, halted = db.execute("SELECT capacity,halted FROM supervisor_meta").fetchone()
                held = db.execute("SELECT COALESCE(SUM(held),0) FROM executions").fetchone()[0]
                if halted or held + reserved_units > capacity:
                    raise PermissionDenied("Accounting capacity exhausted before launch")
                db.execute("""INSERT INTO executions(execution_id,idem,fingerprint,mission_id,task_id,owner,capability,
                    status,deadline,reserved,held,limits,counts,controller) VALUES (?,?,?,?,?,?,?,'admitted',?,?,?,?,?,?)""",
                    (eid, _digest(idempotency_key), fingerprint, request.mission_id, request.task_id, request.owner, request.capability,
                     wall_deadline, reserved_units, reserved_units, json.dumps(asdict(limits)),
                     json.dumps(dict(model=0,recovery=0,tool=0,mission=0)), self._controller))
                self._event(db, eid, "admitted")
                created = True
        if created:
            with self._lock:
                self._contexts[eid] = dict(request=request, principal=principal, governance=json.loads(json.dumps(governance)), deadline=mono_deadline, dispatcher=self.dispatcher)
        return self.get(eid)

    def begin(self, eid):
        context = self._contexts.get(eid)
        if context is None or not self._authorized(context["principal"], context["request"]):
            raise PermissionDenied("Execution launch authority unavailable")
        with self._transaction() as db:
            row, reason = self._active(db, eid, admitted=True)
            if reason is None:
                counts = json.loads(row["counts"])
                counts["mission"] += 1
                db.execute("UPDATE executions SET status='running',counts=? WHERE execution_id=?", (json.dumps(counts), eid))
                self._event(db, eid, "started")
            else:
                self._event(db, eid, "denied", reason)
        if reason:
            raise PermissionDenied("Execution cannot start")
        return self.get(eid)

    def _attempt(self, db, row, kind, units=0):
        counts, limits = json.loads(row["counts"]), json.loads(row["limits"])
        if counts[kind] >= limits[kind] or (kind == "recovery" and counts["model"] >= limits["model"]) or row["allocated"] + units > row["reserved"]:
            self._stop(db, row["execution_id"], "attempt_or_budget_exhausted")
            return "attempt_or_budget_exhausted"
        counts[kind] += 1
        if kind == "recovery":
            counts["model"] += 1
        db.execute("UPDATE executions SET counts=?,allocated=allocated+? WHERE execution_id=?", (json.dumps(counts), units, row["execution_id"]))
        self._event(db, row["execution_id"], kind + "_attempt_admitted")
        return None

    def issue_grant(self, eid, effect_key, *, ttl: float = 60.0):
        identifier(effect_key)
        if type(ttl) not in (int,float) or not math.isfinite(ttl) or not 0 < ttl <= 300:
            raise ValueError("Invalid grant lifetime")
        with self._transaction() as db:
            row, reason = self._active(db, eid)
        if reason:
            raise PermissionDenied("Execution grant admission denied")
        context = self._contexts[eid]
        dispatcher = context["dispatcher"]
        if not self._authorized(context["principal"],context["request"]):
            raise PermissionDenied("Host grant admission denied")
        remaining = min(ttl, context["deadline"] - self.monotonic(), row["deadline"] - self.clock())
        grant_deadline = self.monotonic() + remaining
        try:
            inner = dispatcher.issue(context["principal"], context["request"], governance=context["governance"], ttl=remaining)
        except Exception:
            raise PermissionDenied("Dispatcher grant verification failed") from None
        token = secrets.token_urlsafe(32)
        digest = _digest(token)
        with self._transaction() as db:
            row, reason = self._active(db, eid)
            if reason is None:
                db.execute("INSERT INTO grants(digest,execution_id,fingerprint,owner,capability,effect_key,expires) VALUES (?,?,?,?,?,?,?)",
                           (digest,eid,row["fingerprint"],row["owner"],row["capability"],effect_key,self.clock()+remaining))
                self._event(db,eid,"grant_issued")
        if reason:
            dispatcher.cancel(inner)
            raise PermissionDenied("Execution authority changed before grant publication")
        self._inner[digest] = (inner,grant_deadline)
        return token

    def invoke(self, eid, owner, capability, token, effect_key):
        context = self._contexts.get(eid)
        if context is None or not self._authorized(owner, context["request"]):
            raise PermissionDenied("Tool authorization unavailable or denied")
        digest = _digest(token) if isinstance(token,str) else None
        inner = self._inner.get(digest)
        with self._transaction() as db:
            row, reason = self._active(db,eid)
            grant = db.execute("SELECT * FROM grants WHERE digest=?",(digest,)).fetchone()
            if reason is None and (grant is None or inner is None or grant["execution_id"]!=eid or grant["fingerprint"]!=row["fingerprint"] or grant["owner"]!=owner or owner!=row["owner"] or grant["capability"]!=capability or capability!=row["capability"] or grant["effect_key"]!=effect_key or grant["consumed"] or grant["revoked"] or self.clock()>=grant["expires"] or self.monotonic()>=inner[1]):
                reason="invalid_grant"
            if reason is None and db.execute("SELECT 1 FROM effects WHERE effect_key=?",(effect_key,)).fetchone():
                reason="effect_already_reserved"
            if reason is None:
                reason=self._attempt(db,row,"tool")
            if reason is None:
                db.execute("UPDATE grants SET consumed=1 WHERE digest=?",(digest,))
                db.execute("INSERT INTO effects VALUES (?,?,'started')",(effect_key,eid))
                self._event(db,eid,"effect_reserved")
            else:
                self._event(db,eid,"denied",reason)
        if reason or inner is None:
            raise PermissionDenied("Tool grant denied; no permissive fallback")
        try:
            result=context["dispatcher"].execute(owner,inner[0])
        except Exception:
            self._revoked.add(eid)
            with self._transaction() as db:
                db.execute("UPDATE effects SET state='uncertain' WHERE effect_key=?",(effect_key,))
                self._stop(db,eid,"dispatch_outcome_unknown")
            raise ExecutionFailed("Tool outcome uncertain; do not retry") from None
        try:
            with self._transaction() as db:
                row, reason = self._active(db, eid)
                if reason is None:
                    db.execute("UPDATE effects SET state='completed' WHERE effect_key=? AND state='started'", (effect_key,))
                    self._event(db,eid,"effect_completed")
                else:
                    self._event(db,eid,"late_effect_receipt",reason)
        except Exception:
            self._revoked.add(eid)
            raise ExecutionFailed("Effect receipt unavailable; outcome uncertain, do not retry") from None
        if reason:
            raise ExecutionFailed("Late effect receipt; execution remains uncertain")
        return result

    def authorize_attempt(self, eid, kind, *, units=0):
        if kind not in ("model", "recovery") or type(units) is not int or units < 0:
            raise PermissionDenied("Invalid mediated provider attempt")
        context = self._contexts.get(eid)
        if context is None or not self._authorized(context["principal"], context["request"]):
            raise PermissionDenied("Provider authorization unavailable")
        with self._transaction() as db:
            row, reason = self._active(db, eid)
            if reason is None:
                reason = self._attempt(db, row, kind, units)
            if reason:
                self._event(db, eid, "denied", reason)
        if reason:
            raise PermissionDenied("Provider attempt or accounting budget exhausted")

    def provider_call(self, eid, kind, provider, *, units=0):
        """One host-bound call; adapters must not hide retries inside provider()."""
        self.authorize_attempt(eid, kind, units=units)
        try:
            return provider()
        except Exception:
            with self._transaction() as db:
                self._event(db, eid, "provider_failed")
            raise ExecutionFailed("Provider unavailable; attempt consumed, no automatic retry") from None

    def reconcile(self, eid, actual_units, *, verified=False):
        """Trusted operator/receipt-verifier API, never worker/model authority."""
        if verified is not True or type(actual_units) is not int or not 0 <= actual_units <= 2**63-1:
            raise PermissionDenied("Independent usage verification required")
        with self._transaction() as db:
            row = self._row(db, eid)
            if row["status"] in ("admitted", "running", "cancellation_requested"):
                raise PermissionDenied("Cannot release an active reservation")
            if row["actual"] is not None and row["actual"] != actual_units:
                raise PermissionDenied("Conflicting usage settlement")
            self._settle(db,row,actual_units)
        return self.get(eid)

    def _settle(self, db, row, actual_units):
        eid = row["execution_id"]
        db.execute("UPDATE executions SET actual=?,held=? WHERE execution_id=?", (actual_units,actual_units,eid))
        if actual_units > row["reserved"]:
            db.execute("UPDATE supervisor_meta SET halted=1")
            self._stop(db,eid,"usage_exceeded_reservation")
        self._event(db,eid,"usage_reconciled")

    @staticmethod
    def _bounded_call(call, timeout):
        result = queue.Queue(maxsize=1)
        def invoke():
            try:
                result.put((True, call()))
            except BaseException:
                result.put((False, None))
        threading.Thread(target=invoke, daemon=True).start()
        try:
            return result.get(timeout=timeout)
        except queue.Empty:
            return False, None

    def cancel(self, eid, worker=None):
        self._revoked.add(eid)
        with self._transaction() as db:
            row = self._row(db,eid)
            if row["status"] in ("completed", "cancelled"):
                return self._snapshot(row)
            self._stop(db,eid,"cancellation_requested",status="cancellation_requested")
        worker = worker if worker is not None else self._workers.get(eid)
        ok, acknowledgement = self._bounded_call(worker.cancel, self.cancel_timeout) if worker is not None else (False,None)
        confirmed = ok and type(acknowledgement) is dict and acknowledgement.get("local_stopped") is True and acknowledgement.get("remote_acknowledged") is True
        with self._transaction() as db:
            # An acknowledgement does not resolve an already-authorized effect.
            unresolved = db.execute("SELECT 1 FROM effects WHERE execution_id=? AND state IN ('started','uncertain')",(eid,)).fetchone()
            status = "cancelled" if confirmed and not unresolved else "uncertain"
            db.execute("UPDATE executions SET status=?,reason=? WHERE execution_id=? AND status='cancellation_requested'", (status,"cancellation_acknowledged" if status=="cancelled" else "cancellation_unconfirmed",eid))
            self._event(db,eid,"cancellation_result",status)
        return self.get(eid)

    def recover(self, eid, *, controller_absent=False):
        """Explicit trusted absence attestation or expired deadline; never resume work."""
        with self._transaction() as db:
            row = self._row(db,eid)
            if row["status"] in ("completed", "cancelled"):
                return self._snapshot(row)
            if controller_absent is not True and self.clock() < row["deadline"]:
                raise PermissionDenied("Live controller absence has not been verified")
            self._stop(db,eid,"interrupted")
            self._event(db,eid,"recovered_uncertain")
        return self.get(eid)

    def run(self, eid, worker):
        """Bounded supervision; handles and usage verifier are trusted host code."""
        if not all(callable(getattr(worker,name,None)) for name in ("start","poll","result","cancel")):
            raise PermissionDenied("Unsupervised native adapters remain blocked")
        self.begin(eid)
        self._workers[eid] = worker
        context = self._contexts[eid]
        completed, stop = queue.Queue(maxsize=1), threading.Event()
        def operate():
            try:
                # Correlation IDs only: no grants, providers, credentials or handlers.
                worker.start({"execution_id":eid,"mission_id":context["request"].mission_id,"task_id":context["request"].task_id})
                while not stop.is_set() and not worker.poll():
                    stop.wait(0.005)
                if stop.is_set():
                    return
                receipt = worker.result()
                counters = ("usage_units","model_attempts","recovery_attempts")
                if type(receipt) is not dict or set(receipt) != {"output",*counters} or any(type(receipt[k]) is not int or not 0 <= receipt[k] <= 2**63-1 for k in counters) or len(json.dumps(receipt,allow_nan=False).encode()) > 1024*1024:
                    raise ValueError("Invalid receipt")
                verified = self.receipt_verifier is not None and self.receipt_verifier(self.get(eid),receipt) is True
                completed.put((True,receipt,verified))
            except BaseException:
                completed.put((False,None,False))
        threading.Thread(target=operate,daemon=True).start()
        try:
            while True:
                remaining = context["deadline"]-self.monotonic()
                if remaining <= 0 or self.get(eid)["status"] != "running":
                    return self.cancel(eid,worker)
                try:
                    ok,receipt,verified = completed.get(timeout=min(0.01,remaining))
                except queue.Empty:
                    continue
                if not ok:
                    return self.cancel(eid,worker)
                with self._transaction() as db:
                    row,reason = self._active(db,eid)
                    counts=json.loads(row["counts"])
                    unresolved=db.execute("SELECT 1 FROM effects WHERE execution_id=? AND state IN ('started','uncertain')",(eid,)).fetchone()
                    if reason is None and (unresolved or receipt["model_attempts"]!=counts["model"] or receipt["recovery_attempts"]!=counts["recovery"] or not verified):
                        reason="unverified_receipt_or_effect"
                    if reason is None:
                        self._stop(db,eid,"worker_completed",status="completed")
                        self._settle(db,row,receipt["usage_units"])
                    elif row["status"] == "running" and row["controller"] == self._controller:
                        self._stop(db,eid,reason)
                    else:
                        self._event(db,eid,"late_worker_receipt",reason)
                if reason:
                    self._bounded_call(worker.cancel,self.cancel_timeout)
                    return self.get(eid)
                result=self.get(eid)
                if result["status"]=="completed":
                    result["output"]=receipt["output"]
                return result
        except BaseException:
            self._revoked.add(eid)
            self._bounded_call(worker.cancel,self.cancel_timeout)
            raise ExecutionFailed("Supervisor interrupted; revoke and reconcile before any new work") from None
        finally:
            stop.set()
