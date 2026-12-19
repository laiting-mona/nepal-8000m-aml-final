"""Build the RQ3 evaluation set: non-hired Nepal-side Everest attempts, spring and autumn 2016-2025.
Written to the dashboard data folder with eligibility heights, lever status, outcomes and permit fees."""
import numpy as np

from config import DASH, LEVERS, OUTCOMES
from panel import load_members

members = load_members()
everest = members[
    (members["PEAKID"] == "EVER")
    & ~members["_person_link_weak"]
    & members["year"].between(2016, 2025)
    & members["season"].isin([1, 3])
].copy()

everest["novice"] = (everest["prior_reach_m"] < 7000).astype(int)
everest["age60"] = (everest["age"] >= 60).astype(int)
# Current royalty: US$15,000 in spring, 7,500 in autumn; Nepalis pay none
everest["fee_usd"] = np.where(everest["nepali"] == 1, 0, np.where(everest["season"] == 1, 15000, 7500))

columns = ["year", "season", "novice", "age60", "prior_np_m", "prior_any_m", "prior_reach_m",
           "hired_per_member", "crowd", *LEVERS, *OUTCOMES, "death", "fee_usd"]
DASH.mkdir(parents=True, exist_ok=True)
everest[columns].to_csv(DASH / "everest_attempts_2016_2025.csv", index=False)
