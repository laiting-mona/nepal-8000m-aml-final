"""Compare what drives predicted risk with what drives the estimated lever effect.
Boosted surrogates are fitted to each; covariates are ranked by mean |SHAP| and baseline risk is correlated with the CATE."""
import numpy as np
import pandas as pd
import shap
from lightgbm import LGBMClassifier, LGBMRegressor
from scipy.stats import spearmanr
from sklearn.model_selection import GroupKFold, cross_val_predict

from config import GROUP, HET_LEVERS, OUT, OUTCOMES, SAMPLE, SEED, controls

PARAMS = dict(n_estimators=300, learning_rate=0.03, num_leaves=15, min_child_samples=40, random_state=SEED, verbose=-1)

df = pd.read_parquet(SAMPLE).merge(pd.read_parquet(OUT / "rq2_cate.parquet"), on="_person_id")
drivers, links = [], []
for lever in HET_LEVERS:
    cont, binary = controls(lever)
    X = df[cont + binary]
    for outcome in OUTCOMES:
        effect = df[f"{lever}_{outcome}"]
        risk_shap = shap.TreeExplainer(LGBMClassifier(**PARAMS).fit(X, df[outcome])).shap_values(X)
        effect_shap = shap.TreeExplainer(LGBMRegressor(**PARAMS).fit(X, effect)).shap_values(X)
        table = pd.DataFrame({
            "lever": lever, "outcome": outcome, "variable": X.columns,
            "risk_shap": np.abs(risk_shap).mean(axis=0), "effect_shap": np.abs(effect_shap).mean(axis=0),
        })
        drivers.append(table)
        risk = cross_val_predict(
            LGBMClassifier(**PARAMS), X, df[outcome], groups=df[GROUP], cv=GroupKFold(5), method="predict_proba"
        )[:, 1]
        links.append({
            "lever": lever, "outcome": outcome,
            "driver_rank_corr": spearmanr(table["risk_shap"], table["effect_shap"]).statistic,
            "risk_effect_corr": spearmanr(risk, effect).statistic,
        })

pd.concat(drivers).to_csv(OUT / "rq2_shap.csv", index=False)
pd.DataFrame(links).to_csv(OUT / "rq2_risk_vs_effect.csv", index=False)
