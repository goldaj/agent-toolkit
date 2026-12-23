"""Read-only structural audit of a Cubism model3 package."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path, PurePosixPath

from motion import read_json, render


def obj(value, where):
    if not isinstance(value, dict):
        raise ValueError(f"{where}: expected an object")
    return value


def seq(value, where):
    if not isinstance(value, list):
        raise ValueError(f"{where}: expected an array")
    return value


def name(value, where):
    if not isinstance(value,str) or not value.strip():
        raise ValueError(f"{where}: expected a nonempty string")
    return value


def audit_package(model_file, profile=None):
    """No SDK, network, extraction, writes or asset rendering."""
    root = Path(model_file).absolute().parent.resolve()
    model_file = Path(model_file).absolute()
    profile = obj({} if profile is None else profile, "profile")
    errors, warnings = [], []
    checked, refs = set(), set()
    groups, cdi_ids = {}, set()
    textures, expressions = 0, 0

    def flag(key):
        value = profile.get(key, False)
        if type(value) is not bool:
            raise ValueError(f"{key}: expected boolean")
        return value

    require_physics, require_expressions, require_cdi = (
        flag(k) for k in ("require_physics","require_expressions","require_display_info"))
    required_groups = obj(profile.get("required_groups", {}), "required_groups")
    expected_groups = {name(k,"group name"): {name(x,"parameter id") for x in seq(v,"group ids")}
                       for k,v in required_groups.items()}
    needed_ids = {name(x,"cdi id") for x in seq(profile.get("required_cdi_parameters", []),
                                                "required_cdi_parameters")}

    expected_names = obj(profile.get("expected_names",{}),"expected_names")
    for key,value in expected_names.items():
        if key not in ("Moc","Physics","DisplayInfo"):
            raise ValueError(f"unknown expected_names field: {key}")
        if not isinstance(value,str) or not value.strip() or any(c in value for c in "/\\:"):
            raise ValueError(f"expected_names.{key}: expected a basename")
    fallback = profile.get("fallback_display_info")
    if fallback is not None and (not isinstance(fallback,str) or not fallback.strip()
                                  or any(c in fallback for c in "/\\:")):
        raise ValueError("fallback_display_info: expected a basename")

    def ref(value, label, *, suffix=None, track=True):
        if not isinstance(value, str) or not value.strip() or "\\" in value or ":" in value:
            errors.append(f"{label}: expected a relative POSIX file path")
            return None
        rel = PurePosixPath(value)
        if rel.is_absolute() or any(part in ("", ".", "..") for part in value.split("/")):
            errors.append(f"{label}: invalid relative reference {value!r}")
            return None
        try:
            path = root.joinpath(*rel.parts).resolve()
            if not path.is_relative_to(root):
                errors.append(f"{label}: reference outside package")
                return None
            if track:
                refs.add(path.relative_to(root).as_posix())
            checked.add(path.relative_to(root).as_posix())
            if not path.is_file() or path.stat().st_size == 0:
                errors.append(f"{label}: missing or empty file {value!r}")
                return None
            with path.open("rb") as handle:
                if handle.read(64).startswith(b"version https://git-lfs.github.com/spec/v1"):
                    errors.append(f"{label}: unresolved Git LFS pointer {value!r}")
                    return None
            if label in expected_names and path.name != expected_names[label]:
                errors.append(f"{label}: expected {expected_names[label]}, got {path.name}")
            if suffix and not path.name.casefold().endswith(suffix):
                errors.append(f"{label}: expected {suffix} file")
            return path
        except (OSError, RuntimeError, ValueError) as exc:
            errors.append(f"{label}: inaccessible reference: {exc}")
            return None

    def document(path, label):
        if path is None:
            return {}
        try:
            return obj(read_json(path), label)
        except (ValueError, KeyError, TypeError, OSError) as exc:
            errors.append(f"{label}: invalid JSON object: {exc}")
            return {}

    def array(value, label):
        if not isinstance(value, list):
            errors.append(f"{label}: expected an array")
            return []
        return value

    def mapping(value, label):
        if not isinstance(value, dict):
            errors.append(f"{label}: expected an object")
            return {}
        return value

    def report():
        return {"status": "ok" if not errors else "error", "errors": errors, "warnings": warnings,
                "checked_files": len(checked), "textures": textures, "expressions": expressions,
                "groups": groups, "cdi_parameter_ids": len(cdi_ids),
                "referenced_files": sorted(refs)}

    model_ref = ref(model_file.name, "model3", suffix=".model3.json", track=False)
    if model_ref is None:
        return report()
    model = document(model_ref, "model3")
    if type(model.get("Version")) is not int or model["Version"] != 3:
        errors.append("model3: Version must be 3")
    files = mapping(model.get("FileReferences"), "FileReferences")
    ref(files.get("Moc"), "Moc", suffix=".moc3")
    seen_textures = set()
    items = array(files.get("Textures"), "Textures")
    if not items:
        errors.append("Textures: at least one texture required")
    for item in items:
        path = ref(item, "Texture", suffix=".png")
        if path is not None:
            key = path.relative_to(root).as_posix().casefold()
            if key in seen_textures:
                errors.append(f"Texture: duplicate reference {path.name}")
            seen_textures.add(key)
            textures += 1
    for key, suffix in (("Physics",".physics3.json"),("DisplayInfo",".cdi3.json")):
        if key == "DisplayInfo" and key not in files and fallback and (root/fallback).exists():
            files = dict(files, DisplayInfo=fallback)
        if key not in files:
            if key == "Physics" and require_physics:
                errors.append("Physics: required by profile")
            if key == "DisplayInfo":
                if require_cdi or needed_ids:
                    errors.append("DisplayInfo: required by profile")
                else:
                    warnings.append("DisplayInfo: not declared")
            continue
        path = ref(files[key], key, suffix=suffix)
        data = document(path,key)
        if path is not None and key == "Physics" and (
                type(data.get("Version")) is not int or data["Version"] != 3):
            errors.append("Physics: Version must be 3")
        if path is not None and key == "DisplayInfo":
            for entry in array(data.get("Parameters"),"DisplayInfo.Parameters"):
                if not isinstance(entry,dict) or not isinstance(entry.get("Id"),str) or not entry["Id"].strip():
                    errors.append("DisplayInfo: invalid parameter ID")
                elif entry["Id"] in cdi_ids:
                    errors.append(f"DisplayInfo: duplicate parameter {entry['Id']}")
                else:
                    cdi_ids.add(entry["Id"])
    for ident in sorted(needed_ids-cdi_ids):
        errors.append(f"DisplayInfo: missing required parameter {ident}")
    entries = array(files.get("Expressions", []), "Expressions")
    if require_expressions and not entries:
        errors.append("Expressions: required by profile")
    expression_names = set()
    for entry in entries:
        entry = mapping(entry,"Expression")
        label = entry.get("Name")
        if not isinstance(label,str) or not label.strip() or label in expression_names:
            errors.append(f"Expression: invalid or duplicate name {label!r}")
        else:
            expression_names.add(label)
        path = ref(entry.get("File"), "Expression.File", suffix=".exp3.json")
        if path is not None:
            expressions += 1
            data = document(path, "Expression")
            if data and data.get("Type") != "Live2D Expression":
                warnings.append(f"Expression {label!r}: Type not standard")
    for entry in array(model.get("Groups", []), "Groups"):
        entry = mapping(entry, "Group")
        if entry.get("Target") != "Parameter":
            continue
        label = entry.get("Name")
        ids = entry.get("Ids")
        if not isinstance(label,str) or not label.strip() or not isinstance(ids,list) or not all(
                isinstance(x,str) and x.strip() for x in ids):
            errors.append("Group: invalid name or Ids")
        elif label in groups:
            errors.append(f"Group: duplicate {label}")
        elif len(set(ids)) != len(ids):
            errors.append(f"Group: duplicate IDs in {label}")
        else:
            groups[label] = ids
    for label, required in expected_groups.items():
        if label not in groups or not required.issubset(groups[label]):
            errors.append(f"Group {label}: required IDs missing")
    return report()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path, help="explicit .model3.json file")
    parser.add_argument("--profile", type=Path, help="optional JSON requirements")
    args = parser.parse_args(argv)
    try:
        report = audit_package(args.model, read_json(args.profile) if args.profile else None)
    except (ValueError, KeyError, TypeError, OSError, RuntimeError) as exc:
        report = {"status":"error","errors":[str(exc)]}
    print(render(report), end="")
    return 0 if report["status"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
