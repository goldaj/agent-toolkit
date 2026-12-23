"""Audit hors ligne et partitionnement par familles d’un petit corpus JSONL."""
from pathlib import Path
import json
import hashlib
import unicodedata

# Politique pédagogique conservatrice; une déclaration ne prouve pas les droits.
ALLOWED_LICENSES = frozenset({"CC0-1.0", "CC-BY-4.0", "PDM-1.0"})
REQUIRED_FIELDS = ("id", "text", "license", "source", "family")

def validate_record(d, allowed_licenses=ALLOWED_LICENSES):
    if not isinstance(d, dict) or not all(isinstance(d.get(k), str) and d[k].strip()
                                           for k in REQUIRED_FIELDS):
        raise ValueError("Métadonnées manquantes")
    if d["license"] not in allowed_licenses:
        raise ValueError(f"Licence non autorisée par la politique : {d['license']}")
    return d

def summary(groups):
    from collections import Counter
    return {part: {"documents": len(ds), "families": len({d["family"] for d in ds}),
                   "licenses": dict(Counter(d["license"] for d in ds))}
            for part, ds in zip(("train", "validation", "test"), groups)}

def normalized(text: str) -> str:
    return " ".join(unicodedata.normalize("NFKC", text).casefold().split())

def shingles(text: str, ngram_size: int = 5) -> set:
    if type(ngram_size) is not int or ngram_size <= 0:
        raise ValueError("Taille de n-gramme positive requise")
    words = normalized(text).split()
    return {tuple(words[i:i+ngram_size]) for i in range(len(words)-ngram_size+1)}

def check_overlap(groups, threshold=0.8, *, ngram_size=5):
    """Contrôle exact de Jaccard pour petits corpus, coût quadratique."""
    if not 0 < threshold <= 1:
        raise ValueError("Seuil invalide")
    if type(ngram_size) is not int or ngram_size <= 0:
        raise ValueError("Taille de n-gramme positive requise")
    prepared = [[(d["id"], shingles(d["text"], ngram_size)) for d in group] for group in groups]
    for i, group in enumerate(prepared):
        for other in prepared[i+1:]:
            for a, x in group:
                for b, y in other:
                    if x and y and len(x & y) / len(x | y) >= threshold:
                        raise ValueError(f"Documents proches entre partitions : {a}, {b}")

def load(path: str | Path, *, allowed_licenses=ALLOWED_LICENSES) -> list[dict[str, str]]:
    docs, seen, ids = [], {}, set()
    with open(path, encoding="utf-8") as f:
        for line in f:
            d = validate_record(json.loads(line), allowed_licenses)
            if d["id"] in ids:
                raise ValueError("Identifiant de document dupliqué")
            ids.add(d["id"])
            digest = hashlib.sha256(normalized(d["text"]).encode()).hexdigest()
            if digest in seen and seen[digest] != d["family"]:
                raise ValueError("Même document dans plusieurs familles : corriger la provenance")
            if digest not in seen:
                docs.append(d)
                seen[digest] = d["family"]
    return docs

def family_rank(family, seed):
    return hashlib.sha256(f"{seed}:{family}".encode()).hexdigest()


def split(docs: list[dict[str, str]], seed: int = 7) -> tuple[list[dict[str, str]], list[dict[str, str]], list[dict[str, str]]]:
    families = sorted({d["family"] for d in docs})
    if len(families) < 3:
        raise ValueError("Au moins trois familles")
    families.sort(key=lambda family: (family_rank(family, seed), family))
    n = max(1, len(families)//10)
    val, test = set(families[:n]), set(families[n:2*n])
    return ([d for d in docs if d["family"] not in val|test],
            [d for d in docs if d["family"] in val],
            [d for d in docs if d["family"] in test])


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("corpus", type=Path)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--threshold", type=float, default=0.8)
    parser.add_argument("--ngram-size", type=int, default=5)
    parser.add_argument("--allowed-licenses", nargs="+", default=sorted(ALLOWED_LICENSES))
    args = parser.parse_args()
    try:
        docs = load(args.corpus, allowed_licenses=set(args.allowed_licenses))
        groups = split(docs, seed=args.seed)
        check_overlap(groups, args.threshold, ngram_size=args.ngram_size)
    except (ValueError, OSError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(summary(groups), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
