"""Load the member panel and derive outcomes, prior experience, covariates and policy levers.
Returns Nepal-side non-hired members, one row per expedition membership."""
import numpy as np
import pandas as pd

from config import PANEL


def load_members():
    panel = pd.read_parquet(PANEL)

    # Highest summit and highest point reached in strictly earlier seasons
    season = ["_person_id", "YEAR", "SEASON"]
    summit_m = panel["_pk_heightm"].where(panel["MSUCCESS"], 0)
    heights = pd.DataFrame({
        "prior_np_m": summit_m.where(panel["HOST"] == 1, 0),
        "prior_any_m": summit_m,
        "prior_reach_m": np.maximum(summit_m, panel["MPERHIGHPT"]),
    })
    by_season = pd.concat([panel[season], heights], axis=1).groupby(season).max()
    prior = by_season.groupby(level=0).cummax().groupby(level=0).shift(fill_value=0)
    panel = panel.join(prior, on=season)

    m = panel[~panel["HIRED"] & (panel["HOST"] == 1)].copy()

    # Outcomes
    harm = m["_sev_event"] | m["DEATH"]
    m["harm"] = harm.astype(int)
    m["harm_pre"] = (harm & ~m["MSUCCESS"]).astype(int)
    m["harm_post"] = (harm & m["MSUCCESS"]).astype(int)
    m["safe_summit"] = (m["MSUCCESS"] & ~harm).astype(int)
    m["death"] = m["DEATH"].astype(int)

    # Covariates
    top = m["CITIZEN"].value_counts().index[:15]
    m["age"] = m["_age"]
    m["female"] = (m["SEX"] == "F").astype(int)
    m["nepali"] = (m["CITIZEN"] == "Nepal").astype(int)
    m["year"], m["season"] = m["YEAR"], m["SEASON"]
    m["region"] = pd.factorize(m["CITIZEN"].where(m["CITIZEN"].isin(top), "Other"))[0]
    m["expedition"] = pd.factorize(m["_EXPKEY"])[0]
    m["cell"] = m.groupby(["PEAKID", "YEAR", "SEASON"]).ngroup()
    m["prior_exps"] = m["_prior_exps"]
    m["prior_highpt"] = m["prior_reach_m"]
    m["team_size_log"] = np.log(m["_team_size_total"].clip(lower=1))
    m["crowd"] = m.groupby("cell")["cell"].transform("size")
    m["crowd_log"] = np.log(m["crowd"])
    m["prior_8k_summits"] = m["_prior_8k_summit"]
    m["prior_nearmiss"] = (m["_prior_nearmiss"] > 0).astype(int)
    m["prior_led"] = (m["_prior_led"] > 0).astype(int)
    m["leader_exps"] = m["_team_leader_prior_exps"]
    m["team_age"] = m["_tm_mem_mean_age"]
    m["team_first_timers"] = m["_tm_mem_share_first_timer"]
    m["team_same_citizen"] = m["_tm_share_same_citizen"]
    m["team_female"] = m["_tm_mem_share_female"]

    # Realised on the mountain
    m["o2_used"] = m["MO2CLIMB"].astype(int)

    # Levers
    o2 = m.groupby("expedition")["o2_used"]
    teammates_o2 = (o2.transform("sum") - m["o2_used"]) / (o2.transform("size") - 1)
    m["cred"] = (m["prior_np_m"] >= 7000).astype(int)
    m["o2_plan"] = (teammates_o2 >= 0.5).astype(int)
    m["hired_per_member"] = m["_team_hired_per_member"]
    m["staff"] = (m["hired_per_member"] >= 1).astype(int)
    m["guide_8k"] = (m["_tm_hired_share_8k_summiter"] >= 0.75).astype(int)
    return m
