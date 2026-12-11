"""Offline checks for declarations, not installed Hermes permissions."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
EXPECTED = {
    "governor": ("zeus", None, "config/governor.md"),
    "orchestrator": ("hermes", None, "config/orchestrator.md"),
    "professional_delivery_owner": ("apollo", "professional_delivery", "config/domain_owners/professional_delivery.md"),
    "research_learning_owner": ("athena", "research_learning", "config/domain_owners/research_learning.md"),
    "personal_life_owner": ("hestia", "personal_life", "config/domain_owners/personal_life.md"),
    "systems_automation_owner": ("hephaestus", "systems_automation", "config/domain_owners/systems_automation.md"),
    "experimentation_owner": ("prometheus", "experimentation", "config/domain_owners/experimentation.md"),
    "creative_media_owner": ("aphrodite", "creative_media", "config/domain_owners/creative_media.md"),
}


def load(name):
    return json.loads((ROOT / "config/runtime" / name).read_text(encoding="utf-8"))


class ProfileConfigurationTests(unittest.TestCase):
    def test_exact_canonical_mapping_matches_theme_and_readable_contracts(self):
        registry = load("profiles.json")
        self.assertEqual(registry["status"], "declaration_only")
        self.assertFalse(registry["activate"])
        profiles = registry["profiles"]
        self.assertEqual(set(profiles), set(EXPECTED))
        theme = (ROOT / "config/theme.yaml").read_text(encoding="utf-8")
        names, memories = [], []
        for identifier, (god, domain, source) in EXPECTED.items():
            with self.subTest(identifier=identifier):
                profile = profiles[identifier]
                role = "domain_owner" if domain else identifier
                self.assertEqual(profile["name"], "olympus-" + god)
                self.assertEqual(profile["role"], role)
                self.assertEqual(profile["domain"], domain)
                self.assertEqual(profile["source_contract"], source)
                contract = (ROOT / source).read_text(encoding="utf-8")
                self.assertIn("# Canonical role: " + role, contract)
                if domain:
                    self.assertIn("`" + identifier + "`", contract)
                    self.assertRegex(theme, rf"(?m)^  {domain}:\n    display_name: .+\n    theme_owner: {god.capitalize()}$")
                else:
                    self.assertRegex(theme, rf"(?m)^  {identifier}: {god.capitalize()}$")
                self.assertIn(identifier, profile["identity"])
                self.assertIn(source, profile["soul"])
                self.assertIn("declarative", profile["soul"].lower())
                self.assertEqual(profile["memory"]["base"], "profile_home")
                path = Path(profile["memory"]["path"])
                self.assertFalse(path.is_absolute())
                self.assertNotIn("..", path.parts)
                self.assertEqual(profile["memory"]["shared"], False)
                names.append(profile["name"])
                memories.append(str(path))
        self.assertEqual(len(set(names)), 8)
        self.assertEqual(len(set(memories)), 8)

    def test_profiles_have_no_ambient_credentials_execution_or_physical_model(self):
        registry = load("profiles.json")
        self.assertEqual(registry["model_references"], {"main": {
            "kind": "native_resolver_default", "physical_model": None,
            "provider_override": None, "credentials": "not_copied",
            "missing_resolution": "block_activation"}})
        for profile in registry["profiles"].values():
            with self.subTest(profile=profile["name"]):
                self.assertFalse(profile["activate"])
                self.assertEqual(profile["auth"], {"inherit": False, "clone": False})
                self.assertEqual(profile["gateway"], {"enabled": False, "create": False})
                self.assertEqual(profile["cron"], {"enabled": False})
                for capability in ("tools", "skills"):
                    self.assertEqual(profile[capability], {"default": "deny", "allow": []})
                self.assertEqual(profile["model"], {
                    "reference": "main", "resolution": "native_resolver_default",
                    "copy_credentials": False, "fallbacks": [],
                    "fallback_policy": "explicit_approval_only"})
                boundary = profile["boundaries"]
                self.assertEqual(boundary["cross_realm_escalation"], "orchestrator")
                self.assertEqual(boundary["execution"], "source_contract_only_no_tools_or_runtime_dispatch")
                self.assertEqual(boundary["delegation"], "conceptual_handoffs_only_no_worker_spawn")
                self.assertTrue(boundary["authority"])
                self.assertFalse(boundary["governance_override"])
                self.assertFalse(boundary["host_identity_inheritance"])

    def test_plugins_and_telegram_are_pinned_canonical_and_fail_closed(self):
        config = load("integrations.json")
        self.assertEqual(config["status"], "partially_provisioned_inactive")
        self.assertFalse(config["activate"])
        pins = {
            "advanced_delegation": ("1.0.0", "e404b6816b20237a82f6fbe2749b5a576cf75dba", ">=0.22.5"),
            "agent_importers": ("1.2.1", "471acd3b4d0d5c12f6f0f6b42db4a2f52a912dba", ">=0.21.6"),
            "bot_forge": ("0.15.3", "b313916b25aa631af7b473cd0ac1d72737b0aa72", ">=0.21"),
        }
        plugins = config["plugins"]
        self.assertEqual(set(plugins), set(pins))
        audit = (ROOT / "docs/v1.2/AS_IS_GAP_REPORT.md").read_text(encoding="utf-8")
        for identifier, (version, pin, minimum) in pins.items():
            plugin = plugins[identifier]
            self.assertEqual((plugin["version"], plugin["source_pin"], plugin["requires_hermes"]), (version, pin, minimum))
            self.assertIn(pin, audit)
            self.assertIn(pin, plugin["source_url"])
            self.assertEqual(plugin["installed"], identifier == "advanced_delegation")
            self.assertFalse(plugin["activate"])
            self.assertLessEqual(set(plugin["targets"]), set(EXPECTED))
        delegation = plugins["advanced_delegation"]
        self.assertEqual(delegation["targets"], ["orchestrator"])
        self.assertEqual(delegation["observed_hermes"], "0.22.7")
        self.assertTrue(delegation["enabled"])
        self.assertEqual(delegation["state"], "installed_enabled_native_tool_gated")
        self.assertEqual(plugins["bot_forge"]["state"], "deferred_native_cli_preferred")
        self.assertEqual(plugins["agent_importers"]["targets"], [])
        self.assertEqual(plugins["agent_importers"]["import_auth"], False)
        self.assertEqual(plugins["agent_importers"]["approved_items"], [])
        self.assertTrue(plugins["agent_importers"]["dry_run_required"])
        telegram = config["telegram"]
        self.assertFalse(telegram["activate"])
        self.assertEqual(telegram["ingress"], "existing_shared_ingress")
        self.assertFalse(telegram["new_gateway"])
        self.assertFalse(telegram["new_poller"])
        self.assertEqual(telegram["unmatched_route"], "deny")
        self.assertEqual(set(telegram["routes"]), set(EXPECTED))
        self.assertEqual(telegram["activation_gates"], [
            "verify_exact_chat_and_thread_ids", "verify_authorized_user_ids",
            "verify_existing_ingress_auth", "verify_profile_isolation_and_effective_permissions",
            "explicit_human_activation_approval"])
        for identifier, route in telegram["routes"].items():
            self.assertEqual(route, {"profile_id": identifier, "activate": False,
                "chat_id": None, "thread_id": None, "authorized_user_ids": [],
                "ids_verified": False, "auth_verified": False})
        def check_keys(value):
            if isinstance(value, dict):
                for key, item in value.items():
                    self.assertNotRegex(key.lower(), r"token|password|secret|api_key")
                    check_keys(item)
            elif isinstance(value, list):
                for item in value:
                    check_keys(item)
        check_keys(config)


if __name__ == "__main__":
    unittest.main()
