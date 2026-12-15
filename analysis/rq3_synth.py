# -*- coding: utf-8 -*-
"""RQ3: (a) synthetic control for the Tibet-side regime after its 2024 reopening; (b) deferral scenario of Nepal's
bill and its amendments with the simulator's climb counting.

(a) Units are peak x side client series, 2010-2025. Treated: Everest north (EVER_N) and Cho Oyu north (CHOY_N).
Donors: eight Nepal-side 8000 m units with 10+ clients in at least 8 of the 10 pre years. Pre-period 2010-2019,
post-period 2024-2025 (2020-2023 left out: the north side was closed to foreigners). Weights are non-negative,
sum to one and are fitted to each unit's deviations from its own pre-period mean (demeaned synthetic control),
so a level difference between sides does not count as an effect. Placebo: each donor in turn as if treated.
(b) Nepal-side Everest attempts 2016-2025 (non-hired, reliable link, spring and autumn). A share p of excluded
climbers return: they make the extra climbs the rule needs (one Nepal-side 8000 m summit also meets the 7000 m
requirement; a height threshold of 7,500 m or more needs an 8000 m peak) and their Everest risk changes by the
RQ1 credential ATE on severe events. The rest never climb. 2,000 bootstrap resamples of expeditions, each with a
fresh ATE draw.
"""
import os
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from common import load_panel, b, prior_max_summit

OUT = os.environ.get("OUT", "output/rq3"); os.makedirs(OUT, exist_ok=True)
SEED = 20261215
P = load_panel()

# ---------------------------------------------------------------- (a) synthetic control
d = P[(P["_role"] == "client") & P["YEAR"].between(2010, 2025) & P["HOST"].isin([1, 2]) & (P["_pk_heightm"] >= 7000)].copy()
d["unit"] = d["PEAKID"].astype(str) + "_" + np.where(d["HOST"] == 2, "N", "S")
d["p8k"] = (d["_prior_8k_summit"].astype(float) > 0).astype(float)
d["summit"] = b(d["MSUCCESS"]).astype(float)
panel = d.groupby(["unit", "YEAR"]).agg(n=("p8k", "size"), share_prior_8k=("p8k", "mean"), summit_rate=("summit", "mean")).reset_index()
panel["log_clients"] = np.log(panel["n"])
TREATED = ["EVER_N", "CHOY_N"]
DONORS = ["EVER_S", "MANA_S", "HIML_S", "LHOT_S", "BARU_S", "MAKA_S", "DHA1_S", "PUTH_S"]
PRE, POST = list(range(2010, 2020)), [2024, 2025]
panel.to_csv(f"{OUT}/rq3_synth_panel.csv", index=False)


def wide(outcome):
    return panel.pivot(index="YEAR", columns="unit", values=outcome).reindex(PRE + [2020, 2021, 2022, 2023] + POST)


def fit_sc(Y, treated, donors):
    """Demeaned synthetic control: weights on donors' pre-period deviations."""
    pre = Y.loc[PRE]
    yt = pre[treated] - pre[treated].mean()
    X = pre[donors] - pre[donors].mean()
    ok = yt.notna() & X.notna().all(axis=1)
    yt, X = yt[ok].values, X[ok].values
    k = X.shape[1]
    obj = lambda w: np.mean((yt - X @ w) ** 2)
    res = minimize(obj, np.full(k, 1 / k), bounds=[(0, 1)] * k, constraints=[{"type": "eq", "fun": lambda w: w.sum() - 1}], method="SLSQP")
    w = res.x
    gap = (Y[treated] - Y.loc[PRE, treated].mean()) - (Y[donors] - Y.loc[PRE, donors].mean()) @ w
    return w, gap


rows, wrows, prow = [], [], []
for outcome in ["share_prior_8k", "log_clients", "summit_rate"]:
    Y = wide(outcome)
    for donors_name, donors in [("all eight Nepal-side units", DONORS), ("without Everest south", [x for x in DONORS if x != "EVER_S"])]:
        for t in TREATED:
            w, gap = fit_sc(Y, t, donors)
            pre_rmspe = float(np.sqrt(np.nanmean(gap.loc[PRE] ** 2)))
            post_mean = float(np.nanmean(gap.loc[POST]))
            post_rmspe = float(np.sqrt(np.nanmean(gap.loc[POST] ** 2)))
            # placebo: each donor as treated, the other donors as its pool
            ratios = []
            for pdn in donors:
                pool = [x for x in donors if x != pdn]
                _, pg = fit_sc(Y, pdn, pool)
                ratios.append(np.sqrt(np.nanmean(pg.loc[POST] ** 2)) / max(np.sqrt(np.nanmean(pg.loc[PRE] ** 2)), 1e-9))
                if donors_name.startswith("all"):
                    for yr, g in pg.items():
                        wrows.append(dict(outcome=outcome, donors="placebo series", treated=t, donor=f"{pdn}|{yr}", weight=float(g)))
                prow.append(dict(outcome=outcome, donors=donors_name, treated=t, placebo_unit=pdn, post_mean_gap=float(np.nanmean(pg.loc[POST])),
                                 ratio=ratios[-1]))
            ratio = post_rmspe / max(pre_rmspe, 1e-9)
            p_rank = (1 + sum(r >= ratio for r in ratios)) / (1 + len(ratios))
            rows.append(dict(outcome=outcome, donors=donors_name, treated=t, post_mean_gap=post_mean,
                             gap_2024=float(gap.loc[2024]), gap_2025=float(gap.loc[2025]), pre_rmspe=pre_rmspe,
                             post_pre_ratio=ratio, placebo_p=p_rank, n_placebos=len(ratios)))
            for dn, wv in zip(donors, w):
                wrows.append(dict(outcome=outcome, donors=donors_name, treated=t, donor=dn, weight=float(wv)))
            if donors_name.startswith("all"):
                for yr, g in gap.items():
                    wrows.append(dict(outcome=outcome, donors="gap series", treated=t, donor=str(yr), weight=float(g)))
SC = pd.DataFrame(rows); SC.to_csv(f"{OUT}/rq3_synth_effects.csv", index=False)
W = pd.DataFrame(wrows)
W[~W.donors.isin(["gap series", "placebo series"])].to_csv(f"{OUT}/rq3_synth_weights.csv", index=False)
pg_ = W[W.donors == "placebo series"].copy()
pg_[["placebo_unit", "year"]] = pg_["donor"].str.split("|", expand=True)
pg_.rename(columns={"weight": "gap"})[["outcome", "treated", "placebo_unit", "year", "gap"]].drop_duplicates(
    ["outcome", "placebo_unit", "year"]).drop(columns="treated").to_csv(f"{OUT}/rq3_synth_placebo_gaps.csv", index=False)
W[W.donors == "gap series"].rename(columns={"donor": "year", "weight": "gap"}).drop(columns="donors").to_csv(f"{OUT}/rq3_synth_gaps.csv", index=False)
pd.DataFrame(prow).to_csv(f"{OUT}/rq3_synth_placebos.csv", index=False)

# ---------------------------------------------------------------- (b) deferral scenario with the simulator's counting
E = P[(P["PEAKID"] == "EVER") & (P["HOST"] == 1) & P["YEAR"].between(2016, 2025) & ~P["_hired_b"] & ~P["_weak_b"]
      & P["SEASON"].isin([1, 3])].copy()
E["prior_max_np_m"] = prior_max_summit(P, E, host=1)
E["prior_max_m"] = prior_max_summit(P, E)
E["prior_8k"] = E["_prior_8k_summit"].astype(float)
E["sev"] = b(E["_sev_event"]).astype(float)
nh = P[~P["_hired_b"] & P["YEAR"].between(2000, 2025) & (P["HOST"] == 1)]
f7 = nh[nh["_pk_heightm"].between(7000, 7999)].sort_values("_t").drop_duplicates("_person_id")
o8 = nh[(nh["_pk_heightm"] >= 8000) & (nh["PEAKID"] != "EVER")]
S7, S8 = float(b(f7["_sev_event"]).mean()), float(b(o8["_sev_event"]).mean())
ATE, ATE_SE = -0.0087617545483511, 0.0073943219641282   # RQ1 DML ATE of the credential on severe events (rq1_dml.csv)
RULES = {"A: bill (Nepal-side 7000 m)": dict(np_only=True, min_h=7000, k8=0),
         "B: 7000 + 8000 m": dict(np_only=True, min_h=7000, k8=1),
         "C: 7000 + 2x8000 m": dict(np_only=True, min_h=7000, k8=2),
         "China-style: any side 7,850 m": dict(np_only=False, min_h=7850, k8=0)}


def parts(df, r):
    h = df["prior_max_np_m"] if r["np_only"] else df["prior_max_m"]
    failH = h < r["min_h"]
    need8 = np.maximum(0, r["k8"] - df["prior_8k"])
    ex = failH | (need8 > 0)
    e8 = np.maximum(need8, np.where(failH & (r["min_h"] >= 7500), 1, 0))
    c7 = (failH & (e8 == 0)).sum()
    c8 = e8[ex].sum()
    return ex, df.loc[ex, "sev"].sum(), ex.sum(), c7 * S7 + c8 * S8, c7, c8


Pgrid = np.round(np.linspace(0, 1, 21), 2)
rng = np.random.default_rng(SEED)
exps = E["_EXPKEY"].unique(); idx = E.groupby("_EXPKEY").indices
crow, drow = [], []
for name, r in RULES.items():
    ex, obs, nex, disp, c7, c8 = parts(E, r)
    ret = -ATE * nex - disp
    point = (1 - Pgrid) * obs + Pgrid * ret
    sims = np.empty((2000, len(Pgrid)))
    for k in range(2000):
        ix = np.concatenate([idx[e] for e in rng.choice(exps, size=len(exps), replace=True)])
        Eb = E.iloc[ix]
        _, ob, nb, db, _, _ = parts(Eb, r)
        sims[k] = (1 - Pgrid) * ob + Pgrid * (-rng.normal(ATE, ATE_SE) * nb - db)
    lo, hi = np.percentile(sims, [2.5, 97.5], axis=0); pos = (sims > 0).mean(axis=0)
    for j, pv in enumerate(Pgrid):
        crow.append(dict(rule=name, return_share=pv, net_sev=point[j], net_lo=lo[j], net_hi=hi[j], prob_net_positive=pos[j]))
    drow.append(dict(rule=name, excluded=int(nex), observed_sev_among_excluded=float(obs), extra_7000m_climbs=int(c7), extra_8000m_climbs=float(c8),
                     displaced_sev=float(disp), net_if_none_return=point[0], net_if_half_return=point[10], net_if_all_return=point[-1],
                     net_if_all_return_lo=lo[-1], net_if_all_return_hi=hi[-1],
                     breakeven_return_share=obs / (obs - ret) if ret < 0 else np.nan,
                     prob_net_positive_if_half_return=pos[10], prob_net_positive_if_all_return=pos[-1]))
pd.DataFrame(drow).to_csv(f"{OUT}/rq3_deferral_v2.csv", index=False)
pd.DataFrame(crow).to_csv(f"{OUT}/rq3_deferral_curve_v2.csv", index=False)
pd.set_option("display.width", 250)
print(SC.round(4).to_string(index=False))
print(pd.DataFrame(drow).round(3).to_string(index=False))
print("rates:", round(S7, 5), round(S8, 5), "| rows:", len(E))
