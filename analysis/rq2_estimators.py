"""Benchmark estimators of each lever's ATE against the main DML estimate.
Fits a linear probability model with year and agency fixed effects, and DML with the other candidate learners."""
import doubleml as dml
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from sklearn.base import clone

from config import BENCHMARK_LEARNERS, CAT_CAUSAL, GROUP, LEVERS, OUT, OUTCOMES, SAMPLE, SEED, controls
from rq1_models import make_models

np.random.seed(SEED)
df = pd.read_parquet(SAMPLE)
rows = []
for lever in LEVERS:
    cont, binary = controls(lever)
    x_cols = cont + binary + CAT_CAUSAL
    numeric = df[[*OUTCOMES, lever, *x_cols, GROUP]].astype(float)
    terms = [c for c in cont if c != "year"] + binary + [f"C({c})" for c in ["year", *CAT_CAUSAL]]
    for outcome in OUTCOMES:
        ols = smf.ols(f"{outcome} ~ {lever} + {' + '.join(terms)}", numeric).fit(
            cov_type="cluster", cov_kwds={"groups": numeric[GROUP]}
        )
        rows.append({"lever": lever, "outcome": outcome, "estimator": "ols_fe",
                     "estimate": ols.params[lever], "se": ols.bse[lever]})
        data = dml.DoubleMLData(df, y_col=outcome, d_cols=lever, x_cols=x_cols, cluster_cols=GROUP)
        for name in BENCHMARK_LEARNERS:
            learner = make_models(len(cont), len(binary))[name]
            fit = dml.DoubleMLIRM(data, ml_g=clone(learner), ml_m=clone(learner)).fit()
            loss = fit.evaluate_learners()
            rows.append({
                "lever": lever, "outcome": outcome, "estimator": f"dml_{name}",
                "estimate": fit.coef[0], "se": fit.se[0],
                "rmse_outcome": loss["ml_g0"].item(), "rmse_treatment": loss["ml_m"].item(),
            })

pd.DataFrame(rows).to_csv(OUT / "rq2_estimators.csv", index=False)
