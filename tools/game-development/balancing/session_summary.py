"""Generalized existing Chess Roguelite local encounter aggregation."""
from __future__ import annotations

import argparse
import math
import sys
from collections import defaultdict
from pathlib import Path
from common import read_json, render


def matches(value, allowed):
    return any(type(value) is type(candidate) and value==candidate for candidate in allowed)


def summarise_played_sessions(meta, profile):
    """Group observed results and compute the source Wilson 95% interval."""
    if not isinstance(meta,dict) or not isinstance(profile,dict):
        raise ValueError("history and profile must be JSON objects")
    history = meta.get(profile["history_key"], [])
    if not isinstance(history,list):
        raise ValueError("invalid balance history")
    dimensions=profile["group_fields"]
    if not isinstance(dimensions,dict) or not dimensions:
        raise ValueError("group_fields must be a nonempty mapping")
    reserved={"observed_encounters","victories","observed_win_rate","wilson95_low","wilson95_high","note"}
    for field,allowed in dimensions.items():
        if not isinstance(field,str) or not field or field in reserved:
            raise ValueError("invalid group field")
        if not isinstance(allowed,list) or not allowed or any(
                type(x) not in (int,str) or type(x) is not type(allowed[0]) for x in allowed):
            raise ValueError(f"{field}: allowed values must be nonempty and uniformly strings or integers")
    result_field=profile["result_field"]
    victory,defeat=profile["victory"],profile["defeat"]
    if not isinstance(result_field,str) or not result_field or result_field in dimensions:
        raise ValueError("result field must be distinct from grouping fields")
    if not isinstance(victory,str) or not isinstance(defeat,str) or victory==defeat:
        raise ValueError("victory and defeat must be distinct strings")
    groups=defaultdict(lambda:[0,0])
    for record in history:
        if not isinstance(record,dict):
            continue
        try:
            keys=tuple(record[field] for field in dimensions)
            result=record[result_field]
        except KeyError:
            continue
        if any(not matches(val,allowed) for val,allowed in zip(keys,dimensions.values())) or result not in (victory,defeat):
            continue
        row=groups[keys]
        row[0]+=1
        row[1]+=result==victory
    out=[]
    for keys,(runs,wins) in sorted(groups.items()):
        rate=wins/runs
        z=1.96
        norm=1+z*z/runs
        centre=(rate+z*z/(2*runs))/norm
        half=z*math.sqrt(rate*(1-rate)/runs+z*z/(4*runs*runs))/norm
        out.append({**dict(zip(dimensions,keys)),
                    "observed_encounters":runs,"victories":wins,
                    "observed_win_rate":round(rate,4),
                    "wilson95_low":round(max(0,centre-half),4),
                    "wilson95_high":round(min(1,centre+half),4),
                    "note":"One player's local encounters only; selection bias and abandonments not counted"})
    return out


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("history",type=Path,help="explicit local JSON; never discovered automatically")
    parser.add_argument("profile",type=Path)
    args=parser.parse_args(argv)
    try:
        print(render(summarise_played_sessions(read_json(args.history),read_json(args.profile))))
    except (ValueError,TypeError,KeyError,OSError) as exc:
        print(render({"status":"error","errors":[str(exc)]}))
        return 1
    return 0


if __name__=="__main__":
    sys.exit(main())
