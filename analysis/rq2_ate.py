"""Double machine learning estimate of each lever's effect on each outcome.
Reports the average effect on the untreated (ATU), the climbers a mandate would change, with clustered standard errors."""
import doubleml as dml
import numpy as np
import pandas as pd
from sklearn.base import clone

from config import CAT, GROUP, LEVERS, OUT, OUTCOMES, SAMPLE, SEED, controls
from rq2_learner import best_learner

np.random.seed(SEED)
df = pd.read_parquet(SAMPLE)
rows = []
for lever in LEVERS:
    cont, binary = controls(lever)
    learner = best_learner(len(cont), len(binary))
    cluster = "cell" if lever == "uncrowded" else GROUP  # crowding varies by peak-season
    # The ATU of a lever is minus the ATT of its absence
    flipped = df.assign(absent=1 - df[lever])
    for outcome in OUTCOMES:
        data = dml.DoubleMLData(flipped, y_col=outcome, d_cols="absent", x_cols=cont + binary + CAT, cluster_cols=cluster)
        fit = dml.DoubleMLIRM(data, ml_g=clone(learner), ml_m=clone(learner), score="ATTE").fit()
        rows.append({
            "lever": lever, "outcome": outcome, "atu": -fit.coef[0], "se": fit.se[0],
            "untreated": flipped["absent"].sum(), "treated": df[lever].sum(),
        })

pd.DataFrame(rows).to_csv(OUT / "rq2_ate.csv", index=False)
