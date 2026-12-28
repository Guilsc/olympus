"""Trusted-parent POSIX worker transport, NOT an OS sandbox.

Only start(context) launches; the host, never model JSON, supplies argv/cwd.
The supervisor owns deadlines; there is no timeout constructor argument.
start returns self, poll is nonblocking (exit AND stdout capture complete),
result returns a dict or sanitized ExecutionFailed, and cancel returns a dict.
One thread owns start/poll/result; cancellation may interrupt a pending launch.
A private bounded reader drains stdout.

Context must be a finite JSON dict, at most 64 KiB encoded. Known authority and
credential field names are rejected recursively; the trusted parent must also
remove secrets in free text. No providers, profiles or credentials are resolved.
Stdout must be exactly one UTF-8 JSON object containing only output (finite JSON),
usage_units, model_attempts and recovery_attempts (integers 0 through 2**63-1,
not bools). Context/results allow depth <=32 and <=10,000 value nodes. Stdout
capture is capped at 1 MiB; stderr is discarded, never logged. No output files
are persisted. argv is 1..128 strings, <=4096 characters each, <=32768 UTF-8 bytes
in total, with an absolute executable and existing absolute writable cwd.
cleanup_grace is finite and 0 < cleanup_grace <= 1 second, default 0.2.

Cancellation covers only our process group, not escaped descendants or remote
work; remote_acknowledged is always False. local_stopped is conservative: both
the child must be reaped and its process group absent (zombies can yield False).
HOME/TMPDIR are directories, not filesystem isolation; children still run with
the host's OS identity and may access files/network. This is NOT an OS sandbox.
"""

import json
import math
import os
import selectors
import signal
import subprocess
import tempfile
import threading
import time

from .execution import ExecutionFailed


MAX_OUTPUT_BYTES = 1024 * 1024
MAX_CONTEXT_BYTES = 64 * 1024
_AUTHORITY_KEYS = frozenset({
    "grant", "grants", "grant_token", "credential", "credentials", "password",
    "secret", "secrets", "token", "api_key", "access_token", "refresh_token",
    "authorization", "authority", "hermes_home", "auth", "authentication",
})


def _authority_key(key):
    key = key.lower().replace("-", "_")
    return key in _AUTHORITY_KEYS or key.endswith((
        "_api_key", "_token", "_secret", "_password", "_credential",
        "_credentials", "_grant", "_grants",
    ))


def _directory(path):
    path = os.fspath(path)
    if (type(path) is not str or not 0 < len(path) <= 4096
            or any(ord(char) < 32 for char in path) or not os.path.isabs(path)
            or not os.path.isdir(path) or not os.access(path, os.W_OK | os.X_OK)):
        raise ValueError
    return path


def _finite_json(value, depth=0, budget=None, *, context=False):
    budget = [10000] if budget is None else budget
    budget[0] -= 1
    if depth > 32 or budget[0] < 0:
        raise ValueError
    if type(value) in (dict, list):
        values = value.values() if type(value) is dict else value
        if type(value) is dict:
            if any(type(key) is not str for key in value):
                raise ValueError
            if context and any(_authority_key(key) for key in value):
                raise ValueError
        for item in values:
            _finite_json(item, depth + 1, budget, context=context)
    elif type(value) not in (str, int, float, bool, type(None)):
        raise ValueError
    elif type(value) is float and not math.isfinite(value):
        raise ValueError


def _unique_object(pairs):
    value = {}
    for key, item in pairs:
        if key in value:
            raise ValueError
        value[key] = item
    return value


class ProcessWorker:
    def __init__(self, argv, *, cwd, cleanup_grace=0.2):
        try:
            if os.name != "posix" or type(argv) not in (list, tuple) or not 1 <= len(argv) <= 128:
                raise ValueError
            if any(type(arg) is not str or not 0 < len(arg) <= 4096 or "\0" in arg for arg in argv):
                raise ValueError
            if not os.path.isabs(argv[0]) or sum(len(arg.encode("utf-8")) for arg in argv) > 32768:
                raise ValueError
            if type(cleanup_grace) not in (int, float) or not 0 < cleanup_grace <= 1:
                raise ValueError
            self._cwd = _directory(cwd)
        except Exception:
            raise ExecutionFailed("Invalid worker configuration") from None
        self._argv = list(argv)
        self._grace = cleanup_grace
        self._process = None
        self._group_gone = False
        self._started = False
        self._cancelled = False
        self._capture_failed = False
        self._output = bytearray()
        self._done = threading.Event()
        self._stop_reader = threading.Event()
        self._reader = None

    def start(self, context):
        if self._started or self._cancelled:
            raise ExecutionFailed("Worker cannot be started")
        self._started = True
        try:
            if type(context) is not dict:
                raise ValueError
            _finite_json(context, context=True)
            payload = json.dumps(context, allow_nan=False).encode("utf-8")
            if len(payload) > MAX_CONTEXT_BYTES:
                raise ValueError
            _directory(self._cwd)
            try:
                scratch = _directory(os.environ.get("TMPDIR", self._cwd))
            except (TypeError, ValueError, OSError):
                scratch = self._cwd
            env = {"PATH": os.defpath, "LANG": "C", "LC_ALL": "C",
                   "HOME": self._cwd, "TMPDIR": scratch}
            with tempfile.TemporaryFile(dir=env["TMPDIR"]) as stdin:
                stdin.write(payload)
                stdin.seek(0)
                self._process = subprocess.Popen(
                    self._argv, cwd=self._cwd, env=env, stdin=stdin,
                    stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                    shell=False, close_fds=True, start_new_session=True,
                )
            self._reader = threading.Thread(target=self._capture, daemon=True)
            self._reader.start()
            # Cancellation can win while Popen is still creating the process.
            if self._cancelled:
                raise ExecutionFailed("Worker launch was cancelled")
        except Exception:
            self.cancel()
            raise ExecutionFailed("Worker launch failed; no retry") from None
        return self

    def _signal(self, sig):
        if self._process is not None and not self._group_gone:
            try:
                os.killpg(self._process.pid, sig)
            except ProcessLookupError:
                self._group_gone = True

    def _wait_group(self):
        process = self._process
        assert process is not None
        deadline = time.monotonic() + self._grace
        while True:
            exited = process.poll() is not None
            self._signal(0)
            if exited and self._group_gone:
                return True
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                return False
            time.sleep(min(0.005, remaining))

    def _capture(self):
        try:
            process = self._process
            assert process is not None and process.stdout is not None
            with process.stdout as stream, selectors.DefaultSelector() as selector:
                os.set_blocking(stream.fileno(), False)
                selector.register(stream, selectors.EVENT_READ)
                while not self._stop_reader.is_set():
                    if not selector.select(0.02):
                        continue
                    data = os.read(stream.fileno(), 65536)
                    if not data:
                        break
                    if len(self._output) + len(data) > MAX_OUTPUT_BYTES:
                        self._capture_failed = True
                        self._signal(signal.SIGKILL)
                        break
                    self._output.extend(data)
        except Exception:
            self._capture_failed = True
            try:
                self._signal(signal.SIGKILL)
            except OSError:
                pass
        finally:
            self._done.set()

    def poll(self):
        return (self._process is not None and self._process.poll() is not None
                and self._done.is_set())

    def result(self):
        process = self._process
        if process is None or not self.poll() or self._cancelled or self._capture_failed:
            raise ExecutionFailed("Worker result unavailable")
        if process.returncode != 0:
            raise ExecutionFailed("Worker failed; reconcile before any new attempt")
        try:
            value = json.loads(self._output.decode("utf-8"), object_pairs_hook=_unique_object)
            _finite_json(value)
            counters = ("usage_units", "model_attempts", "recovery_attempts")
            if type(value) is not dict or set(value) != {"output", *counters}:
                raise ValueError
            if any(type(value[key]) is not int or not 0 <= value[key] <= 2**63 - 1
                   for key in counters):
                raise ValueError
            return value
        except Exception:
            raise ExecutionFailed("Invalid worker result") from None

    def cancel(self):
        self._cancelled = True
        stopped = self._process is None
        try:
            if self._process is not None:
                self._signal(signal.SIGTERM)
                stopped = self._wait_group()
                if not stopped:
                    self._signal(signal.SIGKILL)
                    stopped = self._wait_group()
        except OSError:
            stopped = False
        finally:
            self._stop_reader.set()
            if self._reader is not None and self._reader.ident is not None:
                self._reader.join(timeout=self._grace)
            if self._reader is not None and self._reader.is_alive():
                stopped = False
            self._output.clear()
        return {"local_stopped": stopped, "remote_acknowledged": False}
