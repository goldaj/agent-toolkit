import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from paired_evaluate import evaluate, load_cases


def fixture():
    cases = {t + v: dict(task_id=t, variant=v)
             for t in ("one", "two", "three") for v in ("a", "b")}
    answers = dict.fromkeys(("one", "two", "three"), "7")
    rows = [dict(run_id="r", model="fixture", synthetic=True, case_id=k, output=o)
            for k, o in [("onea", " 7 "), ("oneb", "7"), ("twoa", "7"),
                         ("twob", "0"), ("threea", "7")]]
    return rows, cases, answers


class PairedEvaluation(unittest.TestCase):
    def test_paired(self):
        rows, cases, answers = fixture()
        r = evaluate(rows, cases, answers)[0]
        self.assertEqual(r["complete"], 2)
        self.assertEqual(r["missing"], 1)
        self.assertEqual(r["accuracy"], {"a": 1, "b": .5})
        self.assertEqual(r["spread"], .5)
        self.assertEqual(r["discordance"], .5)
        self.assertEqual(r["all_correct"], .5)
        self.assertEqual(r["pairs"]["a vs b"], {"a_only": 1, "b_only": 0})

    def test_incomplete(self):
        rows, cases, answers = fixture()
        r = evaluate(rows[:1], cases, answers)[0]
        self.assertEqual(r["complete"], 0)
        self.assertEqual(r["missing"], 3)
        self.assertEqual(r["accuracy"], {"a": None, "b": None})
        self.assertIsNone(r["spread"])
        self.assertIsNone(r["discordance"])

    def test_groups_and_origin(self):
        rows, cases, answers = fixture()
        other = [dict(row, synthetic=False) for row in rows]
        third = [dict(row, model="second") for row in rows]
        result = evaluate(rows + other + third, cases, answers)
        self.assertEqual([(r["model"], r["synthetic"]) for r in result],
                         [("fixture", False), ("fixture", True), ("second", True)])
        self.assertTrue(all(r["complete"] == 2 for r in result))

    def test_duplicate_and_unknown(self):
        rows, cases, answers = fixture()
        for bad in (rows + rows[:1], rows + [dict(rows[0], case_id="absent")]):
            with self.assertRaises(ValueError):
                evaluate(bad, cases, answers)

    def test_invalid_types(self):
        rows, cases, answers = fixture()
        for change in (dict(synthetic=1), dict(output=7), dict(run_id=None), dict(model=" ")):
            with self.assertRaises(ValueError):
                evaluate([dict(rows[0], **change)], cases, answers)

    def test_invalid_manifest(self):
        rows, cases, answers = fixture()
        with self.assertRaises(ValueError):
            evaluate(rows, dict(cases, alias=cases["onea"]), answers)
        with self.assertRaises(ValueError):
            evaluate(rows, cases, {"one": "7"})
        with self.assertRaises(ValueError):
            evaluate(rows, {}, answers)

    def test_manifest_requires_same_variants_even_without_rows(self):
        _, cases, answers = fixture()
        del cases["threeb"]
        with self.assertRaisesRegex(ValueError, "same variants"):
            evaluate([], cases, answers)

    def test_optimized_parity_rejects_unpinned_source(self):
        script = Path(__file__).with_name("compare_source.py")
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "evaluate.py"
            source.write_text("def evaluate(*args): return []", encoding="utf-8")
            result = subprocess.run([sys.executable, "-O", str(script), str(source)],
                                    capture_output=True, text=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("source blob", result.stderr)

    def test_cli_and_duplicate_json_key(self):
        rows, cases, answers = fixture()
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "cases.json").write_text(json.dumps([dict(c, id=k) for k, c in cases.items()]), encoding="utf-8")
            (tmp / "answers.json").write_text(json.dumps(answers), encoding="utf-8")
            (tmp / "run.jsonl").write_text("\n".join(map(json.dumps, rows)), encoding="utf-8")
            command = [sys.executable, str(root / "paired_evaluate.py"),
                       str(tmp / "run.jsonl"), "--cases", str(tmp / "cases.json"),
                       "--answers", str(tmp / "answers.json")]
            result = subprocess.run(command, capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(result.stdout), evaluate(rows, cases, answers))
            (tmp / "cases.json").write_text('[{"id":"a","id":"b"}]', encoding="utf-8")
            self.assertNotEqual(subprocess.run(command, capture_output=True).returncode, 0)
            with self.assertRaises(ValueError):
                load_cases(tmp / "cases.json")

    def test_empty_runs(self):
        _, cases, answers = fixture()
        self.assertEqual(evaluate([], cases, answers), [])


if __name__ == "__main__":
    unittest.main()
