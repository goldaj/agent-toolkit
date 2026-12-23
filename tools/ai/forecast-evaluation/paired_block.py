"""Exploratory paired moving-block bootstrap of precomputed ordered gains.

Source: TRAME research/benchmark_synthetic/bootstrap.py; no model, datasets or
market-specific record assembly included. NumPy preserves historical seeded parity.
"""
import argparse
import json
from pathlib import Path
import numpy as np


def moving_block_interval(gains,*,block=20,seed=20261025,resamples=1000):
    """Percentile CI conditional on fixed available origins.

    Overlap, nonstationarity, selection, and multi-model comparisons remain
    external statistical concerns; never treat this as a p-value.
    """
    x=np.asarray(gains,dtype=float)
    if x.ndim!=1 or not np.isfinite(x).all():
        raise ValueError('finite 1D paired gains required')
    if type(block) is not int or block<1 or len(x)<2*block:
        raise ValueError('at least two non-overlapping block lengths required')
    if type(resamples) is not int or not (100<=resamples<=10000):
        raise ValueError('100..10000 resamples required')
    if type(seed) is not int or seed < 0:
        raise ValueError('nonnegative integer seed required')
    rng=np.random.default_rng(seed)
    length=len(x)
    starts=np.arange(length-block+1)
    num=(length+block-1)//block
    samples=np.empty(resamples)
    for i in range(resamples):
        offsets=rng.choice(starts,size=num,replace=True)
        sample=np.concatenate([x[j:j+block] for j in offsets])[:length]
        samples[i]=sample.mean()
    if not np.isfinite(samples).all() or not np.isfinite(np.mean(x)) or not np.isfinite(samples.mean()):
        raise OverflowError('paired mean not representable')
    low,high=np.quantile(samples,[.025,.975])
    return {
        'observed_mean_gain':float(np.mean(x)),
        'percentile_ci95':[float(low),float(high)],
        'bootstrap_mean':float(samples.mean()),
        'block_length_origins':block,'resamples':resamples,'seed':seed,
        'uncertainty_scope':'exploratory dependence-aware, not a confirmatory p-value',
        'cannot_fix_selection_leakage':True,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("gains", type=Path, help="Local JSON list of finite ordered paired gains")
    parser.add_argument("--block", type=int, default=20)
    parser.add_argument("--seed", type=int, default=20261025)
    parser.add_argument("--resamples", type=int, default=1000)
    args = parser.parse_args()
    try:
        gains = json.loads(args.gains.read_text(encoding="utf-8"))
        if not isinstance(gains, list) or not all(type(v) in (int,float) for v in gains):
            raise ValueError("JSON finite numeric vector required")
        report = moving_block_interval(gains, block=args.block, seed=args.seed, resamples=args.resamples)
        print(json.dumps(report, indent=2, allow_nan=False))
    except (ValueError, OSError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
