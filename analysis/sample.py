"""Build the RQ1-RQ2 sample: each client's first Nepal-side 8000 m attempt in 2000-2025.
Seasons ended by disaster or closure are dropped."""
from config import CAT, DROP_YEARS, FEATURE_SETS, GROUP, OUT, OUTCOMES, SAMPLE, YEARS
from panel import load_members

members = load_members()
first = (
    members[~members["_person_link_weak"] & (members["_pk_heightm"] >= 8000) & members["year"].between(*YEARS)]
    .sort_values(["year", "season"], kind="stable")
    .drop_duplicates("_person_id")
)
sample = first[(first["_role"] == "client") & ~first["year"].isin(DROP_YEARS)].dropna(subset=["age"])

cont, binary = FEATURE_SETS["full"]
columns = ["_person_id", "PEAKID", GROUP, "cell", "uncrowded", *cont, *binary, *CAT, *OUTCOMES]
OUT.mkdir(parents=True, exist_ok=True)
sample[columns].to_parquet(SAMPLE, index=False)
