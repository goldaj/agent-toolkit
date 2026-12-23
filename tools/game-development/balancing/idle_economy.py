"""Pure economy helpers for Idle Clicker.

No Tkinter import: recommendations and progress estimates can be tested offline.
Advisory only: never buys an upgrade automatically.
"""
from __future__ import annotations

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class PurchaseAdvice:
    name: str
    cost: float
    extra_cps: float
    seconds_until_affordable: float | None
    payback_seconds: float


def cost_of_next(base_cost: float, growth: float, owned: int) -> float:
    """Cost of one additional unit. Invalid / overflowing data are unavailable."""
    if (
        not math.isfinite(base_cost) or base_cost <= 0
        or not math.isfinite(growth) or growth < 1
        or type(owned) is not int or owned < 0
    ):
        return math.inf
    try:
        value = base_cost * growth ** owned
    except (OverflowError, ValueError):
        return math.inf
    return round(value) if math.isfinite(value) else math.inf


def recommend_purchase(upgrades, owned: dict, gold: float, cps: float,
                       prestige_multiplier: float = 1.0) -> PurchaseAdvice | None:
    """Rank options by deterministic payback; never claim speculative future gains.

    upgrades: tuples (name, base_cost, growth, per-unit CPS).
    Waiting time assumes current CPS is stable and zero manual clicks.
    Ranking looks at purchase payback alone and reports waiting separately.
    """
    if not all(math.isfinite(v) for v in (gold, cps, prestige_multiplier)):
        return None
    if gold < 0 or cps < 0 or prestige_multiplier <= 0:
        return None
    options = []
    for name, base, growth, unit_cps in upgrades:
        if not isinstance(name, str) or not name or not math.isfinite(unit_cps) or unit_cps <= 0:
            continue
        cost = cost_of_next(base, growth, owned.get(name, 0))
        gain = unit_cps * prestige_multiplier
        if not math.isfinite(cost) or not math.isfinite(gain) or gain <= 0:
            continue
        seconds = 0.0 if cost <= gold else (cost - gold) / cps if cps > 0 else None
        payback = cost / gain
        if math.isfinite(payback) and (seconds is None or math.isfinite(seconds)):
            options.append(PurchaseAdvice(name, cost, gain, seconds, payback))
    return min(options, key=lambda item: (item.payback_seconds, item.cost, item.name)) if options else None


def describe_advice(advice: PurchaseAdvice | None, fmt=None) -> str:
    """Display enough context to avoid presenting ROI as a guaranteed gain."""
    if advice is None:
        return "Conseil : données économiques indisponibles."
    if fmt is None:
        fmt = lambda value: str(round(value, 2))
    if advice.seconds_until_affordable is None:
        eta = "à financer par clics (CPS nul)"
    elif advice.seconds_until_affordable == 0:
        eta = "achetable maintenant"
    else:
        eta = f"accessible dans ≈ {format_duration(advice.seconds_until_affordable)} sans clic"
    return (f"Meilleur retour CPS : {advice.name} ({fmt(advice.cost)} or, "
            f"+{fmt(advice.extra_cps)} CPS) · {eta} · "
            f"amortissement ≈ {format_duration(advice.payback_seconds)}")


def format_duration(seconds: float) -> str:
    if not math.isfinite(seconds) or seconds < 0:
        return "inconnu"
    if seconds < 60:
        return f"{max(1, math.ceil(seconds))} s"
    if seconds < 3600:
        return f"{max(1, math.ceil(seconds / 60))} min"
    if seconds < 86400:
        return f"{max(1, math.ceil(seconds / 3600))} h"
    return f"{max(1, math.ceil(seconds / 86400))} j"


@dataclass(frozen=True)
class PurchaseBatch:
    """An exact batch under integer-rounded game prices, with a strict work cap."""
    quantity: int
    spent: int
    remaining_gold: float
    capped: bool


def plan_bulk_purchase(base_cost: float, growth: float, owned: int, gold: float,
                       max_units: int = 10000) -> PurchaseBatch:
    """Buy as many as affordable, matching individual purchases exactly.

    Each future price is rounded *individually* before adding to the total.
    The internal budget and expenditure use Python integers to avoid rounding
    very small debits to zero when gold is extremely large. A configurable
    operation cap protects the UI if growth is unusually close to one.
    """
    if (
        type(max_units) is not int or not 1 <= max_units <= 100000
        or not isinstance(gold, (int, float))
        or not math.isfinite(gold) or gold < 0
        or type(owned) is not int or owned < 0
    ):
        return PurchaseBatch(0, 0, gold, False)
    budget = int(gold)  # Upgrade prices are integer-valued in the game.
    quantity = 0
    spent = 0
    while quantity < max_units:
        price = cost_of_next(base_cost, growth, owned + quantity)
        if not isinstance(price, int) or price <= 0 or spent + price > budget:
            break
        spent += price
        quantity += 1
    capped = False
    if quantity == max_units:
        price = cost_of_next(base_cost, growth, owned + quantity)
        capped = isinstance(price, int) and price > 0 and spent + price <= budget
    return PurchaseBatch(quantity, spent, max(0.0, gold - spent), capped)


def main(argv=None):
    """Expose the existing pure library as a local JSON command, not an autoplayer."""
    import argparse
    from dataclasses import asdict
    from pathlib import Path
    from common import read_json, render
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation",choices=("cost","recommend","bulk"))
    parser.add_argument("input",type=Path)
    args=parser.parse_args(argv)
    try:
        data=read_json(args.input)
        if args.operation=="cost":
            result=cost_of_next(data["base_cost"],data["growth"],data["owned"])
            output={"cost":result if math.isfinite(result) else None}
        elif args.operation=="recommend":
            advice=recommend_purchase(data["upgrades"],data["owned"],data["gold"],data["cps"],
                                      data.get("prestige_multiplier",1.0))
            output=asdict(advice) if advice is not None else None
        else:
            output=asdict(plan_bulk_purchase(data["base_cost"],data["growth"],data["owned"],
                                            data["gold"],data.get("max_units",10000)))
        print(render(output))
    except (TypeError,ValueError,KeyError,OSError,OverflowError) as exc:
        print(render({"status":"error","errors":[str(exc)]}))
        return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
