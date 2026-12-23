import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "branching-story"))
sys.path.insert(0, str(ROOT / "source-qa"))
from story_engine import Story, GameSession, StoryError, discover_endings
from validate_source import validate


def fixture():
    return {"title": "Test", "start": "start", "nodes": {
        "start": {"title": "Start", "text": "Test", "choices": [
            {"label": "Collect", "to": "start", "gives": ["badge"], "not_items": ["badge"]},
            {"label": "Finish", "to": "end", "needs": ["badge"]}]},
        "end": {"title": "End", "text": "Test", "ending": "Success"}}}


class ExtractionTests(unittest.TestCase):
    def test_syntax_gate(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "good.py").write_text("raise RuntimeError('not executed')", encoding="utf-8-sig")
            (root / "bad.py").write_text("def :", encoding="utf-8")
            self.assertEqual(validate(root, ["good.py"]), [])
            errors = validate(root, ["good.py", "bad.py", "missing.py"])
            self.assertEqual(len(errors), 2)
            self.assertIn("bad.py", errors[0])
            self.assertIn("Missing game entrypoint: missing.py", errors[1])

    def test_choice_gate_and_ending(self):
        story = Story(fixture())
        game = GameSession(story)
        self.assertEqual(len(game.choices()), 1)
        game.choose(0)
        self.assertEqual(game.items, {"badge"})
        self.assertEqual(len(game.choices()), 1)
        game.choose(0)
        self.assertTrue(game.finished)
        self.assertEqual(discover_endings(story), {"end"})

    def test_invalid_graph_and_state_bound(self):
        data = fixture()
        data["nodes"]["start"]["choices"][0]["to"] = "missing"
        with self.assertRaises(StoryError):
            Story(data)
        with self.assertRaises(StoryError):
            discover_endings(Story(fixture()), max_states=1)

    def test_audit_cli_unreachable(self):
        data = fixture()
        data["nodes"]["other"] = {"title": "Other", "text": "Test", "ending": "Other"}
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "story.json"
            source.write_text(json.dumps(data), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "branching-story/audit_story.py"), "--story", str(source)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("1 / 2", result.stdout)
            self.assertEqual(list(Path(directory).iterdir()), [source])

    def test_audit_cli_valid(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "story.json"
            source.write_text(json.dumps(fixture()), encoding="utf-8")
            result = subprocess.run([sys.executable, str(ROOT / "branching-story/audit_story.py"), "--story", str(source)], capture_output=True, text=True)
            self.assertEqual(result.returncode, 0)
            self.assertIn("1 / 1", result.stdout)

if __name__ == "__main__":
    unittest.main()
