"""Group average treatment effects (GATE) of the levers from the DML scores of the selected learner.
Groups are prespecified (age 60, ever above 7000 m) or Ward clusters of climber traits."""
import numpy as np
import pandas as pd
from sklearn.cluster import AgglomerativeClustering
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

from config import CAT_CAUSAL, HET_LEVERS, OUT, OUTCOMES, PROFILE, SAMPLE, controls
from dml import fit_irm, load_predictions
from rq2_learner import best_learner

df = pd.read_parquet(SAMPLE)

# Ward clustering on standardised profile variables; the number of clusters maximises the silhouette
profile = StandardScaler().fit_transform(df[PROFILE])
labels = {k: AgglomerativeClustering(k, linkage="ward").fit_predict(profile) for k in range(2, 7)}
silhouette = pd.Series({k: silhouette_score(profile, v) for k, v in labels.items()}, name="silhouette")
cluster = labels[silhouette.idxmax()]
silhouette.rename_axis("clusters").to_csv(OUT / "rq2_silhouette.csv")
df.groupby(cluster)[PROFILE].mean().assign(n=np.bincount(cluster)).rename_axis("cluster").to_csv(OUT / "rq2_clusters.csv")

partitions = {
    "age": np.where(df["age"] >= 60, "age_60_plus", "under_60"),
    "altitude": np.where(df["prior_highpt"] < 7000, "never_above_7000", "above_7000"),
    "cluster": "cluster_" + pd.Series(cluster).astype(str),
}
learner = best_learner()
tables = []
for lever in HET_LEVERS:
    cont, binary = controls(lever)
    predictions = load_predictions(learner, lever)
    for outcome in OUTCOMES:
        irm = fit_irm(df, predictions, lever, outcome, cont + binary + CAT_CAUSAL)
        for labels_ in partitions.values():
            gate = irm.gate(groups=pd.get_dummies(labels_)).summary
            tables.append(gate.rename_axis("group").reset_index().assign(lever=lever, outcome=outcome))

pd.concat(tables).to_csv(OUT / "rq2_gates.csv", index=False)
