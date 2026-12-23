import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from evidence_metrics import InvalidStudy, latency_metrics, compare_tokens


class EvidenceMetrics(unittest.TestCase):
    def test_nearest_rank(self):
        result = latency_metrics([3_000_000, 1_000_000, 2_000_000], 10**9)
        self.assertEqual(result, {"count": 3, "p50_ms": 2, "p95_ms": 3,
                                  "p99_ms": 3, "max_ms": 3, "sparse_p99_tail": True})
        self.assertEqual(latency_metrics(list(range(1, 101)), 100)["p99_ms"], .000099)

    def test_tail_threshold(self):
        self.assertTrue(latency_metrics([0] * 999, 1000)["sparse_p99_tail"])
        self.assertFalse(latency_metrics([0] * 1000, 1000)["sparse_p99_tail"])

    def test_invalid_latency(self):
        for value in (True, -1, 1.2, 101):
            with self.assertRaises(InvalidStudy):
                latency_metrics([value], 100)
        for values in ([], "bad", [0] * 200001):
            with self.assertRaises(InvalidStudy):
                latency_metrics(values, 100)
        for duration in (0, True, 1.2, -1):
            with self.assertRaises(InvalidStudy):
                latency_metrics([0], duration)

    def test_exact_and_partial(self):
        reference = {"a": [2, 5, 6], "b": [9, 0]}
        self.assertEqual(compare_tokens({"a": [2, 5], "b": [9, 0]}, reference), (True, 4))
        self.assertEqual(compare_tokens({"a": [2]}, reference), (True, 1))
        self.assertEqual(compare_tokens({}, reference), (True, 0))

    def test_divergence_and_missing(self):
        self.assertEqual(compare_tokens({"a": [2, 9], "b": [6]}, {"a": [2, 5], "b": [6]}), (False, 1))
        self.assertEqual(compare_tokens({"a": [2]}, {"b": [2]}), (False, 0))
        self.assertEqual(compare_tokens({"a": [1, 2]}, {"a": [1]}), (False, 0))

    def test_invalid_token_inputs(self):
        for value in (True, -1, 1.2, 2**32):
            with self.assertRaises(InvalidStudy):
                compare_tokens({"x": [value]}, {"x": [1]})
        for ref in ({}, {"a": []}):
            with self.assertRaises(InvalidStudy):
                compare_tokens({}, ref)
        with self.assertRaises(InvalidStudy):
            compare_tokens({" ": [1]}, {"x": [1]})
        with self.assertRaises(InvalidStudy):
            compare_tokens({"x": [0] * 200001}, {"x": [1]})

    def test_cli(self):
        root = Path(__file__).resolve().parents[1]
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            main = [sys.executable, str(root / "evidence_metrics.py")]
            (tmp / "latency.json").write_text("[1000000,2000000]", encoding="utf-8")
            latency = subprocess.run(main + ["latency", str(tmp / "latency.json"), "--duration-ns", "2000000"],
                                     capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(latency.stdout)["p99_ms"], 2)
            (tmp / "candidate.json").write_text('{"a":[1,2]}', encoding="utf-8")
            (tmp / "reference.json").write_text('{"a":[1,2,3]}', encoding="utf-8")
            prefixes = subprocess.run(main + ["prefixes", str(tmp / "candidate.json"), str(tmp / "reference.json")],
                                      capture_output=True, text=True, check=True)
            self.assertEqual(json.loads(prefixes.stdout)["matched_token_count"], 2)
            self.assertNotEqual(subprocess.run(main + ["prefixes", str(tmp / "candidate.json"),
                                                     str(tmp / "candidate.json")], capture_output=True).returncode, 0)
            (tmp / "reference.json").write_text('{"a":[1],"a":[2]}', encoding="utf-8")
            self.assertNotEqual(subprocess.run(main + ["prefixes", str(tmp / "candidate.json"),
                                                     str(tmp / "reference.json")], capture_output=True).returncode, 0)


if __name__ == "__main__":
    unittest.main()
