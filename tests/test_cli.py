import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CommandLineTests(unittest.TestCase):
    def test_local_planning_is_durable_and_does_not_activate_native_execution(self):
        with tempfile.TemporaryDirectory(dir=os.environ.get('TMPDIR')) as tmp:
            ledger = str(Path(tmp) / "missions.sqlite3")
            intent = Path(tmp) / "intent.txt"
            intent.write_text("Explicit local fixture initiative", encoding="utf-8")
            command = [sys.executable, "-B", "-m", "olympus", "plan", "--ledger", ledger,
                       "--source-id", "local-fixture", "--intent-file", str(intent),
                       "--lead-owner", "professional_delivery_owner", "--capability", "professional.business_prospecting",
                       "--capability", "research.web_search"]
            first = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(first.returncode, 0, first.stderr)
            created = json.loads(first.stdout)
            self.assertFalse(created["native_execution_active"])
            self.assertEqual(created["mission"]["participants"], ["orchestrator", "professional_delivery_owner", "research_learning_owner"])
            repeated = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(repeated.stdout), created)
            shown = subprocess.run([sys.executable, "-B", "-m", "olympus", "mission", "--ledger", ledger,
                                    "--mission-id", created["mission"]["mission_id"]], capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(shown.stdout)["mission"], created["mission"])
            with open(intent, "w", encoding="utf-8") as source:
                source.write("Conflicting local fixture intent")
            conflict = subprocess.run(command, capture_output=True, text=True)
            self.assertEqual(conflict.returncode, 2)
            self.assertNotIn("Conflicting local fixture intent", conflict.stderr)


if __name__ == "__main__":
    unittest.main()
