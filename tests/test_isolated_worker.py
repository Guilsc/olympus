import json
import os
from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import patch
from concurrent.futures import ThreadPoolExecutor
import subprocess
import threading

from olympus.execution import ExecutionFailed
from olympus.isolated_worker import ProcessWorker


@unittest.skipUnless(os.name == "posix", "POSIX process groups required")
class ProcessWorkerTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR'))
        self.addCleanup(self.directory.cleanup)
        self.cwd = Path(self.directory.name)

    def worker(self, source, **kwargs):
        script = self.cwd / "worker.py"
        script.write_text(source)
        worker = ProcessWorker([sys.executable, "-I", str(script)], cwd=self.cwd, **kwargs)
        self.addCleanup(worker.cancel)
        return worker

    def finished(self, worker):
        deadline = time.monotonic() + 3
        while not worker.poll() and time.monotonic() < deadline:
            time.sleep(0.005)
        self.assertTrue(worker.poll(), "fake worker did not finish")
        return worker.result()

    def test_explicit_start_json_stdin_and_scrubbed_environment(self):
        worker = self.worker('''import json, os, sys
context = json.load(sys.stdin)
print(json.dumps({"output": {"context": context, "env": dict(os.environ),
    "cwd": os.getcwd(), "pid": os.getpid(), "pgid": os.getpgrp()},
    "usage_units": 2, "model_attempts": 1, "recovery_attempts": 0}))
''')
        self.assertFalse(worker.poll())
        with patch.dict(os.environ, {
            "OPENAI_API_KEY": "fixture-secret", "HERMES_HOME": "/fixture-profile",
            "SOME_TOKEN": "fixture-token", "PATH": "/fixture-host-path",
        }):
            self.assertIs(worker.start({"task": "fixture", "values": [1, None]}), worker)
        result = self.finished(worker)
        output = result["output"]
        self.assertEqual(output["context"], {"task": "fixture", "values": [1, None]})
        self.assertEqual(output["cwd"], str(self.cwd))
        self.assertEqual(output["pid"], output["pgid"])
        self.assertNotEqual(output["pgid"], os.getpgrp())
        env = output["env"]
        self.assertEqual(set(env), {"PATH", "LANG", "LC_ALL", "HOME", "TMPDIR"})
        self.assertEqual(env["PATH"], os.defpath)
        self.assertEqual(env["HOME"], str(self.cwd))
        self.assertEqual(env["TMPDIR"], os.environ.get("TMPDIR", env["HOME"]))
        self.assertEqual(result["usage_units"], 2)
        self.assertEqual(result["model_attempts"], 1)
        self.assertEqual(result["recovery_attempts"], 0)


    def test_invalid_results_fail_closed_without_stderr(self):
        valid = {"output": "fixture", "usage_units": 0, "model_attempts": 0,
                 "recovery_attempts": 0}
        invalid = ["fixture-secret", "{}", "[]", "null", "{} {}", "{\"output\":NaN}",
                   "[" * 1000 + "0" + "]" * 1000,
                   json.dumps(valid).replace('"fixture"', '1e999'),
                   json.dumps(valid).replace('"output": "fixture"', '"output": NaN'),
                   json.dumps(valid).replace('"usage_units": 0', '"usage_units": true'),
                   json.dumps(valid).replace('"model_attempts": 0', '"model_attempts": -1'),
                   json.dumps(valid).replace('"recovery_attempts": 0', '"recovery_attempts": 0.5'),
                   json.dumps({**valid, "extra": "fixture-secret"}),
                   json.dumps(valid)[:-1] + ', "usage_units": 1}',
                   json.dumps({**valid, "output": {"nested": float("inf")}})]
        for output in invalid:
            with self.subTest(output=output[:60]):
                worker = self.worker(f"import sys\nsys.stderr.write('fixture-secret' * 100000)\nprint({output!r})\n")
                worker.start({})
                with self.assertRaises(ExecutionFailed) as error:
                    self.finished(worker)
                self.assertNotIn("fixture-secret", str(error.exception))
        worker = self.worker(f"import sys\nprint({json.dumps(valid)!r})\nsys.stderr.write('fixture-secret')\nsys.exit(9)\n")
        worker.start({})
        with self.assertRaises(ExecutionFailed) as error:
            self.finished(worker)
        self.assertNotIn("fixture-secret", str(error.exception))


    def wait_file(self, name):
        path = self.cwd / name
        deadline = time.monotonic() + 3
        while not path.exists() and time.monotonic() < deadline:
            time.sleep(0.005)
        self.assertTrue(path.exists(), "fake worker did not signal readiness")
        return path

    def test_stuck_worker_cancel_is_bounded_and_never_remote_acknowledgement(self):
        worker = self.worker("import pathlib, time\npathlib.Path('ready').touch()\ntime.sleep(60)\n")
        with self.assertRaises(ExecutionFailed):
            worker.result()
        worker.start({})
        self.wait_file("ready")
        self.assertFalse(worker.poll())
        with self.assertRaises(ExecutionFailed):
            worker.result()
        started = time.monotonic()
        self.assertEqual(worker.cancel(), {"local_stopped": True, "remote_acknowledged": False})
        self.assertLess(time.monotonic() - started, 1)
        self.assertTrue(worker.poll())
        with self.assertRaises(ExecutionFailed):
            worker.result()
        with self.assertRaises(ExecutionFailed):
            worker.start({})
        self.assertEqual(worker.cancel(), {"local_stopped": True, "remote_acknowledged": False})

    def test_cancel_owns_group_terms_child_and_kills_term_ignoring_leader(self):
        worker = self.worker('''import os, pathlib, signal, time
child = os.fork()
if child == 0:
    pathlib.Path('child-ready').touch()
    while True:
        time.sleep(1)
signal.signal(signal.SIGTERM, signal.SIG_IGN)
def reap(signum, frame):
    os.waitpid(child, 0)
    pathlib.Path('child-reaped').touch()
signal.signal(signal.SIGCHLD, reap)
pathlib.Path('leader-ready').touch()
while True:
    time.sleep(1)
''', cleanup_grace=0.2)
        worker.start({})
        self.wait_file("leader-ready")
        self.wait_file("child-ready")
        unrelated = self.worker("import pathlib, time\npathlib.Path('unrelated-ready').touch()\ntime.sleep(60)\n")
        unrelated.start({})
        self.wait_file("unrelated-ready")
        started = time.monotonic()
        self.assertEqual(worker.cancel(), {"local_stopped": True, "remote_acknowledged": False})
        self.assertFalse(unrelated.poll(), "cancellation must not affect another worker's group")
        self.assertLess(time.monotonic() - started, 1)
        self.assertTrue(worker.poll())
        self.assertTrue((self.cwd / "child-reaped").exists(), "TERM must reach the whole owned group")
        self.assertGreaterEqual(time.monotonic() - started, 0.15)


    def test_configuration_is_bounded_and_never_a_shell_command(self):
        executable = [sys.executable, "-c", "pass"]
        invalid = [
            ("echo fixture-secret", self.cwd, 0.2), ([], self.cwd, 0.2),
            (["python"], self.cwd, 0.2), ([sys.executable, 1], self.cwd, 0.2),
            ([sys.executable, "bad\x00arg"], self.cwd, 0.2),
            ([sys.executable, "x" * 4097], self.cwd, 0.2),
            ([sys.executable] + ["x"] * 128, self.cwd, 0.2),
            (executable, ".", 0.2), (executable, self.cwd / "missing", 0.2),
        ]
        invalid.extend((executable, self.cwd, grace)
                       for grace in (True, 0, -1, 2, float("inf"), float("nan"), "0.2"))
        for argv, cwd, grace in invalid:
            with self.subTest(argv=str(argv)[:60], cwd=cwd, grace=grace):
                with self.assertRaises(ExecutionFailed) as error:
                    ProcessWorker(argv, cwd=cwd, cleanup_grace=grace)
                self.assertNotIn("fixture-secret", str(error.exception))

    def test_context_rejects_authority_non_json_and_oversized_input_before_launch(self):
        invalid = [[], None, {"grant": "fixture-secret"},
                   {"OPENAI_API_KEY": "fixture-secret"},
                   {"payload": {"credentials": {"api_key": "fixture-secret"}}},
                   {"nested": [{"Authorization": "fixture-secret"}]},
                   {"value": float("nan")}, {1: "non-string-key"},
                   {"value": object()}, {"value": "x" * 65537}]
        for context in invalid:
            with self.subTest(context=str(context)[:60]):
                worker = self.worker("import pathlib\npathlib.Path('launched').touch()\n")
                with self.assertRaises(ExecutionFailed) as error:
                    worker.start(context)
                self.assertNotIn("fixture-secret", str(error.exception))
                self.assertFalse((self.cwd / "launched").exists())
                with self.assertRaises(ExecutionFailed):
                    worker.start({})

    def test_bad_scratch_environment_falls_back_to_validated_cwd(self):
        worker = self.worker('''import json, os
print(json.dumps({"output": os.environ["TMPDIR"], "usage_units": 0,
                  "model_attempts": 0, "recovery_attempts": 0}))
''')
        with patch.dict(os.environ, {"TMPDIR": "relative-fixture-secret"}):
            worker.start({})
        self.assertEqual(self.finished(worker)["output"], str(self.cwd))


    def test_output_larger_than_pipe_capacity_is_drained_and_oversized_writer_stops(self):
        worker = self.worker('''import json
print(json.dumps({"output": "x" * 262144, "usage_units": 0,
                  "model_attempts": 0, "recovery_attempts": 0}))
''')
        worker.start({})
        self.assertEqual(len(self.finished(worker)["output"]), 262144)
        worker = self.worker('''import os
while True:
    os.write(1, b'x' * 65536)
''')
        worker.start({})
        with self.assertRaises(ExecutionFailed):
            self.finished(worker)
        self.assertTrue(worker.cancel()["local_stopped"])

    def test_nonreading_stdin_and_repeated_poll_never_block_parent(self):
        worker = self.worker("import time\ntime.sleep(60)\n")
        started = time.monotonic()
        worker.start({"payload": "x" * 64000})
        for _ in range(100):
            self.assertFalse(worker.poll())
        with self.assertRaises(ExecutionFailed):
            worker.start({})
        self.assertLess(time.monotonic() - started, 1)
        self.assertTrue(worker.cancel()["local_stopped"])

    def test_launch_error_is_sanitized_and_cannot_retry(self):
        worker = ProcessWorker([str(self.cwd / "fixture-secret-missing")], cwd=self.cwd)
        self.addCleanup(worker.cancel)
        with self.assertRaises(ExecutionFailed) as error:
            worker.start({})
        self.assertNotIn("fixture-secret", str(error.exception))
        with self.assertRaises(ExecutionFailed):
            worker.start({})
        self.assertEqual(worker.cancel(), {"local_stopped": True, "remote_acknowledged": False})


    def test_cancellation_during_launch_cleans_up_a_late_process(self):
        worker = self.worker("import time\ntime.sleep(60)\n")
        entered, release = threading.Event(), threading.Event()
        original = subprocess.Popen
        def delayed_launch(*args, **kwargs):
            entered.set()
            if not release.wait(2):
                raise RuntimeError("fixture synchronization failed")
            return original(*args, **kwargs)
        with patch("olympus.isolated_worker.subprocess.Popen", side_effect=delayed_launch), ThreadPoolExecutor(max_workers=1) as executor:
            future = executor.submit(worker.start,{})
            try:
                self.assertTrue(entered.wait(1))
                self.assertFalse(worker.cancel()["remote_acknowledged"])
            finally:
                release.set()
            with self.assertRaises(ExecutionFailed):
                future.result(timeout=2)
        self.assertTrue(worker.cancel()["local_stopped"])


if __name__ == "__main__":
    unittest.main()
