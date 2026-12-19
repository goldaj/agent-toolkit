"""Validate manifest structure only; never execute experiment commands."""
import argparse
import json
from pathlib import Path
from jsonschema import Draft202012Validator, FormatChecker

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    schema = json.loads((Path(__file__).resolve().parents[1] / "schemas/experiment-manifest.json").read_text(encoding="utf-8"))
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8"))
        errors = sorted(Draft202012Validator(schema, format_checker=FormatChecker()).iter_errors(manifest), key=lambda e: str(list(e.path)))
    except (OSError, ValueError) as exc:
        print(f"Invalid manifest: {exc}")
        return 1
    for error in errors:
        print(f"{list(error.path)}: {error.message}")
    if errors:
        return 1
    print("STRUCTURE_OK — not scientific validation")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
