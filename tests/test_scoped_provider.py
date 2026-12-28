import copy
import json
import os
from pathlib import Path
import tempfile
import unittest

from olympus.provider_secret_helper import KEY_ENV, PROVIDER, PROFILE_ROLES, ScopeError, resolve_scoped_provider


class ScopedProviderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR'))
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.home = self.root / "profiles/olympus-zeus"
        self.home.mkdir(parents=True)
        (self.home / "olympus-identity.json").write_text(json.dumps({"name": "olympus-zeus", "role": "governor"}))
        self.config = {"model": {"provider": PROVIDER, "default": "free-auto"},
                       "providers": {"omniroute-vps": {"api": "https://fixture.invalid/v1", "key_env": KEY_ENV}}, "fallback_providers": []}
        self.configs = {self.root / "config.yaml": copy.deepcopy(self.config), self.home / "config.yaml": copy.deepcopy(self.config)}
        self.reads = []

    def secrets(self, path):
        self.reads.append(path)
        return {KEY_ENV: "fixture-only-provider-value", "OTHER_PROVIDER_KEY": "fixture-unrelated", "TELEGRAM_BOT_TOKEN": "fixture-unrelated-bot"}

    def resolve(self, home=None, requested_key=""):
        return resolve_scoped_provider(home or self.home, root=self.root, requested_key=requested_key,
                                       config_reader=lambda path: self.configs[path], secret_reader=self.secrets)

    def test_single_source_exports_only_one_existing_provider_key(self):
        self.assertEqual(self.resolve(), {KEY_ENV: "fixture-only-provider-value"})
        self.assertEqual(self.reads, [self.root / ".env"])
        self.assertFalse((self.home / ".env").exists())
        self.assertEqual(len(PROFILE_ROLES), 8)

    def test_unapproved_profile_key_and_symlink_fail_before_secret_read(self):
        for home, key in [(self.root, ""), (self.root / "profiles/other-project", ""), (self.home, "OTHER_PROVIDER_KEY")]:
            with self.subTest(home=home.name, key=key), self.assertRaises(ScopeError):
                self.resolve(home, key)
        link = self.root / "profiles/olympus-apollo"
        link.symlink_to(self.home, target_is_directory=True)
        with self.assertRaises(ScopeError):
            self.resolve(link)
        self.assertEqual(self.reads, [])

    def test_provider_or_endpoint_drift_fails_before_secret_read(self):
        for field, value in [("api", "https://other.invalid/v1"), ("api", "http://fixture.invalid/v1"), ("key_env", "OTHER_PROVIDER_KEY")]:
            self.configs[self.home / "config.yaml"] = copy.deepcopy(self.config)
            self.configs[self.home / "config.yaml"]["providers"]["omniroute-vps"][field] = value
            with self.subTest(field=field), self.assertRaises(ScopeError):
                self.resolve()
        self.assertEqual(self.reads, [])

    def test_missing_or_multiline_secret_is_not_modified_or_exported(self):
        for value in (None, "", "value\nOTHER=value", "value\x00", "non-ascii-\u200b", " leading", "trailing ", "'quoted'"):
            with self.subTest(case=type(value).__name__), self.assertRaises(ScopeError):
                resolve_scoped_provider(self.home, root=self.root, requested_key="", config_reader=lambda path: self.configs[path], secret_reader=lambda path: {KEY_ENV: value})


if __name__ == "__main__":
    unittest.main()
