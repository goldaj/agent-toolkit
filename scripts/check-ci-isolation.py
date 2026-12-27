"""Regression checks for the toolkit's local-only CI contracts, not a sandbox."""
from fnmatch import fnmatchcase
from pathlib import Path
import re
import unittest

import yaml


WORKFLOWS = Path(__file__).resolve().parents[1] / ".github/workflows"
COMMON = "toolkit-contracts.yml"
LITERARY = "literary-provider.yml"


def check_steps(workflow):
    for job in workflow["jobs"].values():
        if "uses" in job:
            raise ValueError("review reusable workflow before enabling it")
        checkouts = 0
        for step in job["steps"]:
            action = step.get("uses", "").split("@")[0]
            options = step.get("with", {})
            if action == "actions/checkout":
                checkouts += 1
                if set(options) != {"persist-credentials"} or options["persist-credentials"] != "false":
                    raise ValueError("checkout must use this repository without retained credentials")
            elif action and action not in {"actions/setup-python", "actions/setup-node"}:
                raise ValueError("unreviewed CI action")
            script = step.get("run", "")
            if re.search(r"git\b[^\n]*\b(clone|pull|fetch|submodule)\b|github\.com/|"
                         r"\b(curl|wget|gh)\b|compare[_-]source|compare-lab|--lab\b", script, re.I):
                raise ValueError("external source step in automatic CI")
        if checkouts != 1:
            raise ValueError("expected one local checkout per job")


def selected(workflows, event, file):
    # Only the simple positive paths used here, not the full Actions glob language.
    result = set()
    for name, workflow in workflows.items():
        spec = workflow["on"][event] or {}
        paths = spec.get("paths", ["**"])
        if "paths-ignore" in spec or any(p.startswith("!") for p in paths):
            raise ValueError("review path exclusions")
        if any(fnmatchcase(file, p) for p in paths):
            result.add(name)
    return result


class Isolation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.workflows = {
            path.name: yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
            for path in WORKFLOWS.iterdir() if path.suffix in {".yaml", ".yml"}
        }

    def test_local_steps(self):
        for name, workflow in self.workflows.items():
            with self.subTest(name=name):
                check_steps(workflow)

    def test_read_only_unprivileged_workflows(self):
        for name, workflow in self.workflows.items():
            with self.subTest(name=name):
                self.assertNotIn("pull_request_target", workflow["on"])
                self.assertEqual(workflow.get("permissions"), {"contents": "read"})
                for job in workflow["jobs"].values():
                    self.assertEqual(job.get("runs-on"), "ubuntu-latest")
                    self.assertNotIn("permissions", job)
                self.assertNotIn("secrets.", (WORKFLOWS / name).read_text(encoding="utf-8"))

    def test_triggers(self):
        for event in ("pull_request", "push"):
            for name, workflow in self.workflows.items():
                self.assertIn(name, selected(self.workflows, event, ".github/workflows/" + name))
                if name != COMMON:
                    self.assertTrue(workflow["on"][event]["paths"])
            self.assertEqual(selected(self.workflows, event, "catalog/capabilities.json"), {COMMON})
            for path in ("docs/providers/novel-writing-toolkit.md", "skills/narrative-review/SKILL.md"):
                self.assertEqual(selected(self.workflows, event, path), {COMMON, LITERARY})
            for name, path in {
                "ai-evaluation": "ai", "ar-simulation": "data-measurement",
                "web-qa": "web-qa", "live2d": "graphics-animation/live2d",
                "mobile-qa": "mobile-qa", "game-coverage": "game-development",
                "game-balancing": "game-development/balancing",
            }.items():
                self.assertIn(name + "-extraction.yml",
                              selected(self.workflows, event, f"tools/{path}/tests/fixture"))

    def test_foreign_checkout_and_fetch_rejected(self):
        checkout = {"uses": "actions/checkout@v4", "with": {"persist-credentials": "false"}}
        for step in ({"uses": "actions/checkout@v4", "with": {"repository": "example/other"}},
                     {"run": "git clone other"}, {"run": "python tests/compare_source.py source"}):
            with self.assertRaises(ValueError):
                check_steps({"jobs": {"test": {"steps": [checkout, step]}}})


if __name__ == "__main__":
    unittest.main(verbosity=2)
