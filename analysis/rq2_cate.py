"""Causal-forest estimate of each climber's CATE for the oxygen-plan and staffing levers.
Nuisances are cross-fitted by expedition with the RQ1-selected learner, its penalty tuned once and then fixed."""
import pandas as pd
from econml.dml import CausalForestDML
from sklearn.base import clone
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

from config import CAT_CAUSAL, GROUP, HET_LEVERS, OUT, OUTCOMES, SAMPLE, SEED, controls
from rq2_learner import best_learner


def tuned(learner, X, y):
    """Fix the CV-chosen penalty of a pipeline, as EconML cross-fits only fixed-penalty models."""
    cv = clone(learner).fit(X, y)[-1]
    final = LogisticRegression(C=cv.C_, l1_ratio=cv.l1_ratio_, solver=cv.solver, max_iter=2000)
    return make_pipeline(clone(learner[0]), final)


df = pd.read_parquet(SAMPLE)
cate = df[["_person_id"]].copy()
for lever in HET_LEVERS:
    cont, binary = controls(lever)
    learner = best_learner(len(cont), len(binary))
    X, W = df[cont + binary], df[CAT_CAUSAL]
    XW = pd.concat([X, W], axis=1)
    model_t = tuned(learner, XW, df[lever])
    for outcome in OUTCOMES:
        forest = CausalForestDML(
            model_y=tuned(learner, XW, df[outcome]), model_t=model_t, discrete_outcome=True, discrete_treatment=True,
            cv=5, n_estimators=500, random_state=SEED,
        )
        forest.fit(df[outcome], df[lever], X=X, W=W, groups=df[GROUP])
        cate[f"{lever}_{outcome}"] = forest.effect(X)

cate.to_parquet(OUT / "rq2_cate.parquet", index=False)
