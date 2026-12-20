"""Assemble the simulator's assumptions: the RQ2 ATUs and harm rates on the climbs a returner must add.
Written to the dashboard data folder."""
import pandas as pd

from config import DASH, OUT, SIM_OUTCOMES, YEARS
from panel import load_members
from rq2_learner import best_learner

members = load_members()
members = members[~members["_person_link_weak"] & members["year"].between(*YEARS)]

# Qualifying climbs: a first 7000 m peak, or an 8000 m peak other than Everest
qualifying = {
    "harm_7000": members[members["_pk_heightm"].between(7000, 7999)]
    .sort_values(["year", "season"]).drop_duplicates("_person_id"),
    "harm_8000": members[(members["_pk_heightm"] >= 8000) & (members["PEAKID"] != "EVER")],
}
rates = pd.DataFrame([
    {"name": name, "value": (climbs["harm_pre"] + climbs["harm_post"]).mean(), "n": len(climbs)}
    for name, climbs in qualifying.items()
])

atu = pd.read_csv(OUT / "rq2_ate.csv")
atu = atu[(atu["estimand"] == "ATU") & (atu["learner"] == best_learner()) & atu["outcome"].isin(SIM_OUTCOMES)]
effects = pd.DataFrame({
    "name": "atu_" + atu["lever"] + "_" + atu["outcome"], "value": atu["estimate"], "se": atu["se"], "n": atu["untreated"],
})
pd.concat([rates, effects]).to_csv(DASH / "assumptions.csv", index=False)
