"""Cross-fitted nuisance predictions of every candidate learner, for each lever and outcome.
Folds are stratified by lever and harm, grouped by expedition and repeated; the predictions feed learner selection and DML."""
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import StratifiedGroupKFold

from config import CAT_CAUSAL, GROUP, LEVERS, N_FOLDS, N_REP, NUISANCE, OUTCOMES, SAMPLE, SEED, controls
from learners import make_learners

df = pd.read_parquet(SAMPLE)
NUISANCE.mkdir(exist_ok=True)
for name in make_learners(1, 1):
    tables = []
    for lever in LEVERS:
        cont, binary = controls(lever)
        learner = make_learners(len(cont), len(binary))[name]
        X, d = df[cont + binary + CAT_CAUSAL].to_numpy(float), df[lever].to_numpy()
        for rep in range(N_REP):
            splitter = StratifiedGroupKFold(N_FOLDS, shuffle=True, random_state=SEED + rep)
            table = pd.DataFrame({"lever": lever, "rep": rep, "row": np.arange(len(df)), "fold": -1, "m": np.nan})
            for fold, (train, test) in enumerate(splitter.split(X, 2 * d + df["harm"], df[GROUP])):
                table.loc[test, "fold"] = fold
                table.loc[test, "m"] = clone(learner).fit(X[train], d[train]).predict_proba(X[test])[:, 1]
                for outcome in OUTCOMES:
                    y = df[outcome].to_numpy()
                    for arm in (0, 1):
                        rows = train[d[train] == arm]
                        fitted = clone(learner).fit(X[rows], y[rows])
                        table.loc[test, f"g{arm}_{outcome}"] = fitted.predict_proba(X[test])[:, 1]
            tables.append(table)
    pd.concat(tables).to_parquet(NUISANCE / f"{name}.parquet", index=False)
