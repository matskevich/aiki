import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class CatalogContract(unittest.TestCase):
    def invoke(self, *arguments, catalog=None):
        with tempfile.TemporaryDirectory() as directory:
            command = [sys.executable, str(ROOT / "tools/catalog.py")]
            if catalog is not None:
                path = Path(directory) / "catalog.json"
                path.write_text(json.dumps(catalog))
                command += ["--catalog", str(path)]
            return subprocess.run(command + list(arguments), capture_output=True, text=True, timeout=10)

    def source(self):
        return json.loads((ROOT / "registry/components.json").read_text())

    def test_plan_requires_tasks_but_does_not_enable_optional_devices(self):
        result = self.invoke("plan", "orchestration", "notifications")
        self.assertEqual(result.returncode, 0, result.stderr)
        value = json.loads(result.stdout)
        self.assertEqual([c["id"] for c in value["ordered_components"]],
                         ["tasks", "orchestration", "notifications"])
        self.assertEqual(value["execution"], "none")
        self.assertEqual(value["independent_acceptance"], "not_established_by_plan")
        self.assertIn("orchestration", value["availability_gaps"])

    def test_unknown_component_has_actionable_error(self):
        result = self.invoke("plan", "unknown-piece")
        self.assertEqual(result.returncode, 2)
        self.assertIn("unknown component: unknown-piece", result.stderr)

    def test_setup_growth_keeps_one_plugin_and_does_not_enable_other_accounts(self):
        first = self.invoke("setup", "messaging", "--add", "telegram")
        second = self.invoke("setup", "messaging", "--add", "telegram", "whatsapp")
        self.assertEqual(first.returncode, 0, first.stderr)
        self.assertEqual(second.returncode, 0, second.stderr)
        a, b = json.loads(first.stdout), json.loads(second.stdout)
        self.assertEqual(a["plugin"], b["plugin"])
        self.assertEqual(a["plugin"]["id"], "aiki")
        self.assertNotIn("whatsapp", [c["id"] for c in a["ordered_components"]])
        self.assertIn("whatsapp", [c["id"] for c in b["ordered_components"]])
        self.assertEqual(b["execution"], "none")
        self.assertEqual(b["plugin"]["installation_acceptance"], "not_verified")

    def test_coordinator_choices_reuse_entry_without_silently_adding_an_executor(self):
        native = self.invoke("setup", "follow-through", "--coordinator", "host-native", "--add", "telegram")
        owned = self.invoke("setup", "follow-through", "--coordinator", "aiki", "--add", "telegram")
        self.assertEqual(native.returncode, 0, native.stderr)
        self.assertEqual(owned.returncode, 0, owned.stderr)
        a, b = json.loads(native.stdout), json.loads(owned.stdout)
        self.assertEqual(a["plugin"], b["plugin"])
        self.assertNotIn("tasks", [c["id"] for c in a["ordered_components"]])
        self.assertTrue({"tasks", "orchestration", "watches", "notifications"} <=
                        {c["id"] for c in b["ordered_components"]})
        for module in ["orchestration", "conversation"]:
            result = self.invoke("setup", "follow-through", "--coordinator", "host-native", "--add", module)
            self.assertEqual(result.returncode, 2)
            self.assertIn("task executor", result.stderr)

    def test_setup_rejects_unoffered_modules_and_unknown_profiles(self):
        for args in [("setup", "missing"), ("setup", "messaging", "--add", "payments")]:
            result = self.invoke(*args)
            self.assertEqual(result.returncode, 2)

    def test_check_validates_setup_references(self):
        with tempfile.TemporaryDirectory() as directory:
            data = json.loads((ROOT / "registry/setups.json").read_text())
            data["profiles"][0]["optional"].append("nonexistent-provider")
            path = Path(directory) / "setups.json"
            path.write_text(json.dumps(data))
            result = self.invoke("--setups", str(path), "check")
            self.assertEqual(result.returncode, 2)
            self.assertIn("unknown setup component", result.stderr)

    def test_metadata_cannot_masquerade_as_live_probe(self):
        catalog = self.source()
        catalog["components"][0]["live_status"] = "ready"
        result = self.invoke("list", catalog=catalog)
        self.assertEqual(result.returncode, 2)
        self.assertIn("cannot assert live readiness", result.stderr)

    def test_rejects_dependency_cycle_before_reporting_plan(self):
        catalog = self.source()
        index = {c["id"]: c for c in catalog["components"]}
        index["tasks"]["requires"] = ["orchestration"]
        index["tasks"]["optional"] = []
        result = self.invoke("plan", "orchestration", catalog=catalog)
        self.assertEqual(result.returncode, 2)
        self.assertIn("dependency cycle", result.stderr)


if __name__ == "__main__":
    unittest.main()
