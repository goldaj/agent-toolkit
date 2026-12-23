"""Literal build.gradle / AndroidManifest.xml checks extracted from Luciole QA."""
import argparse
import json
from pathlib import Path


def check(gradle: str, manifest: str, profile: dict) -> list[str]:
    if not isinstance(profile, dict):
        raise ValueError("Profile must be an object")
    if not any(profile.get(f"{field}_{rule}") for field in ("gradle", "manifest")
               for rule in ("required", "forbidden", "minimum_counts")):
        raise ValueError("Specify at least one source check")
    failures = []
    for field, content in (("gradle", gradle), ("manifest", manifest)):
        for mode in ("required", "forbidden"):
            values = profile.get(field + "_" + mode, [])
            if not isinstance(values, list) or not all(isinstance(v, str) and v for v in values):
                raise ValueError("Expected nonempty fragments")
            for index, value in enumerate(values, 1):
                if (value in content) != (mode == "required"):
                    failures.append(f"{field} {mode} fragment {index} failed")
        counts = profile.get(field + "_minimum_counts", {})
        if not isinstance(counts, dict) or not all(isinstance(k, str) and k and
                                                   type(v) is int and v > 0 for k, v in counts.items()):
            raise ValueError("Invalid minimum counts")
        for index, (fragment, minimum) in enumerate(counts.items(), 1):
            if content.count(fragment) < minimum:
                failures.append(f"{field} count rule {index} failed")
    return failures


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--gradle", required=True, type=Path)
    p.add_argument("--manifest", required=True, type=Path)
    p.add_argument("--profile", required=True, type=Path)
    a = p.parse_args()
    try:
        failures = check(a.gradle.read_text(encoding="utf-8"), a.manifest.read_text(encoding="utf-8"),
                         json.loads(a.profile.read_text(encoding="utf-8")))
        print(json.dumps({"passed": not failures, "failures": failures}))
        return 1 if failures else 0
    except (OSError, ValueError) as exc:
        p.exit(2, "Invalid input: " + str(exc) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
