# Everest permit rule simulator

Interactive page for RQ3: choose permit rules and the share of excluded climbers who come back; see exclusions, net severe events and deaths averted, the break-even return share, and summits and fees lost.

Plain HTML and d3 7.9.0; all computation runs in the browser. Same algorithm as deferral simulation v2 in `analysis/README_rq3.md`:

| Rule | Excluded | Averted if none return | Net if all return | Break-even |
|---|---|---|---|---|
| Bill (Nepal-side 7000 m) | 2,748 | 100 | −29.2 | 77% |
| 7000 + 8000 | 2,783 | 100 | −63.4 | 61% |
| 7000 + 2 × 8000 | 3,218 | 118 | −160.3 | 42% |
| China-style (any 7,850 m) | 2,666 | 95 | −62.1 | 60% |

## Run

- GitHub Pages: Settings → Pages → Deploy from a branch → `main`, `/ (root)`. URL: `https://laiting-mona.github.io/nepal-8000m-aml-final/dashboard/`
- Locally: `python -m http.server` in this folder, then open `http://localhost:8000/` (opening the file directly blocks the CSV).

## Data

`data/everest_attempts_2016_2025.csv`: one row per Nepal-side Everest attempt, spring and autumn 2016–2025, non-hired climbers (3,673 rows).

| Column | Meaning |
|---|---|
| `year`, `season` | Year, spring or autumn |
| `nepali` | 1 = Nepali citizen |
| `cred_np` | 1 = prior Nepal-side summit of 7,000 m or more |
| `prior_max_m` | Highest prior summit, any peak in the database (0 = none) |
| `prior_max_np_m` | Same, Nepal-side only |
| `prior_8k` | Prior 8000 m summits |
| `prior_highpt_m` | Highest point reached before, summit or not |
| `hired_per_member` | Team's hired staff per member (blank = unknown; fails the staffing rule) |
| `team_size` | Team size |
| `leader_led` | Expeditions the leader led before |
| `summit`, `sev`, `death` | Summited; severe event (death, injury or frostbite); died |
| `fee_usd` | Permit fee at rates from Sep 2025 (US$15,000 spring, 7,500 autumn; Nepalis 0) |

`data/assumptions.csv`: event rates for the extra climbs and the RQ1 credential effect.
