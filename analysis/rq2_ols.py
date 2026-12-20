"""Regression benchmark for each lever's ATE, in the form used by the literature.
A linear probability model with year and agency fixed effects and expedition-clustered errors."""
import pandas as pd
import statsmodels.formula.api as smf

from config import CAT_CAUSAL, GROUP, LEVERS, OUT, OUTCOMES, SAMPLE, controls

df = pd.read_parquet(SAMPLE)
rows = []
for lever in LEVERS:
    cont, binary = controls(lever)
    numeric = df[[*OUTCOMES, lever, *cont, *binary, *CAT_CAUSAL, GROUP]].astype(float)
    numeric = numeric.fillna(numeric.median())  # as the learners impute
    terms = [c for c in cont if c != "year"] + binary + [f"C({c})" for c in ["year", *CAT_CAUSAL]]
    for outcome in OUTCOMES:
        ols = smf.ols(f"{outcome} ~ {lever} + {' + '.join(terms)}", numeric).fit(
            cov_type="cluster", cov_kwds={"groups": numeric[GROUP]}
        )
        rows.append({"lever": lever, "outcome": outcome, "estimate": ols.params[lever], "se": ols.bse[lever]})

pd.DataFrame(rows).to_csv(OUT / "rq2_ols.csv", index=False)
