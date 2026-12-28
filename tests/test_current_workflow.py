"""Offline invariants spanning the public contracts and the native adapters."""
import json
from pathlib import Path
import unittest
from unittest.mock import patch
from xml.etree import ElementTree

from olympus import council, delegation, knowledge, knowledge_transport, team_workflow

ROOT = Path(__file__).resolve().parents[1]


class CurrentWorkflow(unittest.TestCase):
    def test_one_room_six_specialists_eight_role_focuses(self):
        roles = json.loads((ROOT / "config/team/roles.json").read_text())
        self.assertEqual(set(knowledge.BASE), set(roles))
        self.assertEqual({"olympus-" + role for role in roles}, team_workflow.PROFILES)
        members = council.members()
        self.assertEqual({m["profile"] for m in members}, delegation.DOMAINS)
        self.assertEqual(len(members), 6)
        self.assertEqual(council.PLANNING_ROOM, "olympus-specialists")
        with self.assertRaises(ValueError):
            council.select_turns({"members": members}, ["olympus-zeus"])

    def test_examples_cover_all_roles(self):
        contracts = [ROOT / "config/governor.md", ROOT / "config/orchestrator.md"]
        contracts.extend((ROOT / "config/domain_owners").glob("*.md"))
        self.assertEqual(len(contracts), 8)
        for path in contracts:
            self.assertEqual(path.read_text().count("OLYMPUS_ROLE_ADDITIONS_V1"), 1)

    def test_no_private_token_for_insecure_or_public_host(self):
        for url in [None, "http://fixture.invalid/mcp", "https://agentwikis.com/mcp",
                    "https://viewer@fixture.invalid/mcp"]:
            with self.subTest(url=url), patch.object(knowledge_transport, "URL", url):
                with self.assertRaises(ValueError):
                    knowledge_transport.Reader(url)

    def test_diagrams_have_text_alternatives(self):
        for name in ("architecture", "workflow", "knowledge"):
            root = ElementTree.parse(ROOT / "docs/assets" / (name + ".svg")).getroot()
            for tag in ("title", "desc"):
                self.assertTrue(root.findtext("{http://www.w3.org/2000/svg}" + tag))
