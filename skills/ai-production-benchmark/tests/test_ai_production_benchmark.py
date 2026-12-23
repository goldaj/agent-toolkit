"""Portable regression and failure cases with synthetic, account-free inputs."""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "benchmark.py"
SPEC = importlib.util.spec_from_file_location("production_benchmark", SCRIPT)
bench = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bench)


def example(name="run"):
    return json.loads((ROOT / "examples" / f"{name}.json").read_text(encoding="utf-8"))


def cli(*args):
    return subprocess.run(
        [sys.executable, "-B", SCRIPT, *args], text=True, capture_output=True, check=False
    )


class TestMeasurement(unittest.TestCase):
    def test_reference_totals(self):
        # Published aggregate deltas, no account readings. Lab 06-MESURES-FABRICATION.md
        for elapsed, cached, uncached, output, total, excluded, pct in (
            (1019, 13940935, 142217, 21273, 14104425, 163490, 98.99),
            (1191, 14920227, 238675, 24720, 15183622, 263395, 98.43),
        ):
            with self.subTest(total=total):
                case = example("baseline")
                stop = bench.instant(case["start"], "at").timestamp() + elapsed
                at = bench.datetime.fromtimestamp(stop, bench.UTC).isoformat()
                case["end"].update(
                    at=at,
                    sampled_at=at,
                    input=cached + uncached,
                    cached=cached,
                    output=output,
                    total=total,
                )
                del case["tariff"], case["extra_cost"]
                report = bench.measure(case)
                self.assertEqual(report["elapsed_seconds"], elapsed)
                self.assertEqual(report["tokens"]["excluding_cache"], excluded)
                self.assertEqual(report["tokens"]["total"], total)
                self.assertEqual(round(report["tokens"]["cache_percent"], 2), pct)
                self.assertFalse(report["problems"])
                self.assertIsNone(report["estimated_cost"])

    def test_nonzero_counters_offsets_and_extra_costs(self):
        candidate = example()
        candidate["end"]["at"] = "2026-01-03T11:02:00+01:00"
        run = bench.measure(candidate)
        self.assertEqual(run["active_seconds"], 110)
        self.assertEqual(run["sample_offsets_seconds"], [-2, 0])
        self.assertEqual(run["quota_offsets_seconds"], [0, 9])
        self.assertEqual(run["quota_points"], 1)
        self.assertEqual(run["tokens"]["cache_percent"], 80)
        self.assertEqual(run["estimated_cost"]["tokens"], "0.013")
        self.assertEqual(run["estimated_cost"]["including_extras"], "0.263")

    def test_zero_input_and_unknown_extras(self):
        case = example("baseline")
        case["end"].update(input=0, cached=0, total=2000)
        del case["extra_cost"], case["pause_seconds"]
        run = bench.measure(case)
        self.assertIsNone(run["tokens"]["cache_percent"])
        self.assertIsNone(run["estimated_cost"]["including_extras"])
        self.assertIsNone(run["active_seconds"])
        self.assertEqual(run["tokens"]["excluding_cache"], 2000)
        self.assertIn("extra_cost_unknown", run["notes"])

    def test_counter_failures(self):
        for changes, reason in (
            ({"cached": None}, "missing_cached"),
            ({"cached": 10}, "reset_cached"),
            ({"cached": 10101}, "cache_exceeds_input"),
            ({"total": 12345}, "inconsistent_total"),
            ({"meter_id": "other"}, "different_meters"),
        ):
            with self.subTest(changes=changes):
                case = example()
                case["end"].update(changes)
                run = bench.measure(case)
                self.assertIn(reason, run["problems"])
                self.assertIsNone(run["tokens"]["excluding_cache"])
                self.assertIsNone(run["estimated_cost"]["tokens"])
                self.assertEqual(run["elapsed_seconds"], 120)

    def test_quota_reset_is_independent_of_token_meter(self):
        for change in (
            {"period": "week-B"},
            {"used_percent": 1},
            {"sampled_at": "2026-01-01T10:00:00Z"},
        ):
            with self.subTest(change=change):
                case = example()
                case["end"]["quota"].update(change)
                report = bench.measure(case)
                self.assertIsNone(report["quota_points"])
                self.assertEqual(report["tokens"]["total"], 11000)

    def test_malformed_data(self):
        for path, key, value in (
            ("end", "at", "2026-01-02T10:05:00Z"),
            ("end", "at", "2026-01-03T10:05:00"),
            ("end", "input", True),
            ("start", "cached", -1),
            ("end", "sampled_at", "2026-01-01T00:00:00Z"),
            ("tariff", "input", "-2"),
            ("tariff", "output", "NaN"),
            ("tariff", "unit", "1000"),
            ("tariff", "currency", "€"),
            (None, "pause_seconds", 121),
            (None, "accepted", 1),
        ):
            with self.subTest(path=path, key=key, value=value):
                case = example()
                (case[path] if path else case)[key] = value
                with self.assertRaises(ValueError):
                    bench.measure(case)

    def test_disjoint_intervals_and_touching_boundaries(self):
        for first, last in (
            ("09:55", "09:57"),
            ("09:58", "10:00"),
            ("10:02", "10:04"),
            ("10:05", "10:07"),
        ):
            with self.subTest(first=first, last=last):
                case = example()
                for key, stamp in (("start", first), ("end", last)):
                    case[key]["sampled_at"] = f"2026-01-03T{stamp}:00Z"
                result = bench.measure(case)
                self.assertIn("samples_outside_window", result["problems"])
                self.assertIsNone(result["tokens"]["total"])
                self.assertIsNone(result["estimated_cost"]["including_extras"])
                self.assertEqual(result["elapsed_seconds"], 120)
                self.assertEqual(result["quota_points"], 1)
                diff = bench.compare(result, bench.measure(example("baseline")))["difference"]
                self.assertIsNone(diff["estimated_cost"]["tokens"])
                self.assertEqual(diff["elapsed_seconds"], -60)

    def test_disjoint_quota_alone(self):
        case = example()
        for key, stamp in (("start", "10:05"), ("end", "10:07")):
            case[key]["quota"]["sampled_at"] = f"2026-01-03T{stamp}:00Z"
        report = bench.measure(case)
        self.assertIn("quota_outside_window", report["notes"])
        self.assertIsNone(report["quota_points"])
        self.assertEqual(report["tokens"]["total"], 11000)

    def test_one_known_bound_outside(self):
        case = example()
        del case["end"]["sampled_at"]
        case["start"]["sampled_at"] = "2026-01-03T10:02:00Z"
        with tempfile.TemporaryDirectory() as folder:
            filename = Path(folder) / "trial.json"
            filename.write_text(json.dumps(case), encoding="utf-8")
            output = cli(filename)
            self.assertEqual(output.returncode, 3)
            self.assertIn("samples_outside_window", json.loads(output.stdout)["run"]["problems"])

    def test_comparison(self):
        result = cli(ROOT / "examples/run.json", "--baseline", ROOT / "examples/baseline.json")
        self.assertEqual(result.returncode, 0, result.stderr)
        report = json.loads(result.stdout)
        self.assertEqual(len(report["run"]["sha256"]), 64)
        diff = report["comparison"]["difference"]
        self.assertEqual(diff["elapsed_seconds"], -60)
        self.assertEqual(diff["tokens"]["excluding_cache"], -5000)
        self.assertEqual(diff["estimated_cost"]["including_extras"], "-0.014")

    def test_no_mixed_currencies(self):
        case = example()
        case["tariff"]["currency"] = "USD"
        comparison = bench.compare(bench.measure(case), bench.measure(example("baseline")))
        self.assertIsNone(comparison["difference"]["estimated_cost"])
        self.assertEqual(comparison["difference"]["active_seconds"], -70)

    def test_mismatched_trials(self):
        ref = bench.measure(example("baseline"))
        for key in (*bench.MATCH, "run_id", "accepted"):
            with self.subTest(key=key):
                case = example()
                case[key] = {"accepted": False, "run_id": ref["run_id"]}.get(key, "different")
                comparison = bench.compare(bench.measure(case), ref)
                self.assertTrue(comparison["blocked"])
                self.assertIsNone(comparison["difference"])

    def test_cli_partial_and_invalid(self):
        with tempfile.TemporaryDirectory() as folder:
            filename = Path(folder) / "trial.json"
            case = example()
            del case["end"]["total"]
            filename.write_text(json.dumps(case), encoding="utf-8")
            partial = cli(filename)
            self.assertEqual(partial.returncode, 3)
            self.assertIn("missing_total", json.loads(partial.stdout)["run"]["problems"])
            filename.write_text('{"key":1,"key":2}', encoding="utf-8")
            malformed = cli(filename)
            self.assertEqual(malformed.returncode, 2)
            self.assertFalse(malformed.stdout)
            self.assertNotIn("Traceback", malformed.stderr)


if __name__ == "__main__":
    unittest.main()
