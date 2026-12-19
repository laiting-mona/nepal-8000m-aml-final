"""Select the nuisance learner for RQ2 from the RQ1 comparison.
The choice is the scikit-learn model with the best mean out-of-sample log-loss rank on permit-time features."""
import pandas as pd

from config import OUT
from rq1_models import make_models


def best_learner(n_cont, n_binary):
    scores = pd.read_csv(OUT / "rq1_scores.csv").query("features == 'permit' and model != 'glmm'")
    rank = scores.groupby("outcome")["log_loss"].rank()
    name = rank.groupby(scores["model"]).mean().idxmin()
    return make_models(n_cont, n_binary)[name]
