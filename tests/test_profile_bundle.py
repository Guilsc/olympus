import json
import unittest

from olympus.profile_bundle import render_profile_files


class ProfileBundleTests(unittest.TestCase):
    def test_fully_restricted_identity_is_prepared_before_native_import(self):
        profile = {"name": "olympus-zeus", "role": "governor", "identity": "Canonical governor",
                   "soul": "Governance only", "memory": {"path": "memories/governor"}}
        seed = {"model": {"provider": "custom:fixture", "default": "fixture-free-route"},
                "providers": {"fixture": {"api": "https://fixture.invalid/v1", "key_env": "FIXTURE_KEY"}}}
        files = render_profile_files(profile, seed, ["cli", "telegram", "api_server"], ["terminal", "file", "delegation"], "Exact legacy contract", "Versioned companion")
        config = json.loads(files["config.yaml"])
        self.assertEqual(config["platform_toolsets"]["cli"], ["no_mcp"])
        self.assertEqual(config["fallback_providers"], [])
        self.assertEqual(config["mcp_servers"], {})
        self.assertEqual(config["agent"]["disabled_toolsets"], ["delegation", "file", "terminal"])
        self.assertEqual(config["model"], seed["model"])
        self.assertNotIn("auth.json", files)
        self.assertNotIn("FIXTURE_KEY=", files[".env"])
        self.assertIn("Exact legacy contract", files["AGENTS.md"])
        self.assertIn("Versioned companion", files["AGENTS.md"])
        self.assertIn("memories/governor/MEMORY.md", files)

    def test_inline_credentials_and_remote_http_are_refused(self):
        profile = {"name": "olympus-zeus", "role": "governor", "identity": "Governor", "soul": "Governance", "memory": {"path": "memories/governor"}}
        for provider in [{"api": "https://fixture.invalid/v1", "api_key": "sensitive-fixture"},
                         {"api": "http://fixture.invalid/v1", "key_env": "FIXTURE_KEY"},
                         {"api": "https://user:pass@fixture.invalid/v1", "key_env": "FIXTURE_KEY"}]:
            with self.subTest(provider_fields=list(provider)), self.assertRaises(ValueError):
                render_profile_files(profile, {"model": {"provider": "custom:fixture", "default": "fixture"}, "providers": {"fixture": provider}}, ["cli"], ["terminal"], "Legacy", "Companion")


if __name__ == "__main__":
    unittest.main()
