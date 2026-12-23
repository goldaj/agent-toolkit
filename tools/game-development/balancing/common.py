"""Small shared JSON input/output helpers for the extracted scripts."""
import json
from pathlib import Path


def reject_constant(token):
    raise ValueError(f"non-finite JSON constant: {token}")


def unique_pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8-sig"),
                      parse_constant=reject_constant, object_pairs_hook=unique_pairs)


def render(document):
    return json.dumps(document, indent=2, ensure_ascii=False, allow_nan=False)
