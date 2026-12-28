"""Offline native-protocol fixtures, not recorded provider evidence."""

import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

from olympus.contracts import ExecutionRequest
from olympus.execution import AdapterResult
from olympus.hermes_runtime import NativeHermesRunner


REQUEST = {
    "schema_version": "1.2", "mission_id": "m1", "task_id": "t1",
    "owner": "research_learning_owner", "capability": "research.analysis",
    "target": "approved-query", "mode": "direct",
    "payload": {"query": "literal $(no-shell) `no-shell` question"},
    "requested_route": {"provider": None, "model": None},
}
# Labels/fields from installed hermes_cli/stream_json.py, not a live run.
EVENTS = [
    {"type": "system", "subtype": "init", "model": "", "session_id": "", "timestamp": 1},
    {"type": "text", "text": "incomplete delta", "timestamp": 2},
    {"type": "result", "session_id": "fixture-session", "exit_code": 0,
     "text": "fixture final answer", "tokens": {"input": 4, "output": 3, "total": 7,
     "cache_read": 0, "cache_write": 0}, "duration_ms": 4, "timestamp": 3},
]


class NativeHermesTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=os.environ.get("TMPDIR"))
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.capture = self.root / "capture.jsonl"
        self.fixture = self.root / "fake-hermes"
        self.policies = []

    def verify(self, policy):
        self.policies.append(policy)
        return True  # Test-only host attestation; never a production verifier.

    def runner(self, **kwargs):
        return NativeHermesRunner(
            profiles={"research_learning_owner": "olympus-athena"},
            verify_policy=self.verify, **kwargs,
        )

    def fake_process(self, events=EVENTS, *, exit_code=0, raw=None, sleep=0, ignore_term=False):
        output = raw if raw is not None else "\n".join(json.dumps(e) for e in events) + "\n"
        self.fixture.write_text(
            f"#!{sys.executable}\n"
            "import json, os, signal, sys, time\n"
            + ("signal.signal(signal.SIGTERM, signal.SIG_IGN)\n" if ignore_term else "") +
            f"with open({str(self.capture)!r}, 'a') as f:\n"
            " f.write(json.dumps({'argv':sys.argv[1:], 'stdin':sys.stdin.read(), 'env':dict(os.environ)})+'\\n')\n"
            f"time.sleep({sleep!r})\n"
            "sys.stderr.write('fixture-private-provider-error credential-do-not-log\\n')\n"
            f"sys.stdout.write({output!r})\n"
            f"sys.exit({exit_code})\n", encoding="utf-8",
        )
        self.fixture.chmod(0o700)
        popen = subprocess.Popen

        def launch(argv, **kwargs):
            self.assertEqual(argv[0], "/opt/hermes/bin/hermes")
            self.assertIs(kwargs["start_new_session"], True)
            self.assertFalse(kwargs.get("shell", False))
            return popen([str(self.fixture), *argv[1:]], **kwargs)

        return patch("subprocess.Popen", side_effect=launch)

    def test_registry_bindings_do_not_impersonate_native_web_tools(self):
        from olympus.hermes_runtime import bind_native_handlers
        from olympus.registry import CapabilityRegistry
        from olympus.execution import PermissionDenied
        handlers = bind_native_handlers(CapabilityRegistry.load())
        self.assertEqual(set(handlers), {"research.analysis", "professional.brief"})
        self.assertNotIn("research.web_search", handlers)
        with patch("subprocess.Popen") as spawn, self.assertRaises(PermissionDenied):
            handlers["research.analysis"](ExecutionRequest.parse(REQUEST))
        spawn.assert_not_called()

    def test_native_stdin_invocation_and_actual_result_shape(self):
        with self.fake_process(), patch.dict(os.environ, {"HERMES_YOLO_MODE": "1", "OPENAI_API_KEY": "fixture-secret"}):
            result = self.runner()(ExecutionRequest.parse(REQUEST))
        self.assertIsInstance(result, AdapterResult)
        self.assertEqual(result.output, {"text": "fixture final answer", "session_id": "fixture-session"})
        self.assertIsNone(result.resolved_provider)
        self.assertIsNone(result.resolved_model)
        self.assertIsNone(result.observed_provider)
        self.assertIsNone(result.observed_model)
        capture = json.loads(self.capture.read_text())
        self.assertEqual(capture["argv"], ["-p", "olympus-athena", "chat", "--query-file", "-",
            "--format", "stream-json", "--max-turns", "1", "--toolsets", ""])
        self.assertIn("literal $(no-shell) `no-shell` question", capture["stdin"])
        self.assertNotIn("fixture-secret", capture["stdin"])
        self.assertNotIn("OPENAI_API_KEY", capture["env"])
        self.assertNotIn("HERMES_YOLO_MODE", capture["env"])
        self.assertEqual(self.policies[0].run_budget_seconds, 30)
        self.assertEqual(self.policies[0].toolsets, ())

    def test_default_and_failed_profile_attestations_never_spawn(self):
        request = ExecutionRequest.parse(REQUEST)
        from olympus.execution import PermissionDenied
        for verifier in (None, lambda policy: False, lambda policy: "yes",
                         lambda policy: (_ for _ in ()).throw(RuntimeError("private-secret"))):
            with self.subTest(verifier=verifier), patch("subprocess.Popen") as spawn:
                runner = NativeHermesRunner(profiles={request.owner: "olympus-athena"}, verify_policy=verifier)
                with self.assertRaisesRegex(PermissionDenied, "Native profile policy not verified"):
                    runner(request)
                spawn.assert_not_called()
        with patch("subprocess.Popen") as spawn:
            with self.assertRaises(PermissionDenied):
                NativeHermesRunner(profiles={}, verify_policy=self.verify)(request)
            spawn.assert_not_called()
        for profile in ("default", "olympus-apollo", "../../default", "olympus-athena --yolo"):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                NativeHermesRunner(profiles={request.owner: profile})

    def test_default_rejects_unexpected_native_tool_events(self):
        from olympus.execution import ExecutionFailed
        events = [EVENTS[0], {"type": "tool_use", "name": "terminal",
                  "input": {"command": "private-secret"}}, EVENTS[-1]]
        with self.fake_process(events), self.assertRaisesRegex(ExecutionFailed, "Invalid native result"):
            self.runner()(ExecutionRequest.parse(REQUEST))
    def test_malformed_and_failed_native_results_are_sanitized_without_retry(self):
        from olympus.execution import ExecutionFailed
        malformed = [
            "not-json private-secret\n", "[]\n", "{\"type\":\"result\"}\n",
            "\n".join(json.dumps(e) for e in [EVENTS[0], EVENTS[-1], EVENTS[-1]]),
            "\n".join(json.dumps(e) for e in [EVENTS[0], {**EVENTS[-1], "exit_code": 3, "error": "private-secret"}]),
            "\n".join(json.dumps(e) for e in [EVENTS[0], {**EVENTS[-1], "session_id": 7}]),
        ]
        for raw in malformed:
            with self.subTest(raw=raw), self.fake_process(raw=raw) as spawn:
                with self.assertRaises(ExecutionFailed) as error:
                    self.runner()(ExecutionRequest.parse(REQUEST))
                self.assertNotIn("private-secret", str(error.exception))
                self.assertNotIn("credential-do-not-log", str(error.exception))
                self.assertEqual(spawn.call_count, 1)
        with self.fake_process(exit_code=1) as spawn, self.assertRaises(ExecutionFailed):
            self.runner()(ExecutionRequest.parse(REQUEST))
        self.assertEqual(spawn.call_count, 1)

    def test_route_intent_and_payload_cannot_select_binary_profile_or_tools(self):
        from olympus.execution import PermissionDenied
        data = {**REQUEST, "requested_route": {"provider": "unapproved", "model": "unapproved"}}
        with patch("subprocess.Popen") as spawn, self.assertRaises(PermissionDenied):
            self.runner()(ExecutionRequest.parse(data))
        spawn.assert_not_called()
        data = {**REQUEST, "payload": {"binary": "/evil", "profile": "default", "toolsets": ["all"]}}
        with self.fake_process():
            self.runner()(ExecutionRequest.parse(data))
        argv = json.loads(self.capture.read_text())["argv"]
        self.assertEqual(argv[1], "olympus-athena")
        self.assertEqual(argv[-1], "")
        self.assertNotIn("/evil", argv)
        self.assertNotIn("default", argv)

    def test_native_init_model_is_requested_not_resolved_or_observed(self):
        events = [{**EVENTS[0], "model": "requested-alias"}, EVENTS[-1]]
        with self.fake_process(events):
            result = self.runner()(ExecutionRequest.parse(REQUEST))
        self.assertEqual((result.resolved_provider, result.resolved_model,
                          result.observed_provider, result.observed_model), (None, None, None, None))

    def test_timeout_terminates_only_spawned_group_and_never_retries(self):
        from olympus.execution import ExecutionFailed
        killpg = os.killpg
        signalled = []
        signals = []
        def signal_own_group(pid, sig):
            self.assertNotEqual(pid, os.getpgrp())
            signalled.append(pid)
            signals.append(sig)
            return killpg(pid, sig)
        with self.fake_process(sleep=60, ignore_term=True) as spawn, patch("os.killpg", side_effect=signal_own_group):
            with self.assertRaisesRegex(ExecutionFailed, "timed out; reconcile gateway work; no retry"):
                self.runner(run_budget_seconds=0.01, timeout_seconds=0.2)(ExecutionRequest.parse(REQUEST))
        self.assertEqual(spawn.call_count, 1)
        self.assertTrue(signalled)
        self.assertEqual(signals, [signal.SIGTERM, signal.SIGKILL])
        with self.assertRaises(ProcessLookupError):
            os.killpg(signalled[0], 0)

    def test_dispatch_gate_consumes_grant_on_native_failure(self):
        from olympus.execution import DispatchGate, ExecutionFailed, PermissionDenied
        from olympus.registry import CapabilityRegistry
        runner = self.runner()
        gate = DispatchGate(CapabilityRegistry.load(), {"research.analysis": runner},
                            authorize=lambda principal, request: True)
        request = ExecutionRequest.parse(REQUEST)
        token = gate.issue(request.owner, request)
        with self.fake_process(exit_code=1) as spawn:
            with self.assertRaises(ExecutionFailed):
                gate.execute(request.owner, token)
            with self.assertRaises(PermissionDenied):
                gate.execute(request.owner, token)
        self.assertEqual(spawn.call_count, 1)
    def test_explicit_tools_require_separate_trusted_policy_and_native_verification(self):
        from olympus.execution import PermissionDenied
        for policy in (None, lambda request, native: False, lambda request, native: "yes"):
            with patch("subprocess.Popen") as spawn, self.assertRaises(PermissionDenied):
                self.runner(toolsets=("web",), tool_policy=policy)(ExecutionRequest.parse(REQUEST))
            spawn.assert_not_called()
        events = [EVENTS[0], {"type": "tool_use", "name": "web_search", "input": {"query": "fixture"}},
                  {"type": "tool_result", "name": "web_search", "output": "fixture", "duration_ms": 1,
                   "is_error": False}, EVENTS[-1]]
        with self.fake_process(events):
            self.runner(toolsets=("web",), tool_policy=lambda request, native: native.toolsets == ("web",))(
                ExecutionRequest.parse(REQUEST))
        self.assertEqual(json.loads(self.capture.read_text())["argv"][-1], "web")
        for tools in (("all",), ("*",), ("web,terminal",), ["web"], ("--yolo",)):
            with self.subTest(tools=tools), self.assertRaises(ValueError):
                self.runner(toolsets=tools)
    def test_strict_inputs_event_labels_and_bounds_fail_closed(self):
        from olympus.execution import ExecutionFailed, PermissionDenied
        from dataclasses import replace
        for kwargs in ({"max_turns": 0}, {"max_turns": True}, {"max_turns": 9},
                       {"run_budget_seconds": float("nan")}, {"run_budget_seconds": float("inf")},
                       {"timeout_seconds": 0}, {"timeout_seconds": float("nan")}):
            with self.subTest(kwargs=kwargs), self.assertRaises(ValueError):
                self.runner(**kwargs)
        request = replace(ExecutionRequest.parse(REQUEST), mission_id="invalid secret / id")
        with patch("subprocess.Popen") as spawn, self.assertRaises(PermissionDenied):
            self.runner()(request)
        spawn.assert_not_called()
        for result in ({**EVENTS[-1], "session_id": False}, {**EVENTS[-1], "text": ""}):
            with self.fake_process([EVENTS[0], result]), self.assertRaises(ExecutionFailed):
                self.runner()(ExecutionRequest.parse(REQUEST))
        for event in ({"type": "assistant", "text": "not a native event"}, EVENTS[0]):
            with self.fake_process([EVENTS[0], event, EVENTS[-1]]), self.assertRaises(ExecutionFailed):
                self.runner()(ExecutionRequest.parse(REQUEST))
    def test_launch_and_non_utf8_transport_failures_are_sanitized(self):
        from olympus.execution import ExecutionFailed
        with patch("subprocess.Popen", side_effect=OSError("private-secret")) as spawn:
            with self.assertRaisesRegex(ExecutionFailed, "^Native launch failed; no retry$"):
                self.runner()(ExecutionRequest.parse(REQUEST))
        self.assertEqual(spawn.call_count, 1)
        self.fixture.write_text(f"#!{sys.executable}\nimport sys\nsys.stdin.buffer.read()\nsys.stdout.buffer.write(b'\\xffprivate-secret')\n")
        self.fixture.chmod(0o700)
        popen = subprocess.Popen
        def launch(argv, **kwargs):
            return popen([str(self.fixture), *argv[1:]], **kwargs)
        with patch("subprocess.Popen", side_effect=launch):
            with self.assertRaisesRegex(ExecutionFailed, "Invalid native result"):
                self.runner()(ExecutionRequest.parse(REQUEST))


if __name__ == "__main__":
    unittest.main()
