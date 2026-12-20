"""Select the nuisance learner for the main estimates.
The choice has the best mean rank of out-of-fold log loss over all nuisance tasks."""
import pandas as pd

from config import OUT


def best_learner():
    scores = pd.read_csv(OUT / "rq1_learners.csv")
    rank = scores.groupby(["lever", "task"])["log_loss"].rank()
    return rank.groupby(scores["learner"]).mean().idxmin()
