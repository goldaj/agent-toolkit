"""Evaluation humaine appariée, hors ligne ; pas de génération ni de notation automatique."""
from collections import defaultdict
import hashlib
import json
from pathlib import Path
import statistics

CRITERIA=("pertinence","fluidite","coherence","style")
MIN_SCENARIOS=100
PASS_MEAN=1.5

def jsonl(path):
    with open(path,encoding="utf-8") as f:
        return [json.loads(line) for line in f if line.strip()]

def response_digest(row):
    """Lier texte et historique à une réponse avant la notation (pas une signature)."""
    if not isinstance(row, dict) or any(not isinstance(row.get(k),str) for k in ("id", "user", "answer")):
        raise ValueError("Réponse incomplète")
    fields = {k: row[k] for k in ("id", "user", "answer")}
    fields["history"] = row.get("history", [])
    return hashlib.sha256(json.dumps(fields, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()

def diagnostics(answer):
    words=answer.split()
    return dict(empty=not bool(answer.strip()), replacement_chars=answer.count("\ufffd"),
                repeated_word_fraction=1-len(set(words))/len(words) if words else None)

def score(rows, key, min_scenarios=MIN_SCENARIOS, *, criteria=CRITERIA, pass_mean=PASS_MEAN):
    """Refuser notes manquantes, hors échelle, ou plan non apparié."""
    criteria = _profile(criteria, min_scenarios, pass_mean)
    if not isinstance(rows, (list, tuple)):
        raise ValueError("Liste de réponses requise")
    if not isinstance(key, list) or not all(isinstance(item, dict) and
            all(isinstance(item.get(k), str) and item[k].strip()
                for k in ("id", "checkpoint", "scenario", "family", "digest")) for item in key):
        raise ValueError("Clé d’évaluation invalide")
    keymap={item["id"]:item for item in key}
    if len(keymap)!=len(key) or not key or len(rows)!=len(key):
        raise ValueError("Clé ou taille invalide")
    grouped=defaultdict(list)
    by_scenario=defaultdict(set)
    seen=set()
    scenario_prompts = {}
    for row in rows:
        digest = response_digest(row)
        ident=row["id"]
        if ident in seen or ident not in keymap: raise ValueError("Identifiant invalide")
        seen.add(ident)
        item=keymap[ident]
        if item["digest"] != digest:
            raise ValueError("Réponse ou prompt modifié depuis la génération")
        ratings=[row.get(c) for c in criteria]
        if any(type(x) is not int or not 0<=x<=2 for x in ratings):
            raise ValueError("Toutes les notes doivent être des entiers 0–2")
        model=item["checkpoint"]
        scenario=item["scenario"]
        prompt = (item["family"], row["user"], row.get("history", []))
        if scenario in scenario_prompts and scenario_prompts[scenario] != prompt:
            raise ValueError("Les candidats d’un même scénario doivent partager le même prompt et la même famille")
        scenario_prompts[scenario] = prompt
        if model in by_scenario[scenario]: raise ValueError("Candidat dupliqué")
        by_scenario[scenario].add(model)
        grouped[model].append(ratings)
    models=set(grouped)
    if len(models) < 2: raise ValueError("Deux candidats distincts requis pour la comparaison")
    if any(v!=models for v in by_scenario.values()): raise ValueError("Plan non apparié")
    summary={}
    for model,ratings in grouped.items():
        means={c:statistics.mean(row[i] for row in ratings) for i,c in enumerate(criteria)}
        summary[model]={"scenarios":len(ratings),"means":means,
            "threshold_met":len(ratings)>=min_scenarios and all(x>=pass_mean for x in means.values())}
    return {"minimum_scenarios":min_scenarios,"threshold_per_criterion":pass_mean,
            "human_scores":summary,"scenarios":len(by_scenario)}

def _profile(criteria, min_scenarios, pass_mean):
    if type(min_scenarios) is not int or min_scenarios <= 0:
        raise ValueError("Minimum entier positif requis")
    if type(pass_mean) not in (int, float) or not 0 <= pass_mean <= 2:
        raise ValueError("Seuil entre 0 et 2 requis")
    if not isinstance(criteria, (list, tuple)) or not criteria or any(
        not isinstance(c, str) or not c or not c.strip() or c in {"id", "user", "answer", "history", "diagnostics"}
        for c in criteria
    ) or len(set(criteria)) != len(criteria):
        raise ValueError("Critères distincts, non vides et hors champs réservés requis")
    return tuple(criteria)


def paired_report(rows,key,baseline,candidate,min_scenarios=MIN_SCENARIOS, *, criteria=CRITERIA, pass_mean=PASS_MEAN):
    criteria = _profile(criteria, min_scenarios, pass_mean)
    report=score(rows,key,min_scenarios=min_scenarios,criteria=criteria,pass_mean=pass_mean)
    models=report["human_scores"]
    if baseline==candidate or baseline not in models or candidate not in models:
        raise ValueError("Référence et candidat distincts et présents requis")
    delta={c:models[candidate]["means"][c]-models[baseline]["means"][c] for c in criteria}
    enough=report["scenarios"]>=min_scenarios
    return dict(report,baseline=baseline,candidate=candidate,delta=delta,
                review_gate=bool(enough and models[candidate]["threshold_met"] and
                                 all(v>=0 for v in delta.values()) and any(v>0 for v in delta.values())),
                caveat="Critère pédagogique provisoire : pas de preuve statistique ni de décision automatique.")


def score_files(ratings, key, *, min_scenarios=MIN_SCENARIOS, criteria=CRITERIA,
                pass_mean=PASS_MEAN, baseline=None, candidate=None):
    rows = jsonl(ratings)
    mapping = json.loads(Path(key).read_text(encoding="utf-8"))
    options = dict(min_scenarios=min_scenarios, criteria=criteria, pass_mean=pass_mean)
    if baseline is None and candidate is None:
        return score(rows, mapping, **options)
    return paired_report(rows, mapping, baseline, candidate, **options)


def main():
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ratings", type=Path, help="Fichier JSONL déjà noté")
    parser.add_argument("key", type=Path, help="Clé JSON d'appariement")
    parser.add_argument("--min-scenarios", type=int, default=MIN_SCENARIOS)
    parser.add_argument("--criteria", nargs="+", default=CRITERIA)
    parser.add_argument("--pass-mean", type=float, default=PASS_MEAN)
    parser.add_argument("--baseline")
    parser.add_argument("--candidate")
    args = parser.parse_args()
    if (args.baseline is None) != (args.candidate is None):
        parser.error("--baseline et --candidate doivent être fournis ensemble")
    try:
        report = score_files(args.ratings, args.key, min_scenarios=args.min_scenarios,
                             criteria=args.criteria, pass_mean=args.pass_mean,
                             baseline=args.baseline, candidate=args.candidate)
    except (ValueError, OSError, TypeError) as exc:
        parser.error(str(exc))
    print(json.dumps(report, ensure_ascii=False, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
