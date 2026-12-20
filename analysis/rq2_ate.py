"""Double machine learning estimates of each lever's effect on each outcome, for every candidate learner.
Reports the ATE, ATT and ATU as medians over the repeated splits, with the range of the estimate across repeats."""
import pandas as pd

from config import CAT_CAUSAL, LEVERS, NUISANCE, OUT, OUTCOMES, SAMPLE, controls
from dml import fit_irm, load_predictions

ESTIMANDS = {"ATE": ("ATE", False, 1), "ATT": ("ATTE", False, 1), "ATU": ("ATTE", True, -1)}

df = pd.read_parquet(SAMPLE)
rows = []
for path in sorted(NUISANCE.glob("*.parquet")):
    for lever in LEVERS:
        cont, binary = controls(lever)
        predictions = load_predictions(path.stem, lever)
        for outcome in OUTCOMES:
            for estimand, (score, flip, sign) in ESTIMANDS.items():
                fit = fit_irm(df, predictions, lever, outcome, cont + binary + CAT_CAUSAL, score, flip)
                rows.append({
                    "learner": path.stem, "lever": lever, "outcome": outcome, "estimand": estimand,
                    "estimate": sign * fit.coef[0], "se": fit.se[0], "rep_range": fit.all_coef.max() - fit.all_coef.min(),
                    "untreated": (1 - df[lever]).sum(), "treated": df[lever].sum(),
                })

pd.DataFrame(rows).to_csv(OUT / "rq2_ate.csv", index=False)
