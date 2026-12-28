"""Exercise the gateway looking up its own room from a viewer turn."""
import asyncio
import sys
import threading
import unittest
from contextlib import asynccontextmanager, nullcontext
from types import SimpleNamespace
from unittest.mock import patch

from olympus import council


class RoomDiscovery(unittest.IsolatedAsyncioTestCase):
    async def test_gateway_can_answer_its_own_probe(self):
        loop = asyncio.get_running_loop()
        ready = threading.Event()

        def discover(home):
            self.assertEqual(home, council.HOST)
            loop.call_soon_threadsafe(ready.set)
            state = "ready" if ready.wait(1) else "timeout"
            return SimpleNamespace(state=state, endpoint="fixture")

        @asynccontextmanager
        async def connect(*, endpoint):
            self.assertEqual(endpoint, "fixture")
            yield "room client"

        stubs = {
            "agent.runtime_scope": SimpleNamespace(bind_profile_scope=nullcontext_scope),
            "hermes_cli.gateway_runtime": SimpleNamespace(discover_gateway_endpoint=discover),
            "hermes_cli.gateway_client": SimpleNamespace(connect_gateway=connect),
        }
        with patch.dict(sys.modules, stubs):
            async with council.connection() as client:
                self.assertEqual(client, "room client")


def nullcontext_scope(home, *, hydrate_secrets):
    assert home == council.HOST and not hydrate_secrets
    return nullcontext()
