"""Permutation importance of each permit-time variable in each model, scored out of sample.
Models are trained on seasons through 2019 and scored on 2021-2025; policy levers are flagged as modifiable."""
import pandas as pd
from sklearn.inspection import permutation_importance

from config import CAT, FEATURE_SETS, GROUP, LEVERS, OUT, OUTCOMES, SAMPLE, SEED
from rq1_models import make_models

df = pd.read_parquet(SAMPLE)
train, test = df[df["year"] <= 2019], df[df["year"] > 2019]
cont, binary = FEATURE_SETS["permit"]
columns = cont + binary + CAT

tables = []
for outcome in OUTCOMES:
    for name, model in make_models(len(cont), len(binary)).items():
        fit_params = {"glmm__groups": train[GROUP]} if name == "glmm" else {}
        model.fit(train[columns], train[outcome], **fit_params)
        result = permutation_importance(
            model, test[columns], test[outcome], scoring="neg_log_loss", n_repeats=20, random_state=SEED
        )
        tables.append(pd.DataFrame({
            "outcome": outcome, "model": name, "variable": columns,
            "importance": result.importances_mean, "sd": result.importances_std,
        }))

importance = pd.concat(tables)
importance["modifiable"] = importance["variable"].isin(LEVERS + ["crowd_log"])
importance.to_csv(OUT / "rq1_importance.csv", index=False)
