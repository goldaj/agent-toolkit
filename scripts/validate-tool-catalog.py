"""Read-only validation of capability metadata; never execute referenced tools."""
import json
import re
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOMAINS = {
    "graphics-animation", "game-development", "writing", "ai",
    "scientific-research", "data-measurement", "mobile-qa", "web-qa",
}
STATUSES = {"available", "external", "planned"}
ID = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*")


def require(ok, message):
    if not ok:
        raise ValueError(message)


def safe_path(value, must_exist=True):
    require(isinstance(value, str) and value and not value.startswith("/")
            and "\\" not in value and ":" not in value, f"invalid local path: {value!r}")
    require(all(p not in ("", ".", "..") for p in value.split("/")),
            f"unsafe local path: {value}")
    path = (ROOT / value).resolve()
    require(path.is_relative_to(ROOT), f"path escapes toolkit: {value}")
    if must_exist:
        require(path.is_file(), f"missing file: {value}")
    return path


def validate(data):
    require(isinstance(data, dict) and data.get("schema_version") == 1, "unsupported schema")
    date.fromisoformat(data["as_of"])
    entries = data.get("capabilities")
    require(isinstance(entries, list) and entries, "missing capabilities")
    seen = set()
    for entry in entries:
        require(isinstance(entry, dict), "invalid entry")
        identifier = entry["id"]
        require(isinstance(identifier, str) and ID.fullmatch(identifier), "invalid id")
        require(identifier not in seen, f"duplicate id: {identifier}")
        seen.add(identifier)
        require(entry["domain"] in DOMAINS, f"unknown domain: {identifier}")
        status = entry["status"]
        require(status in STATUSES, f"unknown status: {identifier}")
        require(isinstance(entry["description"], str) and entry["description"].strip(),
                f"missing description: {identifier}")
        safe_path(entry["documentation"])
        if "skill" in entry:
            require(entry["skill"].startswith("skills/") and entry["skill"].endswith("/SKILL.md"),
                    f"invalid skill: {identifier}")
            safe_path(entry["skill"])
        paths = entry.get("entrypoints", [])
        require(isinstance(paths, list), f"invalid entrypoints: {identifier}")
        if status == "available":
            require(paths and len(paths) == len(set(paths)), f"missing or repeated entrypoints: {identifier}")
            for path in paths:
                require(path.startswith(("tools/", "skills/", "scripts/")),
                        f"entrypoint outside tool directories: {identifier}")
                safe_path(path)
            require("planned_path" not in entry and "source" not in entry,
                    f"incorrect state fields: {identifier}")
        else:
            require(not paths, f"non-available capability has entrypoints: {identifier}")
            if status == "external":
                source = entry["source"]
                require(re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", source["repository"]),
                        f"invalid repository: {identifier}")
                require(isinstance(source["branch"], str) and source["branch"].strip(),
                        f"missing branch: {identifier}")
                require(re.fullmatch(r"[0-9a-f]{40}", source["sha"]), f"invalid source SHA: {identifier}")
                require("planned_path" not in entry, f"external capability cannot have planned path: {identifier}")
            elif status == "planned":
                path = entry["planned_path"]
                require(path.startswith(f"tools/{entry['domain']}/"),
                        f"invalid planned target: {identifier}")
                safe_path(path, must_exist=False)
                require("source" not in entry, f"planned tool cannot declare external source: {identifier}")
    # Resolve documentation and metadata only. Never fetch the provider here.
    literary = [e for e in entries if e["domain"] == "writing" and e["status"] == "external"]
    require(len(literary) == 7, "unexpected literary capability set")
    provider = literary[0]["source"]
    require(provider["repository"] == "goldaj/novel-writing-toolkit" and
            all(e["source"] == provider for e in literary), "inconsistent literary provider")
    guide = safe_path("docs/providers/novel-writing-toolkit.md").read_text(encoding="utf-8")
    require("git checkout --detach " + provider["sha"] in guide.splitlines(),
            "literary provider guide and catalog differ")
    return len(entries)


if __name__ == "__main__":
    try:
        catalog = json.loads((ROOT / "catalog/capabilities.json").read_text(encoding="utf-8"))
        count = validate(catalog)
    except (ValueError, KeyError, TypeError, OSError) as exc:
        raise SystemExit(f"Catalog validation failed: {exc}") from exc
    print(f"Catalog validated: {count} capabilities (metadata only).")
