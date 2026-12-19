# Everest permit policy simulator

Interactive page for RQ3. Set an experience rule (type the height in metres or drag the slider), choose what counts as experience, switch mandates on, pick the group the policy applies to, and read the change in harm, safe summits and permit fees against the status quo.

Plain HTML and d3 7.9.0; all computation runs in the browser and mirrors `analysis/rq3_scenarios.py`.

## Run

- GitHub Pages: Settings → Pages → Deploy from a branch → `main`, `/ (root)`. URL: `https://laiting-mona.github.io/nepal-8000m-aml-final/dashboard/`
- Locally: `python -m http.server` in this folder, then open `http://localhost:8000/`.

`demo.mp4` is a 45-second walkthrough of the page (captions in Chinese).

## Data

`data/everest_attempts_2016_2025.csv` (from `analysis/rq3_sample.py`): one row per Nepal-side Everest attempt by a non-hired climber, spring and autumn 2016–2025.

| Column | Meaning |
|---|---|
| `year`, `season` | Year; 1 = spring, 3 = autumn |
| `novice`, `age60` | Target groups: never above 7,000 m; aged 60 or over |
| `prior_np_m`, `prior_any_m` | Highest prior summit: Nepal side; any peak in the database (0 = none) |
| `prior_reach_m` | Highest point reached before this attempt |
| `hired_per_member`, `crowd` | Hired staff per member; non-hired members on the peak that season |
| `cred`, `o2_plan`, `staff`, `guide_8k`, `uncrowded` | Lever status (1 = already meets it) |
| `harm_pre`, `harm_post`, `safe_summit`, `death` | Outcomes |
| `fee_usd` | Permit fee |

`data/assumptions.csv` (from `analysis/rq3_assumptions.py`): harm rates on qualifying climbs and the RQ2 effect of each lever on the untreated (`atu_<lever>_<outcome>`), with standard errors.
