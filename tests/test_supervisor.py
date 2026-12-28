import os
from concurrent.futures import ThreadPoolExecutor
from contextlib import closing
from dataclasses import replace
from pathlib import Path
import sqlite3
import sys
import tempfile
import threading
import time
import unittest

from olympus.contracts import ExecutionRequest
from olympus.execution import DispatchGate, ExecutionFailed, PermissionDenied
from olympus.isolated_worker import ProcessWorker
from olympus.registry import CapabilityRegistry
from olympus.supervisor import AttemptLimits, ExecutionSupervisor


OWNER = "research_learning_owner"
CAPABILITY = "research.analysis"
REQUEST = ExecutionRequest.parse({"schema_version": "1.2", "mission_id": "safety-mission", "task_id": "analysis",
    "owner": OWNER, "capability": CAPABILITY, "target": "isolated-fixture", "mode": "direct",
    "payload": {"input": "private fixture prompt"}, "requested_route": {"provider": None, "model": None}})


class FakeWorker:
    def __init__(self, *, done=True, acknowledge=False, fail_cancel=False, usage=0):
        self.done, self.acknowledge, self.fail_cancel = done, acknowledge, fail_cancel
        self.usage, self.starts, self.context = usage, 0, None

    def start(self, context):
        self.starts += 1
        self.context = context

    def poll(self):
        return self.done

    def result(self):
        return dict(output="offline fixture", usage_units=self.usage, model_attempts=0, recovery_attempts=0)

    def cancel(self):
        if self.fail_cancel:
            raise OSError("sensitive-cancellation-error")
        return dict(local_stopped=True, remote_acknowledged=self.acknowledge)


class SupervisorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR'))
        self.addCleanup(self.temp.cleanup)
        self.path = Path(self.temp.name) / "isolated-executions.sqlite3"
        self.effects = []
        self.policy = lambda principal, request: principal == OWNER
        gate = DispatchGate(CapabilityRegistry.load(), {CAPABILITY: lambda request: self.effects.append("effect") or "fixture result"}, authorize=self.policy)
        self.supervisor = ExecutionSupervisor(self.path, dispatcher=gate, authorize=self.policy, capacity_units=10)

    def admit(self, key="request-1", **options):
        return self.supervisor.admit(OWNER, REQUEST, idempotency_key=key, reserved_units=3, deadline_seconds=2, **options)

    def test_actual_process_completion_reconciles_only_verified_usage(self):
        script = Path(self.temp.name) / "fixture.py"
        script.write_text('import json,sys\nprint(json.dumps(dict(output=json.load(sys.stdin),usage_units=0,model_attempts=0,recovery_attempts=0)))\n')
        worker = ProcessWorker([sys.executable, "-I", "-B", str(script)], cwd=self.temp.name)
        self.addCleanup(worker.cancel)
        # Independent fixture contract: this fixed script invokes no provider.
        self.supervisor.receipt_verifier = lambda snapshot, receipt: receipt["usage_units"] == 0
        eid = self.admit()["execution_id"]
        result = self.supervisor.run(eid, worker)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["held"], 0)
        self.assertEqual(set(result["output"]), {"execution_id", "mission_id", "task_id"})
        self.assertEqual(self.supervisor.reconcile(eid, 0, verified=True)["held"], 0)
        with self.assertRaises(PermissionDenied):
            self.supervisor.run(eid, worker)

    def test_worker_deadline_rejects_new_work_and_does_not_claim_remote_termination(self):
        wall, mono = [1000.0], [10.0]
        self.supervisor.clock, self.supervisor.monotonic = lambda: wall[0], lambda: mono[0]
        worker = FakeWorker(done=False)
        original_start = worker.start
        def start(context):
            original_start(context)
            wall[0] -= 100
            mono[0] += 3
        worker.start = start
        eid = self.admit()["execution_id"]
        result = self.supervisor.run(eid, worker)
        self.assertEqual(result["status"], "uncertain")
        self.assertEqual(result["held"], 3)
        self.assertEqual(worker.starts, 1)
        with self.assertRaises(PermissionDenied):
            self.supervisor.authorize_attempt(eid, "model")
        with self.assertRaises(PermissionDenied):
            self.supervisor.issue_grant(eid, "after-timeout")

    def test_cancellation_failure_persists_revocation_before_attempting_cleanup(self):
        eid = self.admit()["execution_id"]
        self.supervisor.begin(eid)
        token = self.supervisor.issue_grant(eid, "cancelled-effect")
        result = self.supervisor.cancel(eid, FakeWorker(fail_cancel=True))
        self.assertEqual(result["status"], "uncertain")
        with self.assertRaises(PermissionDenied):
            self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "cancelled-effect")
        self.assertEqual(self.effects, [])
        self.assertNotIn("sensitive", str(self.supervisor.events(eid)))

    def test_authorized_inflight_effect_keeps_uncertainty_after_cancellation_ack(self):
        entered, release = threading.Event(), threading.Event()
        def effect(request):
            entered.set()
            if not release.wait(2):
                raise RuntimeError("fixture synchronization failed")
            self.effects.append("effect")
            return "late receipt"
        self.supervisor.dispatcher = DispatchGate(CapabilityRegistry.load(), {CAPABILITY: effect}, authorize=self.policy)
        eid = self.admit()["execution_id"]
        self.supervisor.begin(eid)
        token = self.supervisor.issue_grant(eid, "inflight-operation")
        with ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(self.supervisor.invoke,eid,OWNER,CAPABILITY,token,"inflight-operation")
            try:
                self.assertTrue(entered.wait(1))
                self.assertEqual(self.supervisor.cancel(eid,FakeWorker(acknowledge=True))["status"], "uncertain")
            finally:
                release.set()
            with self.assertRaises(ExecutionFailed):
                future.result(timeout=2)
        self.assertEqual(self.effects, ["effect"])
        self.assertEqual(self.supervisor.get(eid)["status"], "uncertain")

    def test_concurrent_launch_claim_and_global_reservation_have_one_winner(self):
        barrier = threading.Barrier(3)
        def reserve(key):
            barrier.wait()
            try:
                return self.supervisor.admit(OWNER,REQUEST,idempotency_key=key,reserved_units=6,deadline_seconds=2)
            except PermissionDenied:
                return None
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures = [executor.submit(reserve,key) for key in ("concurrent-1","concurrent-2")]
            barrier.wait()
            winners = [value for f in futures if (value := f.result(timeout=3)) is not None]
        self.assertEqual(len(winners),1)
        eid = winners[0]["execution_id"]
        barrier = threading.Barrier(3)
        def claim():
            barrier.wait()
            try:
                return self.supervisor.begin(eid)
            except PermissionDenied:
                return None
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures=[executor.submit(claim) for _ in range(2)]
            barrier.wait()
            self.assertEqual(sum(f.result(timeout=3) is not None for f in futures),1)
        self.assertEqual(self.supervisor.get(eid)["counts"]["mission"],1)

    def test_usage_unknown_is_retained_and_overage_halts_new_admission(self):
        eid=self.admit()["execution_id"]
        result=self.supervisor.run(eid,FakeWorker())
        self.assertEqual((result["status"],result["held"],result["actual"]),("uncertain",3,None))
        pending=self.admit("reserved-before-overage")["execution_id"]
        other=self.admit("overage")["execution_id"]
        self.supervisor.receipt_verifier=lambda snapshot,receipt: receipt["usage_units"]==4
        result=self.supervisor.run(other,FakeWorker(usage=4))
        self.assertEqual((result["status"],result["actual"],result["held"]),("uncertain",4,4))
        with self.assertRaises(PermissionDenied):
            self.supervisor.begin(pending)
        with self.assertRaises(PermissionDenied):
            self.supervisor.admit(OWNER,REQUEST,idempotency_key="halted",reserved_units=0,deadline_seconds=2)

    def test_orchestrated_identity_is_distinct_and_live_execution_stays_denied(self):
        calls=[]
        def policy(principal,request):
            calls.append(principal)
            return principal in (OWNER,"orchestrator")
        self.supervisor.authorize=policy
        self.supervisor.dispatcher=DispatchGate(CapabilityRegistry.load(),{CAPABILITY:lambda request:"fixture"},authorize=policy)
        request=replace(REQUEST,mode="orchestrated")
        governance=dict(decision="proceed",reason="fixture approval",next_owner="orchestrator")
        eid=self.supervisor.admit("orchestrator",request,idempotency_key="orchestrated",reserved_units=1,deadline_seconds=2,governance=governance)["execution_id"]
        self.supervisor.begin(eid)
        token=self.supervisor.issue_grant(eid,"orchestrated-effect")
        self.supervisor.invoke(eid,OWNER,CAPABILITY,token,"orchestrated-effect")
        self.assertIn("orchestrator",calls)
        self.assertIn(OWNER,calls)
        with self.assertRaises(PermissionDenied):
            self.admit(live=True)
        with self.assertRaises(PermissionDenied):
            self.supervisor.run(eid,object())

    def test_recovery_consumes_both_request_and_recovery_limits(self):
        eid=self.admit(limits=AttemptLimits(model=1,recovery=1))["execution_id"]
        self.supervisor.begin(eid)
        calls=[]
        self.supervisor.provider_call(eid,"recovery",lambda:calls.append("recovery"))
        self.assertEqual(self.supervisor.get(eid)["counts"]["model"],1)
        with self.assertRaises(PermissionDenied):
            self.supervisor.provider_call(eid,"model",lambda:calls.append("extra"))
        self.assertEqual(calls,["recovery"])

    def test_primary_audit_failure_before_effect_and_after_effect_are_fail_closed(self):
        for event in ("effect_reserved","effect_completed"):
            with self.subTest(event=event):
                eid=self.admit(event)["execution_id"]
                self.supervisor.begin(eid)
                token=self.supervisor.issue_grant(eid,event)
                with closing(sqlite3.connect(self.path)) as db, db:
                    db.execute(f"CREATE TRIGGER fail_audit BEFORE INSERT ON events WHEN NEW.event='{event}' BEGIN SELECT RAISE(ABORT,'fixture failure'); END")
                try:
                    with self.assertRaises((PermissionDenied,ExecutionFailed)):
                        self.supervisor.invoke(eid,OWNER,CAPABILITY,token,event)
                finally:
                    with closing(sqlite3.connect(self.path)) as db, db:
                        db.execute("DROP TRIGGER fail_audit")
                if event=="effect_completed":
                    with self.assertRaises(PermissionDenied):
                        self.supervisor.issue_grant(eid,"no-more-effects")
                self.assertEqual(self.supervisor.get(eid)["held"],3)
        self.assertEqual(self.effects,["effect"])

    def test_expired_grant_wrong_owner_capability_and_execution_are_denied(self):
        now = [1000.0]
        self.supervisor.clock = self.supervisor.monotonic = lambda: now[0]
        eid = self.admit()["execution_id"]
        other = self.admit("request-2")["execution_id"]
        self.supervisor.begin(eid)
        self.supervisor.begin(other)
        token = self.supervisor.issue_grant(eid, "short-effect", ttl=0.1)
        for execution, owner, capability in [(other, OWNER, CAPABILITY), (eid, "professional_delivery_owner", CAPABILITY), (eid, OWNER, "research.web_search")]:
            with self.subTest(execution=execution, owner=owner), self.assertRaises(PermissionDenied):
                self.supervisor.invoke(execution, owner, capability, token, "short-effect")
        now[0] += 0.2
        with self.assertRaises(PermissionDenied):
            self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "short-effect")
        self.assertEqual(self.effects, [])

    def test_authorization_exception_and_dispatcher_outage_never_fallback(self):
        eid = self.admit()["execution_id"]
        self.supervisor.begin(eid)
        token = self.supervisor.issue_grant(eid, "effect-1")
        def unavailable(principal, request):
            raise OSError("sensitive-authorization-error")
        self.supervisor.authorize = unavailable
        with self.assertRaises(PermissionDenied) as caught:
            self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "effect-1")
        self.assertNotIn("sensitive", str(caught.exception))
        with self.assertRaises(PermissionDenied):
            self.admit("new-request")
        self.supervisor.authorize = self.policy
        self.supervisor.dispatcher = None
        with self.assertRaises(PermissionDenied):
            self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "effect-1")
        self.assertEqual(self.effects, [])

    def test_duplicate_semantic_effect_is_not_retried_with_a_fresh_grant(self):
        eid = self.admit(limits=AttemptLimits(tool=2))["execution_id"]
        self.supervisor.begin(eid)
        first = self.supervisor.issue_grant(eid, "stable-operation")
        second = self.supervisor.issue_grant(eid, "stable-operation")
        self.supervisor.invoke(eid, OWNER, CAPABILITY, first, "stable-operation")
        with self.assertRaises(PermissionDenied):
            self.supervisor.invoke(eid, OWNER, CAPABILITY, second, "stable-operation")
        self.assertEqual(self.effects, ["effect"])

    def test_budget_reservation_duplicate_admission_and_conflicting_launch(self):
        first = self.admit()
        self.assertEqual(self.admit(), first)
        with self.assertRaises(PermissionDenied):
            self.supervisor.admit(OWNER, REQUEST, idempotency_key="too-large", reserved_units=8, deadline_seconds=2)
        self.supervisor.begin(first["execution_id"])
        with self.assertRaises(PermissionDenied):
            self.supervisor.begin(first["execution_id"])
        self.assertEqual(self.supervisor.get(first["execution_id"])["counts"]["mission"], 1)

    def test_provider_failure_retry_exhaustion_and_recovery_limit(self):
        from olympus.execution import ExecutionFailed
        eid = self.admit()["execution_id"]
        self.supervisor.begin(eid)
        calls = []
        def unavailable():
            calls.append("provider")
            raise ConnectionError("sensitive-provider-error")
        with self.assertRaises(ExecutionFailed) as caught:
            self.supervisor.provider_call(eid, "model", unavailable, units=1)
        self.assertNotIn("sensitive", str(caught.exception))
        with self.assertRaises(PermissionDenied):
            self.supervisor.provider_call(eid, "model", unavailable, units=1)
        self.assertEqual(calls, ["provider"])
        self.assertEqual(self.supervisor.get(eid)["status"], "uncertain")
        other = self.admit("recovery-attempt")["execution_id"]
        self.supervisor.begin(other)
        with self.assertRaises(PermissionDenied):
            self.supervisor.provider_call(other, "recovery", unavailable)
        self.assertEqual(calls, ["provider"])

    def test_per_execution_budget_exhaustion_revokes_pending_tool_authority(self):
        eid = self.admit()["execution_id"]
        self.supervisor.begin(eid)
        token = self.supervisor.issue_grant(eid, "pending-effect")
        with self.assertRaises(PermissionDenied):
            self.supervisor.authorize_attempt(eid, "model", units=4)
        with self.assertRaises(PermissionDenied):
            self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "pending-effect")
        self.assertEqual(self.effects, [])

    def test_recovery_requires_absence_evidence_and_never_replays_authority(self):
        eid = self.admit()["execution_id"]
        self.supervisor.begin(eid)
        token = self.supervisor.issue_grant(eid, "crash-operation")
        reopened = ExecutionSupervisor(self.path, dispatcher=self.supervisor.dispatcher, authorize=self.policy, capacity_units=10)
        with self.assertRaises(PermissionDenied):
            reopened.recover(eid)
        recovered = reopened.recover(eid, controller_absent=True)
        self.assertEqual(recovered["status"], "uncertain")
        self.assertEqual(recovered["held"], 3)
        with self.assertRaises(PermissionDenied):
            self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "crash-operation")
        with self.assertRaises(PermissionDenied):
            reopened.reconcile(eid, 1)
        self.assertEqual(reopened.reconcile(eid, 1, verified=True)["held"], 1)
        self.assertEqual(self.effects, [])
        self.assertIn("recovered_uncertain", [e["event"] for e in reopened.events(eid)])

    def test_valid_grant_invokes_only_the_bound_tool_and_persists_evidence(self):
        execution = self.admit()
        eid = execution["execution_id"]
        self.supervisor.begin(eid)
        token = self.supervisor.issue_grant(eid, "fixture-effect")
        result = self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "fixture-effect")
        self.assertEqual(result["output"], "fixture result")
        self.assertEqual(self.effects, ["effect"])
        self.assertIn("effect_completed", [e["event"] for e in self.supervisor.events(eid)])
        evidence = str(self.supervisor.events(eid))
        self.assertNotIn(token, evidence)
        self.assertNotIn("private fixture prompt", evidence)

    def test_missing_invalid_and_replayed_grants_deny_without_fallback(self):
        eid = self.admit()["execution_id"]
        self.supervisor.begin(eid)
        for token in (None, "model-invented"):
            with self.subTest(token=token), self.assertRaises(PermissionDenied):
                self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "fixture-effect")
        token = self.supervisor.issue_grant(eid, "fixture-effect")
        self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "fixture-effect")
        with self.assertRaises(PermissionDenied):
            self.supervisor.invoke(eid, OWNER, CAPABILITY, token, "fixture-effect")
        self.assertEqual(self.effects, ["effect"])


    def test_real_local_worker_timeout_is_bounded_and_remote_state_is_uncertain(self):
        script=Path(self.temp.name)/"blocked.py"
        script.write_text("import time\ntime.sleep(60)\n")
        worker=ProcessWorker([sys.executable,"-I","-B",str(script)],cwd=self.temp.name)
        self.addCleanup(worker.cancel)
        eid=self.supervisor.admit(OWNER,REQUEST,idempotency_key="real-timeout",reserved_units=1,deadline_seconds=0.2)["execution_id"]
        started=time.monotonic()
        result=self.supervisor.run(eid,worker)
        self.assertLess(time.monotonic()-started,1.5)
        self.assertEqual(result["status"],"uncertain")
        self.assertTrue(worker.cancel()["local_stopped"])

    def test_cancel_callback_cannot_hang_supervision_or_release_authority(self):
        release=threading.Event()
        worker=FakeWorker()
        def blocked_cancel():
            release.wait(2)
            return dict(local_stopped=False,remote_acknowledged=False)
        worker.cancel=blocked_cancel
        eid=self.admit()["execution_id"]
        self.supervisor.begin(eid)
        self.supervisor.cancel_timeout=0.02
        started=time.monotonic()
        try:
            self.assertEqual(self.supervisor.cancel(eid,worker)["status"],"uncertain")
            self.assertLess(time.monotonic()-started,0.5)
        finally:
            release.set()
        with self.assertRaises(PermissionDenied):
            self.supervisor.authorize_attempt(eid,"model")

    def test_concurrent_effects_share_one_durable_semantic_operation(self):
        eid=self.admit(limits=AttemptLimits(tool=2))["execution_id"]
        self.supervisor.begin(eid)
        tokens=[self.supervisor.issue_grant(eid,"one-operation") for _ in range(2)]
        barrier=threading.Barrier(3)
        def invoke(token):
            barrier.wait()
            try:
                self.supervisor.invoke(eid,OWNER,CAPABILITY,token,"one-operation")
                return True
            except PermissionDenied:
                return False
        with ThreadPoolExecutor(max_workers=2) as executor:
            futures=[executor.submit(invoke,token) for token in tokens]
            barrier.wait()
            self.assertEqual(sum(f.result(timeout=3) for f in futures),1)
        self.assertEqual(self.effects,["effect"])

    def test_request_fingerprint_conflict_and_independent_tool_limit_deny(self):
        eid=self.admit()["execution_id"]
        for request in (replace(REQUEST,target="different-target"),replace(REQUEST,payload_json='{"changed":true}'),replace(REQUEST,requested_model="different-route")):
            with self.subTest(request=request.target),self.assertRaises(PermissionDenied):
                self.supervisor.admit(OWNER,request,idempotency_key="request-1",reserved_units=3,deadline_seconds=2)
        self.supervisor.begin(eid)
        for effect_key in ("first-operation","second-operation"):
            token=self.supervisor.issue_grant(eid,effect_key)
            if effect_key=="first-operation":
                self.supervisor.invoke(eid,OWNER,CAPABILITY,token,effect_key)
            else:
                with self.assertRaises(PermissionDenied):
                    self.supervisor.invoke(eid,OWNER,CAPABILITY,token,effect_key)
        self.assertEqual(self.effects,["effect"])

    def test_secondary_grant_verification_exception_denies_without_native_fallback(self):
        broken=[False]
        def policy(principal,request):
            if broken[0]:
                raise OSError("sensitive-secondary-policy-error")
            return principal==OWNER
        self.supervisor.dispatcher=DispatchGate(CapabilityRegistry.load(),{CAPABILITY:lambda request:self.effects.append("effect")},authorize=policy)
        eid=self.admit()["execution_id"]
        self.supervisor.begin(eid)
        token=self.supervisor.issue_grant(eid,"verification-error")
        broken[0]=True
        with self.assertRaises(PermissionDenied):
            self.supervisor.issue_grant(eid,"new-grant")
        with self.assertRaises(ExecutionFailed):
            self.supervisor.invoke(eid,OWNER,CAPABILITY,token,"verification-error")
        self.assertEqual(self.effects,[])
        self.assertEqual(self.supervisor.get(eid)["held"],3)


    def test_abrupt_controller_exit_before_or_after_effect_never_redispatches(self):
        for after_effect in (False,True):
            with self.subTest(after_effect=after_effect):
                directory=Path(self.temp.name)
                database=directory/f"crash-{after_effect}.sqlite3"
                marker=directory/f"crash-{after_effect}.txt"
                identity=directory/f"crash-{after_effect}.id"
                script=directory/f"crash-{after_effect}.py"
                script.write_text(f'''import os,sys
from pathlib import Path
sys.path.insert(0,{str(Path.cwd())!r})
from olympus.contracts import ExecutionRequest
from olympus.execution import DispatchGate
from olympus.registry import CapabilityRegistry
from olympus.supervisor import ExecutionSupervisor
def effect(request):
    if {after_effect!r}:
        Path({str(marker)!r}).write_text("one effect")
    os._exit(27)
policy=lambda principal,request: principal=={OWNER!r}
gate=DispatchGate(CapabilityRegistry.load(),{{{CAPABILITY!r}:effect}},authorize=policy)
s=ExecutionSupervisor({str(database)!r},dispatcher=gate,authorize=policy,capacity_units=10)
r=ExecutionRequest("crash-mission","crash-task",{OWNER!r},{CAPABILITY!r},"fixture","direct","{{}}",None,None)
eid=s.admit({OWNER!r},r,idempotency_key="crash-request",reserved_units=3,deadline_seconds=30)["execution_id"]
s.begin(eid)
token=s.issue_grant(eid,"crash-effect")
Path({str(identity)!r}).write_text(eid)
s.invoke(eid,{OWNER!r},{CAPABILITY!r},token,"crash-effect")
''')
                worker=ProcessWorker([sys.executable,"-I","-B",str(script)],cwd=self.temp.name)
                self.addCleanup(worker.cancel)
                worker.start({})
                deadline=time.monotonic()+3
                while not worker.poll() and time.monotonic()<deadline:
                    threading.Event().wait(0.005)
                self.assertTrue(worker.poll())
                with self.assertRaises(ExecutionFailed):
                    worker.result()
                self.assertTrue(worker.cancel()["local_stopped"])
                recovered=ExecutionSupervisor(database,dispatcher=self.supervisor.dispatcher,authorize=self.policy,capacity_units=10)
                eid=identity.read_text()
                self.assertEqual(recovered.recover(eid,controller_absent=True)["status"],"uncertain")
                self.assertEqual(recovered.get(eid)["held"],3)
                new=recovered.admit(OWNER,REQUEST,idempotency_key="explicit-new-attempt",reserved_units=3,deadline_seconds=2)["execution_id"]
                recovered.begin(new)
                token=recovered.issue_grant(new,"crash-effect")
                with self.assertRaises(PermissionDenied):
                    recovered.invoke(new,OWNER,CAPABILITY,token,"crash-effect")
                self.assertEqual(marker.exists(),after_effect)
                if after_effect:
                    self.assertEqual(marker.read_text(),"one effect")
                self.assertEqual(self.effects,[])


if __name__ == "__main__":
    unittest.main()
