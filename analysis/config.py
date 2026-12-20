"""Paths, sample window, variable sets and lever specifications shared by all scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "members_panel.parquet"
OUT = ROOT / "analysis" / "output"
DASH = ROOT / "dashboard" / "data"
SAMPLE = OUT / "sample.parquet"

SEED = 0
YEARS = (2000, 2025)
DROP_YEARS = [2014, 2015]  # Everest seasons ended by the icefall avalanche and the earthquake
P_RETURN = 0.5  # share of excluded climbers who qualify and return

OUTCOMES = ["harm_pre", "harm_post", "safe_summit"]
GROUP = "expedition"

# Model matrices are ordered continuous, binary, categorical
CONT = ["age", "year", "prior_exps", "prior_highpt", "team_size_log", "crowd_log"]
BINARY = ["female", "cred", "o2_plan", "staff", "guide_8k"]
CAT = ["season", "region"]
CAT_CAUSAL = CAT + ["agency"]  # RQ2 also conditions on the trekking agency
MIN_AGENCY = 30  # agencies with fewer sampled clients are pooled
FEATURE_SETS = {
    "permit": (CONT, BINARY),  # known when the permit is issued
    "full": (CONT + ["wx_precip", "wx_cloud"], BINARY + ["o2_used"]),  # adds what is realised on the mountain
}

LEVERS = ["cred", "o2_plan", "staff", "guide_8k"]
HET_LEVERS = ["o2_plan", "staff"]
BENCHMARK_LEARNERS = ["gam", "lightgbm"]  # DML learners compared with the selected one


def controls(lever):
    """Continuous and binary controls for a lever. The credential gets its total effect, so later choices are left out."""
    if lever == "cred":
        return ["age", "year", "team_size_log", "crowd_log"], ["female"]
    return CONT, [b for b in BINARY if b != lever]
