"""Portable versions of the existing deck-curve audit and card budget checks."""
from __future__ import annotations

import argparse
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path
from common import read_json, render


def mapping(value, label):
    if not isinstance(value, dict):
        raise ValueError(f"{label}: expected an object")
    return value


def sequence(value, label):
    if not isinstance(value, list):
        raise ValueError(f"{label}: expected an array")
    return value


def text(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: expected a nonempty string")
    return value


def number(value, label):
    if type(value) not in (int, float) or not math.isfinite(value):
        raise ValueError(f"{label}: expected a finite number")
    return value


def card_cost(card):
    value = card["cost"]
    if type(value) is not int or value < 0:
        raise ValueError("card cost must be an explicit nonnegative integer")
    return value


def card_value(card, profile):
    """Weighted stats + existing modifier value + optional energy-cost penalty."""
    weights = mapping(profile["stat_weights"], "stat_weights")
    offsets = mapping(profile.get("stat_offsets", {}), "stat_offsets")
    if set(offsets) - set(weights):
        raise ValueError("offset has no associated stat weight")
    value = sum((number(card[field], field) + number(offsets.get(field, 0), "offset"))
                * number(weight, "stat weight") for field, weight in weights.items())
    modifier_field = text(profile["modifier_field"], "modifier_field")
    modifier_weights = mapping(profile["modifier_weights"], "modifier_weights")
    unknown = number(profile["unknown_modifier_weight"], "unknown_modifier_weight")
    for modifier in sequence(card.get(modifier_field, []), modifier_field):
        text(modifier, "modifier")
    mods = sequence(card.get(modifier_field, []), modifier_field)
    value += sum(number(modifier_weights.get(mod, unknown), "modifier weight") for mod in mods)
    value -= card_cost(card) * number(profile.get("cost_penalty", 0), "cost_penalty")
    return number(value, "computed value")


def card_rows(cards, profile):
    rows = {}
    for card in sequence(cards, "cards"):
        card = mapping(card, "card")
        ident = text(card["id"], "id")
        if ident in rows:
            raise ValueError(f"duplicate card id: {ident}")
        rows[ident] = {
            "id": ident, "name": text(card.get("name", ident), "name"),
            "cost": card_cost(card), "rarity": text(card.get("rarity", "common"), "rarity"),
            "role": card.get("role"), "value": card_value(card, profile)
        }
    if not rows:
        raise ValueError("no cards")
    return rows


def audit_decks(cards, pools, profile):
    """Moonrail's mean efficiency, cost curve, spread and bucket outliers."""
    by_id = card_rows(cards, profile)
    pools = mapping(pools, "pools")
    if not pools:
        raise ValueError("no starter pools")
    spread_limit = number(profile["spread_limit"], "spread_limit")
    threshold = number(profile["outlier_threshold"], "outlier_threshold")
    min_bucket = profile["min_bucket_size"]
    if spread_limit < 0 or threshold < 0 or type(min_bucket) is not int or min_bucket < 1:
        raise ValueError("invalid deck audit thresholds")
    excluded_roles = set(text(x, "excluded role") for x in
                         sequence(profile.get("excluded_roles", []), "excluded_roles"))
    decks = []
    for name, pool in pools.items():
        text(name, "pool name")
        ids = sequence(pool, "pool")
        if not ids:
            raise ValueError(f"empty deck: {name}")
        missing = [ident for ident in ids if ident not in by_id]
        if missing:
            raise ValueError(f"deck {name}: unknown cards {missing}")
        selected = [by_id[ident] for ident in ids]
        values = [card["value"] for card in selected]
        costs = [card["cost"] for card in selected]
        efficiency = statistics.mean(v / max(c, 1) for v, c in zip(values, costs))
        curve = Counter(costs)
        decks.append({"name": name, "mean_efficiency": efficiency,
                      "mean_value": statistics.mean(values), "mean_cost": statistics.mean(costs),
                      "cost_curve": dict(sorted(curve.items()))})
    spread = max(d["mean_efficiency"] for d in decks) - min(d["mean_efficiency"] for d in decks)
    by_bucket = defaultdict(list)
    for card in by_id.values():
        by_bucket[card["rarity"], card["cost"]].append(card["value"])
    outliers = []
    for card in by_id.values():
        if card["role"] in excluded_roles:
            continue
        peers = by_bucket[card["rarity"], card["cost"]]
        if len(peers) < min_bucket:
            continue
        deviation = card["value"] - statistics.mean(peers)
        if abs(deviation) >= threshold:
            outliers.append({"id":card["id"], "name":card["name"], "cost":card["cost"],
                             "deviation":deviation})
    outliers.sort(key=lambda c:(abs(c["deviation"]),c["name"],c["cost"],c["deviation"]),reverse=True)
    return {"kind":"static_deck_audit_NOT_a_playtest","card_count":len(by_id),"decks":decks,
            "efficiency_spread":spread,"spread_limit":spread_limit,
            "within_spread_limit":spread<=spread_limit,"outliers":outliers,
            "limitations":"Heuristic weights and thresholds do not estimate win rates."}


def audit_budgets(cards, profile):
    """Bestiaire's existing rarity-budget, weighted score and tolerance test."""
    rows = card_rows(cards, profile)
    budgets = mapping(profile["budgets"], "budgets")
    fallback = number(profile["default_budget"], "default_budget")
    tolerance = number(profile["tolerance"], "tolerance")
    if tolerance < 0:
        raise ValueError("tolerance must be nonnegative")
    results = []
    for card in rows.values():
        budget = number(budgets.get(card["rarity"], fallback), "budget")
        difference = card["value"] - budget
        if difference > tolerance:
            recommendation = "Carte trop puissante: réduire les stats ou augmenter le coût"
        elif difference < -tolerance:
            recommendation = "Carte trop faible: augmenter les stats ou réduire le coût"
        else:
            recommendation = "Carte équilibrée"
        results.append({"id":card["id"],"valid":abs(difference)<=tolerance,"budget":budget,
                        "actual":card["value"],"difference":difference,"recommendation":recommendation})
    return {"kind":"theoretical_card_budget_NOT_a_playtest","cards":results}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode",choices=("decks","budgets"))
    parser.add_argument("input",type=Path,help="explicit JSON with cards, profile and optional pools")
    args=parser.parse_args(argv)
    try:
        data=mapping(read_json(args.input),"input")
        result=(audit_decks(data["cards"],data["pools"],data["profile"])
                if args.mode=="decks" else audit_budgets(data["cards"],data["profile"]))
        print(render(result))
    except (ValueError,TypeError,KeyError,OSError,OverflowError) as exc:
        print(render({"status":"error","errors":[str(exc)]}))
        return 1
    return 0


if __name__=="__main__":
    sys.exit(main())
