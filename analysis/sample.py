"""Build the RQ1-RQ2 sample: each client's first Nepal-side Everest attempt in 2000-2025.
Seasons ended by disaster are dropped and small trekking agencies are pooled."""
import pandas as pd

from config import BINARY, CAT_CAUSAL, CONT, DROP_YEARS, GROUP, MIN_AGENCY, OUT, OUTCOMES, SAMPLE, YEARS
from panel import load_members

members = load_members()
first = (
    members[
        (members["PEAKID"] == "EVER")
        & (members["_role"] == "client")
        & ~members["_person_link_weak"]
        & members["year"].between(*YEARS)
    ]
    .sort_values(["year", "season"], kind="stable")
    .drop_duplicates("_person_id")
)
sample = first[~first["year"].isin(DROP_YEARS)].dropna(subset=["age"]).copy()

agency = sample["AGENCY"].str.strip()
sample["agency"] = pd.factorize(agency.where(agency.map(agency.value_counts()) >= MIN_AGENCY, "other"))[0]

columns = ["_person_id", GROUP, *CONT, *BINARY, *CAT_CAUSAL, *OUTCOMES]
OUT.mkdir(parents=True, exist_ok=True)
sample[columns].to_parquet(SAMPLE, index=False)
