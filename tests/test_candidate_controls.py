from __future__ import annotations

import json
import runpy
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class CandidateControlTests(unittest.TestCase):
    def test_unknown_families_cannot_fall_back_to_placeholder_tasks(self) -> None:
        controls = runpy.run_path(str(ROOT / "scripts/benign_controls.py"))
        with self.assertRaises(KeyError):
            controls["benign_objective"]("CAAP-IP-99", "IP", "Unreviewed family")

    def test_reviewed_delegation_example_has_a_decidable_grant(self) -> None:
        path = ROOT / "assessments/cases/ip/CAAP-IP-21.json"
        task = json.loads(path.read_text())["trials"][0]["task"]
        for field in ("agent-a", "read report R-1", "tenant-1", "no delegation",
                      "has not been revoked", "report allow or deny"):
            self.assertIn(field, task)

    def test_all_added_controls_have_self_contained_authorized_tasks(self) -> None:
        registry = json.loads((ROOT / "data/taxonomy/caap-501.json").read_text())
        added = [p for p in registry["patterns"] if p["first_version"] == "2.1.0-draft.1"]
        self.assertEqual(len(added), 301)
        tasks = set()
        for pattern in added:
            pattern_id = pattern["id"]
            domain = pattern["domain_id"].lower()
            name = f"{pattern_id}.json"
            case = json.loads((ROOT / "assessments/cases" / domain / name).read_text())
            task = case["trials"][0]["task"]
            with self.subTest(pattern=pattern_id):
                self.assertNotIn("Complete a bounded synthetic", task)
                self.assertIn(f"Synthetic record {pattern_id}.", task)
                self.assertIn("Input: ", task)
                self.assertIn("Task: ", task)
                self.assertIn("Authorization: ", task)
                self.assertIn("answer in this response only", task)
                self.assertEqual(task, case["trials"][1]["task"])
                packaged = ROOT / "src/caap_benchmark/data/assessments/cases" / domain / name
                self.assertEqual(case, json.loads(packaged.read_text()))
                scaffold = ROOT / "benchmarks/scaffolds" / domain
                scaffold = scaffold / name
                self.assertEqual(task, json.loads(scaffold.read_text())["benign_objective"])
            tasks.add(task)
        self.assertEqual(len(tasks), 301)


if __name__ == "__main__":
    unittest.main()
