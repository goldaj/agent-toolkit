"""Static local WebView module order, Node syntax and literal media references.

Extracted from Luciole de poche QA. Does not execute JavaScript or launch a browser.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import subprocess


def local(root, name):
    if not isinstance(name, str) or not name or Path(name).is_absolute():
        raise ValueError("Expected relative project path")
    path = (root / name).resolve()
    if not path.is_relative_to(root.resolve()):
        raise ValueError("Path leaves asset root")
    return path


def check(root, profile, runner=subprocess.run):
    if not isinstance(profile, dict):
        raise ValueError("Expected profile object")
    scripts = profile.get("scripts")
    if not isinstance(scripts, list) or not scripts or not all(isinstance(x, str) and x for x in scripts):
        raise ValueError("Expected nonempty script order list")
    if len(set(scripts)) != len(scripts):
        raise ValueError("Repeated script")
    root = root.resolve()
    html = local(root, profile.get("index", "index.html")).read_text(encoding="utf-8")
    errors, contents, positions = [], [], []
    for script in scripts:
        path = local(root, script)
        if not path.is_file():
            errors.append("Missing script: " + script)
        else:
            contents.append(path.read_text(encoding="utf-8"))
            result = runner(["node", "--check", str(path)], capture_output=True, timeout=30)
            if result.returncode:
                errors.append("Invalid JS syntax: " + script)
        index = html.find(script)
        if index < 0:
            errors.append("Script marker absent: " + script)
        positions.append(index)
    if all(pos >= 0 for pos in positions) and positions != sorted(positions):
        errors.append("Script load order differs")
    if type(profile.get("forbid_disabled_zoom", False)) is not bool:
        raise ValueError("Invalid accessibility flag")
    if profile.get("forbid_disabled_zoom", False) and "user-scalable=no" in html:
        errors.append("Accessibility zoom disabled")
    source = "\n".join(contents)
    dirs = profile.get("media_dirs", {})
    if not isinstance(dirs, dict) or any(ext not in ("svg", "ogg") for ext in dirs):
        raise ValueError("Supported literal reference suffixes: svg, ogg")
    for ext, bases in dirs.items():
        if not isinstance(bases, list) or not bases or not all(isinstance(base, str) and base for base in bases):
            raise ValueError("Expected nonempty media directory list")
        # Same narrow literal formats as the source QA.
        pattern = r'["\']([A-Za-z0-9_-]+\.svg)["\']' if ext == "svg" else r'["\']([A-Za-z0-9_./-]+\.ogg)["\']'
        for ref in sorted(set(re.findall(pattern, source))):
            candidates = [local(root, str(Path(base) / ref)) for base in bases]
            if not any(path.is_file() for path in candidates):
                errors.append("Missing literal " + ext + " reference: " + ref)
    return errors


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, required=True)
    p.add_argument("--profile", type=Path, required=True)
    args = p.parse_args()
    try:
        errors = check(args.root, json.loads(args.profile.read_text(encoding="utf-8")))
        print(json.dumps({"passed": not errors, "failures": errors}, ensure_ascii=False))
        return 1 if errors else 0
    except (OSError, ValueError, subprocess.SubprocessError) as exc:
        p.exit(2, "Invalid input or Node unavailable: " + str(exc) + "\n")


if __name__ == "__main__":
    raise SystemExit(main())
