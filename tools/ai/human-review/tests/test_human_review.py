import copy
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from human_review import CRITERIA, diagnostics, paired_report, response_digest, score


def pair():
    rows, key = [], []
    for scenario in ("one", "two"):
        for checkpoint, rating in (("base", 1), ("candidate", 2)):
            row = dict(id=f"{scenario}-{checkpoint}", user="Question " + scenario,
                       history=[{"role":"user","content":"Contexte"},
                                {"role":"assistant","content":"Précision"}],
                       answer="Réponse synthétique", **dict.fromkeys(CRITERIA, rating))
            rows.append(row)
            key.append(dict(id=row["id"], checkpoint=checkpoint, scenario=scenario,
                            family="fixture", digest=response_digest(row)))
    return rows, key


class HumanReviewTests(unittest.TestCase):
    def test_paired_score_and_default_threshold(self):
        rows, key = pair()
        report = score(rows, key)
        self.assertEqual(report["scenarios"], 2)
        self.assertFalse(report["human_scores"]["candidate"]["threshold_met"])
        report = paired_report(rows, key, "base", "candidate", 2)
        self.assertTrue(report["review_gate"])
        self.assertEqual(report["delta"], dict.fromkeys(CRITERIA, 1))

    def test_declined_gate_on_regression(self):
        rows, key = pair()
        rows[1]["pertinence"] = 0
        self.assertFalse(paired_report(rows, key, "base", "candidate", 2)["review_gate"])

    def test_response_prompt_history_tampering(self):
        for field, value in (("answer","Modifié"), ("user","Modifié"), ("history",[])):
            rows, key = pair()
            rows[0][field] = value
            with self.assertRaisesRegex(ValueError, "modifié"):
                score(rows,key)

    def test_mismatch_and_unpaired(self):
        rows, key = pair()
        with self.assertRaisesRegex(ValueError, "apparié"):
            score(rows[:-1], key[:-1])
        key[1]["family"] = "other"
        with self.assertRaisesRegex(ValueError, "même famille"):
            score(rows,key)

    def test_missing_invalid_ratings(self):
        for value in (None, True, 2.0, -1, 3):
            rows,key=pair()
            rows[0]["style"]=value
            with self.assertRaisesRegex(ValueError, "notes"):
                score(rows,key)

    def test_duplicate_rows_and_invalid_key(self):
        rows, key = pair()
        with self.assertRaisesRegex(ValueError, "Identifiant"):
            score(rows[:-1]+[rows[0]],key)
        with self.assertRaises(ValueError):
            score(rows,key[:-1]+[key[0]])

    def test_custom_criteria_and_profile_validation(self):
        rows,key=pair()
        for row in rows:
            row["accuracy"] = 2
        report = score(rows,key,2,criteria=["accuracy"],pass_mean=2)
        self.assertEqual(report["human_scores"]["base"]["means"], {"accuracy":2})
        for kwargs in ({"criteria":[]}, {"criteria":["id"]}, {"criteria":["x","x"]},
                       {"pass_mean":float("nan")}, {"min_scenarios":False}):
            with self.assertRaises(ValueError):
                score(rows,key,**kwargs)

    def test_diagnostics_not_ratings(self):
        self.assertTrue(diagnostics("")["empty"])
        self.assertEqual(diagnostics("a a")["repeated_word_fraction"],0.5)
        self.assertEqual(diagnostics("\ufffd")["replacement_chars"],1)

    def test_cli_is_read_only(self):
        rows,key=pair()
        with tempfile.TemporaryDirectory() as temp_dir:
            ratings, mapping=Path(temp_dir)/"ratings.jsonl", Path(temp_dir)/"key.json"
            ratings.write_text("\n".join(map(json.dumps,rows)),encoding="utf-8")
            mapping.write_text(json.dumps(key),encoding="utf-8")
            before = (ratings.read_bytes(), mapping.read_bytes())
            cmd = [sys.executable,str(ROOT/"human_review.py"),str(ratings),str(mapping),
                   "--min-scenarios","2","--baseline","base","--candidate","candidate"]
            result = subprocess.run(cmd, check=True, capture_output=True,text=True)
            self.assertTrue(json.loads(result.stdout)["review_gate"])
            self.assertEqual((ratings.read_bytes(), mapping.read_bytes()), before)


if __name__ == "__main__":
    unittest.main()
