"""Group average treatment effects (GATE) of the oxygen-plan and staffing levers from the DML scores.
Groups are prespecified (novice, age 60+, Everest) plus k-means clusters of pre-climb covariates."""
import doubleml as dml
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.cluster import KMeans
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from config import CAT, GROUP, HET_LEVERS, OUT, OUTCOMES, SAMPLE, SEED, controls
from rq2_learner import best_learner

PROFILE = ["age", "female", "prior_exps", "prior_highpt", "team_size_log"]

np.random.seed(SEED)
df = pd.read_parquet(SAMPLE)
cluster = make_pipeline(StandardScaler(), KMeans(4, n_init=10, random_state=SEED)).fit_predict(df[PROFILE])
df.groupby(cluster)[PROFILE].mean().assign(n=np.bincount(cluster)).rename_axis("cluster").to_csv(OUT / "rq2_clusters.csv")

partitions = {
    "novice": np.where(df["prior_highpt"] < 7000, "novice", "experienced"),
    "age": np.where(df["age"] >= 60, "age_60_plus", "under_60"),
    "peak": np.where(df["PEAKID"] == "EVER", "everest", "other_8000"),
    "cluster": "cluster_" + pd.Series(cluster).astype(str),
}

tables = []
for lever in HET_LEVERS:
    cont, binary = controls(lever)
    learner = best_learner(len(cont), len(binary))
    for outcome in OUTCOMES:
        data = dml.DoubleMLData(df, y_col=outcome, d_cols=lever, x_cols=cont + binary + CAT, cluster_cols=GROUP)
        irm = dml.DoubleMLIRM(data, ml_g=clone(learner), ml_m=clone(learner)).fit()
        for labels in partitions.values():
            gate = irm.gate(groups=pd.get_dummies(labels)).summary
            tables.append(gate.rename_axis("group").reset_index().assign(lever=lever, outcome=outcome))

pd.concat(tables).to_csv(OUT / "rq2_gates.csv", index=False)
