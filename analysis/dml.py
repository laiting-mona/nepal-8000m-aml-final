"""Fit a DoubleML interactive regression model from stored cross-fitted predictions.
The sample splits are rebuilt from the stored folds, so every estimand of a lever shares one set of nuisances."""
import doubleml as dml
import numpy as np
import pandas as pd
from sklearn.dummy import DummyClassifier

from config import GROUP, N_FOLDS, N_REP, NUISANCE


def load_predictions(learner, lever):
    predictions = pd.read_parquet(NUISANCE / f"{learner}.parquet")
    return predictions[predictions["lever"] == lever].sort_values(["rep", "row"])


def fit_irm(df, predictions, lever, outcome, x_cols, score="ATE", flip=False):
    """IRM for the lever, or for its absence when flip is set (the ATT of absence is minus the ATU)."""
    wide = {c: predictions[c].to_numpy().reshape(N_REP, -1).T for c in ["fold", "m", f"g0_{outcome}", f"g1_{outcome}"]}
    m, g0, g1 = wide["m"], wide[f"g0_{outcome}"], wide[f"g1_{outcome}"]
    data = df.assign(treated=1 - df[lever] if flip else df[lever])
    nuisances = {"ml_m": 1 - m, "ml_g0": g1, "ml_g1": g0} if flip else {"ml_m": m, "ml_g0": g0, "ml_g1": g1}
    index, groups = np.arange(len(df)), df[GROUP].to_numpy()
    splits = [[(index[fold != k], index[fold == k]) for k in range(N_FOLDS)] for fold in wide["fold"].T]
    cluster_splits = [[([np.unique(groups[train])], [np.unique(groups[test])]) for train, test in rep] for rep in splits]
    dml_data = dml.DoubleMLData(
        data, y_col=outcome, d_cols="treated", x_cols=x_cols, cluster_cols=GROUP, force_all_x_finite="allow-nan"
    )
    placeholder = DummyClassifier()  # never fitted: the nuisances are supplied
    irm = dml.DoubleMLIRM(dml_data, ml_g=placeholder, ml_m=placeholder, score=score, draw_sample_splitting=False)
    irm.set_sample_splitting(splits, cluster_splits)
    return irm.fit(external_predictions={"treated": nuisances})
