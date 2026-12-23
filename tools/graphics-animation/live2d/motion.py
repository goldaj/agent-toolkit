"""Generalized existing editable-key to motion3 exporter (restricted Bezier)."""
from __future__ import annotations

import argparse
import json
import math
import re
import sys
from pathlib import Path


def reject_constant(token):
    raise ValueError(f"non-finite JSON constant: {token}")


def unique_pairs(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      parse_constant=reject_constant, object_pairs_hook=unique_pairs)


def render(document):
    return json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False) + "\n"


def _number(value: object, label: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{label} must be a finite number")
    return float(value)


def export_motion(source: dict) -> dict:
    """Convert explicit, restricted Bezier/linear keys to Cubism motion v3."""
    duration = _number(source["duration"], "duration")
    if duration <= 0:
        raise ValueError("duration must be positive")
    curves = []
    ids = set()
    segment_count = point_count = 0
    for curve in source["curves"]:
        parameter = curve["parameter"]
        if not isinstance(parameter, str) or not parameter or parameter in ids:
            raise ValueError("curve parameter IDs must be unique nonempty strings")
        ids.add(parameter)
        keys = curve["keys"]
        if len(keys) < 2:
            raise ValueError(f"{parameter} needs at least two keys")
        times = [_number(key["time"], "key time") for key in keys]
        values = [_number(key["value"], "key value") for key in keys]
        if times[0] != 0 or times[-1] != duration or any(a >= b for a, b in zip(times, times[1:])):
            raise ValueError(f"{parameter} keys must run strictly from zero to duration")
        segments = [times[0], values[0]]
        point_count += 1
        for index, (first, last) in enumerate(zip(keys, keys[1:])):
            t0, t1 = times[index:index + 2]
            v0, v1 = values[index:index + 2]
            interpolation = first.get("interpolation", "LINEAR")
            if interpolation == "LINEAR":
                segments.extend([0, t1, v1])
                point_count += 1
            elif interpolation == "BEZIER":
                out, incoming = first["out"], last["in"]
                if len(out) != 2 or len(incoming) != 2:
                    raise ValueError("Bezier handles must have two components")
                # Cubism's restricted Bezier mode expects control times at
                # one and two thirds of the interval, as in the editable source format.
                if not math.isclose(_number(out[0], "out time"), 1 / 3, abs_tol=1e-6) or not math.isclose(
                    _number(incoming[0], "in time"), 1 / 3, abs_tol=1e-6
                ):
                    raise ValueError("exports require restricted Bezier handles")
                span = t1 - t0
                segments.extend([
                    1, round(t0 + span / 3, 6), round(v0 + _number(out[1], "out value"), 6),
                    round(t1 - span / 3, 6), round(v1 + _number(incoming[1], "in value"), 6),
                    t1, v1,
                ])
                point_count += 3
            else:
                raise ValueError(f"Unsupported interpolation {interpolation!r}")
            segment_count += 1
        curves.append({"Target": "Parameter", "Id": parameter, "Segments": segments})
    if not curves:
        raise ValueError("a motion needs at least one curve")
    fps = _number(source["fps"], "fps")
    fade_in = _number(source["fade_in"], "fade_in")
    fade_out = _number(source["fade_out"], "fade_out")
    if fps <= 0 or min(fade_in, fade_out) < 0:
        raise ValueError("fps must be positive and fades nonnegative")
    return {
        "Version": 3,
        "Meta": {
            "Duration": duration, "Fps": fps,
            "FadeInTime": fade_in, "FadeOutTime": fade_out,
            "Loop": bool(source.get("loop", False)), "AreBeziersRestricted": True,
            "CurveCount": len(curves), "TotalSegmentCount": segment_count,
            "TotalPointCount": point_count, "UserDataCount": 0, "TotalUserDataSize": 0,
        },
        "Curves": curves,
    }



def export_file(source_file: Path, output_dir: Path, *, check: bool = False,
                overwrite: bool = False) -> list[Path]:
    """Preserve the source file-list contract; safe, explicit output replacement."""
    source = read_json(source_file)
    if not isinstance(source, list) or not source:
        raise ValueError("expected a nonempty motion list")
    planned = []
    seen = set()
    for motion in source:
        motion_id = motion["id"]
        if not isinstance(motion_id,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,127}",motion_id) or motion_id.endswith("."):
            raise ValueError("motion IDs must be simple filename stems")
        if motion_id.split(".")[0].upper() in {"CON","PRN","AUX","NUL",*(f"COM{i}" for i in range(1,10)),*(f"LPT{i}" for i in range(1,10))}:
            raise ValueError("motion id is a reserved filename")
        if motion_id.casefold() in seen:
            raise ValueError(f"duplicate output: {motion_id}")
        seen.add(motion_id.casefold())
        path = output_dir / f"{motion_id}.motion3.json"
        data = export_motion(motion)
        # Preflight JSON serializability before any output is written.
        render(data)
        planned.append((path,data))
    if check:
        for path,data in planned:
            if not path.is_file() or read_json(path)!=data:
                raise ValueError(f"Export differs from its editable source: {path.name}")
    else:
        for path,_ in planned:
            if path.is_symlink() or (path.exists() and (not overwrite or not path.is_file())):
                raise ValueError(f"Output already exists or is not a regular file: {path.name}")
        output_dir.mkdir(parents=True,exist_ok=True)
        for path,data in planned:
            with path.open("w" if overwrite else "x",encoding="utf-8") as handle:
                handle.write(render(data))
    return [p for p,_ in planned]


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source",type=Path)
    parser.add_argument("output_dir",type=Path)
    options=parser.add_mutually_exclusive_group()
    options.add_argument("--check",action="store_true",help="compare without writing")
    options.add_argument("--overwrite",action="store_true",help="replace existing regular output files")
    args=parser.parse_args(argv)
    try:
        paths=export_file(args.source,args.output_dir,check=args.check,overwrite=args.overwrite)
    except (ValueError,TypeError,KeyError,OSError,OverflowError) as exc:
        print(render({"status":"error","errors":[str(exc)]}),end="")
        return 1
    print(render({"status":"ok","files":[p.name for p in paths],"check_only":args.check}),end="")
    return 0


if __name__=="__main__":
    sys.exit(main())
