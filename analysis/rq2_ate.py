"""Double machine learning estimates of each lever's effect on each outcome.
Reports the average effect on all climbers (ATE), on those who meet the lever (ATT) and on those who do not (ATU)."""
import doubleml as dml
import numpy as np
import pandas as pd
from sklearn.base import clone

from config import CAT_CAUSAL, GROUP, LEVERS, OUT, OUTCOMES, SAMPLE, SEED, controls
from rq2_learner import best_learner


def irm(data, outcome, treatment, x_cols, learner, score):
    """Interactive regression model, cross-fitted and clustered by expedition."""
    dml_data = dml.DoubleMLData(data, y_col=outcome, d_cols=treatment, x_cols=x_cols, cluster_cols=GROUP)
    return dml.DoubleMLIRM(dml_data, ml_g=clone(learner), ml_m=clone(learner), score=score).fit()


np.random.seed(SEED)
df = pd.read_parquet(SAMPLE)
rows = []
for lever in LEVERS:
    cont, binary = controls(lever)
    x_cols = cont + binary + CAT_CAUSAL
    learner = best_learner(len(cont), len(binary))
    flipped = df.assign(absent=1 - df[lever])
    for outcome in OUTCOMES:
        # The ATU of a lever is minus the ATT of its absence
        fits = {
            "ATE": (irm(df, outcome, lever, x_cols, learner, "ATE"), 1),
            "ATT": (irm(df, outcome, lever, x_cols, learner, "ATTE"), 1),
            "ATU": (irm(flipped, outcome, "absent", x_cols, learner, "ATTE"), -1),
        }
        for estimand, (fit, sign) in fits.items():
            loss = fit.evaluate_learners()
            rows.append({
                "lever": lever, "outcome": outcome, "estimand": estimand,
                "estimate": sign * fit.coef[0], "se": fit.se[0],
                "rmse_outcome": loss["ml_g0"].item(), "rmse_treatment": loss["ml_m"].item(),
                "untreated": flipped["absent"].sum(), "treated": df[lever].sum(),
            })

pd.DataFrame(rows).to_csv(OUT / "rq2_ate.csv", index=False)
