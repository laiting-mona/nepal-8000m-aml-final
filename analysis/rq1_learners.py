"""Score every learner's cross-fitted predictions on the nuisance tasks of each lever.
Tasks are who meets the lever and each outcome given lever status; log loss and PR-AUC are averaged over repeats."""
import pandas as pd
from sklearn.metrics import average_precision_score, log_loss

from config import NUISANCE, OUT, OUTCOMES, SAMPLE

df = pd.read_parquet(SAMPLE)
rows = []
for path in sorted(NUISANCE.glob("*.parquet")):
    predictions = pd.read_parquet(path)
    for (lever, rep), p in predictions.groupby(["lever", "rep"]):
        d = df[lever].to_numpy()[p["row"]]
        tasks = {"treatment": (d, p["m"])}
        for outcome in OUTCOMES:
            tasks[outcome] = (df[outcome].to_numpy()[p["row"]], p[f"g1_{outcome}"].where(d == 1, p[f"g0_{outcome}"]))
        for task, (truth, predicted) in tasks.items():
            rows.append({"learner": path.stem, "lever": lever, "task": task, "rep": rep,
                         "log_loss": log_loss(truth, predicted), "pr_auc": average_precision_score(truth, predicted),
                         "base_rate": truth.mean()})

scores = pd.DataFrame(rows).groupby(["learner", "lever", "task"], as_index=False).mean().drop(columns="rep")
scores.to_csv(OUT / "rq1_learners.csv", index=False)
