"""Offline paired exact-match scoring on locally supplied neutral evaluation data.

Adapted from goldaj/prompt-engineering-lab tools/evaluate.py.
No prompts, model calls, hidden reasoning, or experiment execution.
"""
import argparse
import json
from pathlib import Path
from collections import defaultdict


def _label(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonblank string")
    return value


def validate_manifest(cases, answers):
    if not isinstance(cases, dict) or not cases:
        raise ValueError("cases must be a nonempty case-ID mapping")
    if not isinstance(answers, dict):
        raise ValueError("answers must be a task-ID to exact answer mapping")
    variants_by_task = defaultdict(set)
    for case_id, case in cases.items():
        _label(case_id, "case ID")
        if not isinstance(case, dict) or not {"task_id", "variant"} <= set(case):
            raise ValueError("each case needs task_id and variant")
        task = _label(case["task_id"], "task ID")
        variant = _label(case["variant"], "variant")
        if " vs " in variant:
            raise ValueError("variant labels must not contain ' vs '")
        if variant in variants_by_task[task]:
            raise ValueError("duplicate task/variant")
        variants_by_task[task].add(variant)
        if task not in answers or not isinstance(answers[task], str):
            raise ValueError("missing or non-string reference answer")
    expected = next(iter(variants_by_task.values()))
    if any(variants != expected for variants in variants_by_task.values()):
        raise ValueError("all tasks must declare the same variants")
    if any(not isinstance(key, str) or not isinstance(value, str)
           for key, value in answers.items()):
        raise ValueError("answers must map strings to strings")


def _validate_row(row, cases):
    required = {"run_id", "model", "synthetic", "case_id", "output"}
    if not isinstance(row, dict) or not required <= set(row):
        raise ValueError("invalid row fields")
    for field in ("run_id", "model", "case_id"):
        _label(row[field], field)
    if row["case_id"] not in cases:
        raise ValueError("unknown case ID")

def evaluate(rows, cases, answers):
    validate_manifest(cases, answers)
    groups = defaultdict(dict)
    for row in rows:
        _validate_row(row, cases)
        case = cases[row["case_id"]]
        if type(row["synthetic"]) is not bool or not isinstance(row["output"], str):
            raise ValueError("Invalid row")
        group = (row["run_id"], row["model"], row["synthetic"])
        key = (case["task_id"], case["variant"])
        if key in groups[group]:
            raise ValueError("Duplicate case")
        groups[group][key] = row["output"].strip() == answers[case["task_id"]]
    variants = sorted({c["variant"] for c in cases.values()})
    tasks = sorted({c["task_id"] for c in cases.values()})
    results = []
    for group, scores in sorted(groups.items()):
        complete = [t for t in tasks if all((t,v) in scores for v in variants)]
        n = len(complete)
        accuracy = {v: sum(scores[t,v] for t in complete)/n if n else None for v in variants}
        pairs = {}
        for i,a in enumerate(variants):
            for b in variants[i+1:]:
                pairs[a+" vs "+b] = {"a_only":sum(scores[t,a] and not scores[t,b] for t in complete),"b_only":sum(scores[t,b] and not scores[t,a] for t in complete)}
        results.append(dict(run_id=group[0],model=group[1],synthetic=group[2],complete=n,missing=len(tasks)-n,accuracy=accuracy,spread=max(accuracy.values())-min(accuracy.values()) if n else None,discordance=sum(len({scores[t,v] for v in variants})>1 for t in complete)/n if n else None,all_correct=sum(all(scores[t,v] for v in variants) for t in complete)/n if n else None,pairs=pairs))
    return results

def _unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _reject_constant(_):
    raise ValueError("nonfinite JSON value")


def _decode(text):
    return json.loads(text, object_pairs_hook=_unique_pairs, parse_constant=_reject_constant)


def load_cases(path):
    raw = _decode(Path(path).read_text(encoding="utf-8"))
    if not isinstance(raw, list):
        raise ValueError("case manifest must be a list")
    result = {}
    for case in raw:
        if not isinstance(case, dict) or "id" not in case:
            raise ValueError("case must have an ID")
        case_id = _label(case["id"], "case ID")
        if case_id in result:
            raise ValueError("duplicate case ID")
        result[case_id] = case
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Local JSONL outputs")
    parser.add_argument("--cases", type=Path, required=True, help="Local case manifest JSON list")
    parser.add_argument("--answers", type=Path, required=True, help="Local exact answer JSON map")
    args = parser.parse_args()
    try:
        cases = load_cases(args.cases)
        answers = _decode(args.answers.read_text(encoding="utf-8"))
        with args.run.open(encoding="utf-8") as file:
            rows = [_decode(line) for line in file if line.strip()]
        report = evaluate(rows, cases, answers)
    except (ValueError, KeyError, TypeError, OSError, UnicodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
