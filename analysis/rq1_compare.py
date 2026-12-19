"""Rolling-origin comparison of the five risk models on the three outcomes, for both feature sets.
Each model is trained on seasons up to an origin year and scored on the next two; scores pool all test windows."""
import pandas as pd
from sklearn.metrics import average_precision_score, brier_score_loss, log_loss, roc_auc_score

from config import CAT, FEATURE_SETS, GROUP, OUT, OUTCOMES, SAMPLE
from rq1_models import make_models

ORIGINS = [2009, 2011, 2015, 2017, 2019, 2021, 2023]  # 2013 is skipped: its test seasons are dropped

df = pd.read_parquet(SAMPLE)
rows = []
for features, (cont, binary) in FEATURE_SETS.items():
    columns = cont + binary + CAT
    for outcome in OUTCOMES:
        for name, model in make_models(len(cont), len(binary)).items():
            folds = []
            for origin in ORIGINS:
                train = df[df["year"] <= origin]
                test = df[df["year"].between(origin + 1, origin + 2)]
                fit_params = {"glmm__groups": train[GROUP]} if name == "glmm" else {}
                model.fit(train[columns], train[outcome], **fit_params)
                folds.append(pd.DataFrame({"y": test[outcome], "p": model.predict_proba(test[columns])[:, 1]}))
            oos = pd.concat(folds)
            rows.append({
                "features": features, "outcome": outcome, "model": name,
                "log_loss": log_loss(oos["y"], oos["p"]),
                "brier": brier_score_loss(oos["y"], oos["p"]),
                "pr_auc": average_precision_score(oos["y"], oos["p"]),
                "roc_auc": roc_auc_score(oos["y"], oos["p"]),
                "n": len(oos), "events": oos["y"].sum(),
            })

pd.DataFrame(rows).to_csv(OUT / "rq1_scores.csv", index=False)
