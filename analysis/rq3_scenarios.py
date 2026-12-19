"""Evaluate the policy scenarios on Nepal-side Everest attempts, 2016-2025, against the status quo.
Exclusion rules remove ineligible climbers, a share of whom return qualified; mandates shift the untreated by the RQ2 ATU."""
import numpy as np
import pandas as pd

from config import DASH, OUT, OUTCOMES, P_RETURN

SCENARIOS = {
    "S0 status quo": {},
    "S1 bill: Nepal-side 7000 m summit": dict(min_h=7000, basis="prior_np_m"),
    "S1b 7000 m summit on any recorded peak": dict(min_h=7000, basis="prior_any_m"),
    "S2 8000 m summit": dict(min_h=8000, basis="prior_any_m"),
    "S2b 8000 m reached": dict(min_h=8000, basis="prior_reach_m"),
    "S3 8000 m reached + 1:1 staffing": dict(min_h=8000, basis="prior_reach_m", mandates=["staff"]),
    "S4 oxygen plan": dict(mandates=["o2_plan"]),
    "S5 1:1 staffing": dict(mandates=["staff"]),
    "S6 guides with 8000 m summits": dict(mandates=["guide_8k"]),
    "S7 cap of 300 members per season": dict(mandates=["uncrowded"], cap=300),
    "S8 age 60+: 8000 m reached": dict(min_h=8000, basis="prior_reach_m", target="age60"),
    "S9a bill for novices only": dict(min_h=7000, basis="prior_np_m", target="novice"),
    "S9b oxygen plan for novices": dict(mandates=["o2_plan"], target="novice"),
    "S9c 1:1 staffing for novices": dict(mandates=["staff"], target="novice"),
}


def evaluate(df, a, min_h=0, basis="prior_np_m", mandates=(), cap=None, target=None, p=P_RETURN):
    """Expected change in each outcome count, with the standard error carried from the ATUs."""
    in_target = df[target] if target else 1
    excluded = (df[basis] < min_h) * in_target
    gone = excluded * (1 - p)
    if cap:
        gone = np.maximum(gone, 1 - cap / df["crowd"])  # permits rationed pro rata in seasons above the cap
    back = (excluded * p).sum()
    exposed = {lever: ((1 - gone) * (1 - df[lever]) * in_target).sum() for lever in mandates}

    out = {"excluded": np.sum(excluded), "removed": gone.sum(), "share_removed": gone.mean(),
           "fees_lost_musd": (gone * df["fee_usd"]).sum() / 1e6}
    for k in OUTCOMES:
        shifts = [(back, f"atu_cred_{k}")] + [(n, f"atu_{lever}_{k}") for lever, n in exposed.items()]
        out[k] = -(gone * df[k]).sum() + sum(n * a.loc[name, "value"] for n, name in shifts)
        out[f"{k}_se"] = np.sqrt(sum((n * a.loc[name, "se"]) ** 2 for n, name in shifts))
    out["harm_displaced"] = back * a.loc["harm_8000" if min_h >= 7500 else "harm_7000", "value"]
    return out


df = pd.read_csv(DASH / "everest_attempts_2016_2025.csv")
a = pd.read_csv(DASH / "assumptions.csv", index_col="name")
table = pd.DataFrame({name: evaluate(df, a, **rule) for name, rule in SCENARIOS.items()}).T
table["net_harm"] = table["harm_pre"] + table["harm_post"] + table["harm_displaced"]
table.rename_axis("scenario").to_csv(OUT / "rq3_scenarios.csv")
