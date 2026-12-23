"""Fast syntax gate, extracted from Game Prototypes; no imports of game code."""
from __future__ import annotations

import argparse
import ast
from pathlib import Path


def validate(root: Path, entrypoints: list[str]) -> list[str]:
    failures = []
    for entrypoint in entrypoints:
        path = root / entrypoint
        if not path.is_file():
            failures.append(f"Missing game entrypoint: {entrypoint}")
            continue
        try:
            ast.parse(path.read_text(encoding="utf-8-sig"), filename=entrypoint)
        except (OSError, SyntaxError, UnicodeError) as error:
            failures.append(f"{entrypoint}: {error}")
    return failures


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("entrypoints", nargs="+")
    args = parser.parse_args()
    errors = validate(args.root, args.entrypoints)
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"OK: {len(args.entrypoints)} entrypoints parse correctly")


if __name__ == "__main__":
    main()
