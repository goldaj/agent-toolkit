"""Brier score and ROC AUC with half-credit ties from AR Pet, without fitting."""
import argparse
import json
import math
from pathlib import Path


def binary_scores(data):
    """Score explicit pairs [probability, observed_label] without invoking a model."""
    pairs=[]
    for row in data:
        if not isinstance(row,(tuple,list)) or len(row)!=2:
            raise ValueError("Expected probability/label pairs")
        p,y=row
        if type(p) not in (int,float) or not math.isfinite(p) or not 0<=p<=1 or type(y) is not int or y not in (0,1):
            raise ValueError("Probability in [0,1] and integer label 0 or 1 required")
        pairs.append((p,y))
    if not pairs:
        raise ValueError("Nonempty data required")
    pairs.sort()
    n = len(pairs)
    positives = sum(y for p, y in pairs)
    auc = None
    wins = negative = 0
    i = 0
    while i < n:
        j = i+1
        while j < n and pairs[j][0] == pairs[i][0]:
            j += 1
        yes = sum(y for p, y in pairs[i:j])
        no = j-i-yes
        wins += yes*(negative+.5*no)
        negative += no
        i = j
    if negative and positives:
        auc = wins/negative/positives
    return {"count":n,"positive_count":positives,"negative_count":negative,
            "brier":sum((y-p)**2 for p, y in pairs)/n,"roc_auc":auc}



def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input",type=Path,help="Local JSON list of [probability,label] pairs")
    args=parser.parse_args()
    try:
        data=json.loads(args.input.read_text(encoding="utf-8"))
        if not isinstance(data,list):
            raise ValueError("Expected an array")
        print(json.dumps(binary_scores(data),indent=2,allow_nan=False))
    except (OSError,ValueError,OverflowError) as exc:
        parser.error(str(exc))


if __name__=="__main__":
    main()
