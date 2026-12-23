"""Score positive finite ensembles in the original measurement units, without inference.

TRAME's empirical CRPS and quantile diagnostics; inputs are already-produced
synthetic or authorized measurements with a common, positive scale.
"""
import argparse
import json
import math
from pathlib import Path
import statistics
import numpy as np


def empirical_crps(draws, observed):
    """CRPS of the *empirical* forecast distribution (not unbiased law CRPS).

    CRPS = E|X-y| - 0.5 E|X-X'|. Sorting yields O(n log n) pairs.
    A finite ensemble is itself a discrete forecast; this score is proper
    for that empirical distribution, not an unbiased population estimator.
    """
    x = np.asarray(draws, dtype=np.float64)
    if x.ndim != 1 or len(x) < 1 or not np.isfinite(x).all() or np.any(x <= 0):
        raise ValueError('nonempty vector of finite positive forecast measurements required')
    if not math.isfinite(observed) or observed <= 0:
        raise ValueError('observed measurement must be finite positive')
    n = len(x)
    # Rescale by the observation to avoid overflow in pair sums for
    # large but finite native measurements. CRPS is positively homogeneous.
    unit = float(observed)
    xs = np.sort(x / unit)
    if not np.isfinite(xs).all():
        raise OverflowError('scaled ensemble is not finite')
    mean_error = float(np.mean(abs(xs - 1.0)))
    pair_sum = float(np.dot(2*np.arange(n) - n + 1, xs))
    out = unit * (mean_error - pair_sum / (n*n))
    if not math.isfinite(out):
        raise OverflowError('CRPS not representable')
    if out < -1e-12 * unit:
        raise ArithmeticError("CRPS became materially negative")
    return max(out, 0.0)


def score_ensemble(draws, observed, anchor):
    x=np.asarray(draws,dtype=np.float64)
    if x.ndim != 1 or x.size < 2 or not np.isfinite(x).all() or (x <= 0).any():
        raise ValueError("at least two positive finite native-unit draws required")
    if not math.isfinite(observed) or observed <= 0 or not math.isfinite(anchor) or anchor <= 0:
        raise ValueError("observed and persistence anchor must be finite positive")
    q=np.quantile(x,[.05,.10,.25,.50,.75,.90,.95])
    return {
        'n_draws':len(x),
        'q05':float(q[0]),'q10':float(q[1]),'q25':float(q[2]),
        'median':float(q[3]),'q75':float(q[4]),'q90':float(q[5]),'q95':float(q[6]),
        'median_absolute_error':abs(float(q[3])-observed),
        'persistence_absolute_error':abs(anchor-observed),
        'crps_native_units':empirical_crps(x,observed),
        'coverage50':bool(q[2] <= observed <= q[4]),
        'coverage80':bool(q[1] <= observed <= q[5]),
        'coverage90':bool(q[0] <= observed <= q[6]),
        'width50':float(q[4]-q[2]),
        'width80':float(q[5]-q[1]),
        'width90':float(q[6]-q[0]),
    }


def mc_replicate_crps(draw_group, observed):
    """Repeated independent simulation ensembles measure *MC* uncertainty.

    Not an uncertainty interval across evaluation populations. Group
    count >= 3, no bootstrap of overlapping origin windows.
    """
    if len(draw_group) < 3:
        raise ValueError("at least three independent ensemble replicates")
    scores=[empirical_crps(x,observed) for x in draw_group]
    avg=statistics.mean(scores)
    se=statistics.stdev(scores)/math.sqrt(len(scores))
    return {'replicates':len(scores),'mean_empirical_crps':avg,
            'mc_standard_error_across_independent_ensembles':se,
            'min_crps':min(scores),'max_crps':max(scores),
            'warning':'This is uncertainty from Monte-Carlo only, not from forecast errors across evaluation cases'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path,help="Local JSON object: draws, observed, anchor")
    args=parser.parse_args()
    try:
        data=json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data,dict) or set(data)!={"draws","observed","anchor"} or not isinstance(data["draws"],list) or not all(type(v) in (int,float) for v in [*data["draws"],data["observed"],data["anchor"]]):
            raise ValueError("Expected finite numeric draws, observed and anchor")
        print(json.dumps(score_ensemble(**data), indent=2, allow_nan=False))
    except (OSError,ValueError,ArithmeticError,TypeError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
