"""Check the toolkit catalogue, portable CLI tests and optional Lab compatibility."""

import argparse
import hashlib
import re
import subprocess
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
GRAPHICS = ["image-layer-extraction", "layered-psd-generation"]
MOTION = ["2d-physics-simulation", "animation-quality-testing"]
BENCH = "ai-production-benchmark"
PORTABLE = [*GRAPHICS, *MOTION, BENCH]
SNAPSHOT = {
    "physics.mjs": (MOTION[0], "676a9beb030eb8faa326934c55b69c60faaa2bd2ce7792c009b94bdcd1b05dd8"),
    "replay.mjs": (MOTION[0], "7cafb8c0342ca4c4dca86364149b75a3a1a0ed277cb19532c58ede0e66fb6cc1"),
    "garment-quality.mjs": (
        MOTION[1],
        "77159918ac8655d5c2f19fcdd652dea493065af585e65dc3d88a3f1884ef1488",
    ),
}


def require(condition, label):
    if not condition:
        raise SystemExit(f"FAIL: {label}")


def catalogue():
    readme = (ROOT / "README.md").read_text(encoding="utf-8")
    folders = [p for p in SKILLS.iterdir() if p.is_dir() and not p.name.startswith(".")]
    for folder in folders:
        path = folder / "SKILL.md"
        text = path.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n(.+)$", text, re.DOTALL)
        require(match, path)
        meta = yaml.safe_load(match.group(1))
        require(
            meta.get("name") == folder.name
            and re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", folder.name)
            and len(folder.name) <= 64,
            path,
        )
        description = meta.get("description")
        require(
            isinstance(description, str)
            and 0 < len(description.strip()) <= 1024
            and not re.search("[<>]", description),
            path,
        )
        require(
            f"](skills/{folder.name}/SKILL.md)" in readme, f"missing catalogue entry {folder.name}"
        )
        if folder.name in PORTABLE:
            require(set(meta) == {"name", "description"} and "TODO" not in text, path)
            interface = yaml.safe_load((folder / "agents/openai.yaml").read_text(encoding="utf-8"))[
                "interface"
            ]
            require(
                interface["display_name"].strip()
                and 25 <= len(interface["short_description"]) <= 64
                and f"${folder.name}" in interface["default_prompt"],
                f"interface {folder.name}",
            )
            for link in re.findall(r"\]\(([^ )]+)\)", text):
                if not link.startswith("https://"):
                    local = (folder / link.split("#")[0]).resolve()
                    require(local.is_relative_to(folder) and local.is_file(), f"{path}: {link}")
    print(f"Catalogue: {len(folders)} skills, {len(PORTABLE)} portable interfaces", flush=True)


def run(*args, cwd=ROOT):
    subprocess.run(list(args), cwd=cwd, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--lab", type=Path, help="optional trusted local Lab checkout with wardrobe dependencies"
    )
    parser.add_argument("--catalog-only", action="store_true", help="check the local skill metadata only")
    args = parser.parse_args()
    catalogue()
    if args.catalog_only:
        return
    for filename, (skill, expected) in SNAPSHOT.items():
        path = SKILLS / skill / "scripts" / filename
        require(
            hashlib.sha256(path.read_bytes()).hexdigest() == expected, f"kernel changed: {path}"
        )
        if args.lab:
            require(
                path.read_bytes() == (args.lab / "src" / filename).read_bytes(),
                f"Lab drift: {filename}",
            )
    for skill in GRAPHICS + MOTION:
        folder = SKILLS / skill
        files = sorted((folder / "tests").glob("*.test.mjs"))
        require(files, f"tests for {skill}")
        run("node", "--test", *files, cwd=folder)
    run(sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests", cwd=SKILLS / BENCH)
    run("node", "--test", ROOT / "tests/portable-media.test.mjs")
    if args.lab:
        lab = args.lab.resolve()
        run(
            "node",
            SKILLS / GRAPHICS[1] / "tests/compare-lab.mjs",
            lab / "tools/wardrobe/layers.mjs",
        )
        run("node", ROOT / "tests/compare-motion-lab.mjs", lab)
        run(sys.executable, "-B", ROOT / "tests/psd-reader.py")
        for manifest in sorted((lab / "research/studies").glob("*/manifest.json")):
            run(sys.executable, ROOT / "scripts/validate-experiment.py", manifest)
    print("Portable skill checks passed.")


if __name__ == "__main__":
    main()
