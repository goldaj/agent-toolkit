"""Read-only inventory of user-selected local asset directories.

Outputs candidates only; never deletes, moves or rewrites assets. Equal bytes
or names do not prove redundancy or absence of references. Review manually.
"""
from __future__ import annotations

import argparse
from collections import defaultdict
import hashlib
from pathlib import Path
import os

EXTS = {".cmo3", ".moc3", ".kra", ".psd", ".png", ".webp", ".jpg",
        ".jpeg", ".json", ".svg", ".clip", ".aseprite"}
SKIP = {".git", ".venv", "__pycache__", "node_modules"}
MAX_HASH_BYTES = 250_000_000


def audit(root: Path, sources, *, extensions=EXTS, max_hash_bytes=MAX_HASH_BYTES):
    """Scan only named, non-overlapping asset trees below local root."""
    root = Path(root).resolve()
    if not root.is_dir():
        raise ValueError("root must be an existing directory")
    if type(max_hash_bytes) is not int or max_hash_bytes <= 0:
        raise ValueError("max_hash_bytes must be a positive integer")
    extensions = {s.lower() for s in extensions}
    if not extensions or any(not s.startswith(".") or len(s)<2 or "/" in s or "\\" in s for s in extensions):
        raise ValueError("extensions must be file suffixes such as .png")
    selected = []
    for item in sources:
        rel = Path(item)
        if rel.is_absolute() or not rel.parts or ".." in rel.parts or any(p in SKIP for p in rel.parts):
            raise ValueError("source must be an explicit relative asset directory under root")
        path = root / rel
        if any((root / Path(*rel.parts[:n])).is_symlink() for n in range(1,len(rel.parts)+1)) or not path.is_dir():
            raise ValueError("source must be an existing non-symlink asset directory")
        if any(path.is_relative_to(other) or other.is_relative_to(path) for other in selected):
            raise ValueError("source directories must not overlap")
        selected.append(path)
    if not selected:
        raise ValueError("At least one asset source required")
    entries = []
    for source in selected:
        for folder, dirs, files in os.walk(source, followlinks=False):
            folder = Path(folder)
            dirs[:] = [name for name in dirs if name not in SKIP and not (folder/name).is_symlink()]
            for name in files:
                path = folder / name
                if (not path.is_file() or path.is_symlink()
                        or path.suffix.lower() not in extensions):
                    continue
                try:
                    size = path.stat().st_size
                    if size > max_hash_bytes:
                        digest = "too-large-to-hash"
                    else:
                        h = hashlib.sha256()
                        with path.open("rb") as handle:
                            for block in iter(lambda: handle.read(1024 * 1024), b""):
                                h.update(block)
                        digest = h.hexdigest()
                except OSError:
                    continue
                entries.append((path.relative_to(root).as_posix(), size, digest))
    buckets = defaultdict(list)
    for path, size, digest in entries:
        if digest != "too-large-to-hash":
            buckets[(size, digest)].append(path)
    exact = [sorted(paths) for paths in buckets.values() if len(paths) > 1]
    exact.sort(key=lambda xs: (-len(xs), xs[0]))
    stems = defaultdict(list)
    for path, _, _ in entries:
        stems[Path(path).stem.casefold()].append(path)
    related = [sorted(x) for x in stems.values() if len(x) > 1]
    related.sort(key=lambda xs: (-len(xs), xs[0]))
    return {"files": len(entries), "exact": exact, "similar_names": related}


def markdown(report):
    lines = ["# Audit lecture seule des assets", "",
             f"Fichiers inspectés : **{report['files']}**.", "",
             "## Fichiers strictement identiques (SHA-256 + taille)", ""]
    if not report["exact"]:
        lines.append("Aucun doublon binaire détecté.")
    for group in report["exact"]:
        lines.append("- " + " ; ".join(f"`{p}`" for p in group))
    lines += ["", "## Noms communs (variantes ou exports possibles)", ""]
    if not report["similar_names"]:
        lines.append("Aucun nom commun.")
    for group in report["similar_names"][:100]:
        lines.append("- " + " ; ".join(f"`{p}`" for p in group))
    lines += ["", "**Décision :** conserver tous les fichiers avant revue manuelle "
              "des sources et références. Aucune suppression automatique autorisée.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, required=True)
    parser.add_argument("--source", action="append", required=True, help="explicit relative asset directory (repeatable)")
    parser.add_argument("--ext", action="append", help="file suffix, repeatable; default historical asset extensions")
    parser.add_argument("--max-hash-bytes", type=int, default=MAX_HASH_BYTES)
    args = parser.parse_args()
    try:
        print(markdown(audit(args.root,args.source,extensions=args.ext or EXTS,max_hash_bytes=args.max_hash_bytes)))
    except (ValueError,OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
