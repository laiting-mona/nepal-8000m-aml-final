"""Paths, sample window, variable sets and lever specifications shared by all scripts."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PANEL = ROOT / "members_panel.parquet"
OUT = ROOT / "analysis" / "output"
DASH = ROOT / "dashboard" / "data"
SAMPLE = OUT / "sample.parquet"
NUISANCE = OUT / "nuisance"  # cross-fitted predictions, one file per learner

SEED = 0
YEARS = (2000, 2025)
DROP_YEARS = [2014, 2015]  # Everest seasons ended by the icefall avalanche and the earthquake
P_RETURN = 0.5  # share of excluded climbers who qualify and return
N_FOLDS, N_REP = 5, 3  # repeated cross-fitting

OUTCOMES = ["harm", "harm_pre", "harm_post", "safe_summit"]  # harm = harm_pre + harm_post
SIM_OUTCOMES = OUTCOMES[1:]  # the simulator tracks harm before and after the summit separately
GROUP = "expedition"

# Model matrices are ordered continuous, binary, categorical
CLIMBER = ["age", "prior_exps", "prior_highpt", "prior_8k_summits"]
TEAM = ["team_size_log", "leader_exps", "team_age", "team_first_timers", "team_same_citizen", "team_female"]
CONT = CLIMBER + TEAM + ["year", "crowd_log"]
BINARY = ["female", "prior_nearmiss", "prior_led", "cred", "o2_plan", "staff", "guide_8k"]
CAT = ["season", "region"]
CAT_CAUSAL = CAT + ["agency"]  # RQ2 also conditions on the trekking agency
MIN_AGENCY = 30  # agencies with fewer sampled clients are pooled

LEVERS = ["cred", "o2_plan", "staff", "guide_8k"]
HET_LEVERS = ["o2_plan", "staff", "guide_8k"]  # levers with group effects
PROFILE = CLIMBER  # clustering inputs: climber traits only, no lever


def controls(lever):
    """Continuous and binary controls for a lever. The credential gets its total effect, so experience and later choices are left out."""
    if lever == "cred":
        return ["age", "year", "team_size_log", "crowd_log"], ["female"]
    return CONT, [b for b in BINARY if b != lever]
