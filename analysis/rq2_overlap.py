"""Overlap of each lever: how close the cross-fitted propensity scores of every learner come to 0 or 1.
Reports their range and the share of climbers outside [0.05, 0.95]."""
import pandas as pd

from config import NUISANCE, OUT

scores = pd.concat(pd.read_parquet(p, columns=["lever", "m"]).assign(learner=p.stem) for p in sorted(NUISANCE.glob("*.parquet")))
scores["extreme"] = ~scores["m"].between(0.05, 0.95)
overlap = scores.groupby(["learner", "lever"]).agg(lowest=("m", "min"), highest=("m", "max"), share_extreme=("extreme", "mean"))
overlap.to_csv(OUT / "rq2_overlap.csv")
